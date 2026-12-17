import sys
import os
import subprocess
import json
import tempfile
import re
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QTextEdit, 
                             QFileDialog, QLineEdit, QMessageBox, QProgressBar,
                             QScrollArea, QFrame, QGridLayout, QDialog, QDialogButtonBox)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt5.QtGui import QFont, QColor, QPalette

# =====================================================
# ОКНО ДЛЯ ВВОДА ДАННЫХ ПО УСЛУГАМ
# =====================================================
class ServicesDialog(QDialog):
    def __init__(self, parent=None, initial_data=None):
        super().__init__(parent)
        self.parent = parent
        self.initial_data = initial_data or {}
        self.setWindowTitle("💊 Добавление услуг")
        self.setGeometry(200, 200, 700, 750)
        self.setMinimumSize(500, 600)
        self.setModal(True)
        
        self.dark_mode = parent.dark_mode if parent else False
        self.initUI()
        self.load_data()
        
    def initUI(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        if self.dark_mode:
            input_style = """
                QLineEdit, QTextEdit {
                    background-color: #2d2f4a;
                    color: #e0e0e0;
                    border: 2px solid #4a4a6a;
                    border-radius: 10px;
                    padding: 10px;
                    font-size: 12px;
                    font-family: 'Segoe UI';
                }
                QLineEdit:focus, QTextEdit:focus {
                    border-color: #8b74ff;
                }
                QLineEdit::placeholder, QTextEdit::placeholder {
                    color: #7a7a9a;
                }
            """
            bg_color = "#1a1b2f"
            label_color = "#e0e0e0"
        else:
            input_style = """
                QLineEdit, QTextEdit {
                    background-color: #ffffff;
                    color: #2c3e50;
                    border: 2px solid #d0d0d0;
                    border-radius: 10px;
                    padding: 10px;
                    font-size: 12px;
                    font-family: 'Segoe UI';
                }
                QLineEdit:focus, QTextEdit:focus {
                    border-color: #667eea;
                }
                QLineEdit::placeholder, QTextEdit::placeholder {
                    color: #aaaaaa;
                }
            """
            bg_color = "#f5f7fa"
            label_color = "#2c3e50"
        
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_color};
            }}
            QLabel {{
                color: {label_color};
                border: none;
                background: transparent;
            }}
            {input_style}
        """)
        
        info = QLabel("📌 Заполните данные для услуг.")
        info.setFont(QFont('Segoe UI', 11))
        info.setStyleSheet(f"color: #667eea; background: transparent; border: none;")
        info.setWordWrap(True)
        layout.addWidget(info)
        
        services_label = QLabel("💊 Услуги (каждая с новой строки)")
        services_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.services_input = QTextEdit()
        self.services_input.setMinimumHeight(80)
        self.services_input.setPlaceholderText("SIT/MST\nЭспераль\nТорпедо")
        layout.addWidget(services_label)
        layout.addWidget(self.services_input)
        
        links_label = QLabel("🔗 Ссылки на услуги (каждая с новой строки)")
        links_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.links_input = QTextEdit()
        self.links_input.setMinimumHeight(60)
        self.links_input.setPlaceholderText("https://example.ru/sit-mst\nhttps://example.ru/esperal")
        layout.addWidget(links_label)
        layout.addWidget(self.links_input)
        
        prices_label = QLabel("💰 Цены на услуги (каждая с новой строки)")
        prices_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.prices_input = QTextEdit()
        self.prices_input.setMinimumHeight(60)
        self.prices_input.setPlaceholderText("5000\n7000\n10000")
        layout.addWidget(prices_label)
        layout.addWidget(self.prices_input)
        
        categories_label = QLabel("🏷️ Категории (каждая с новой строки, необязательно)")
        categories_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.categories_input = QTextEdit()
        self.categories_input.setMinimumHeight(50)
        self.categories_input.setPlaceholderText("Медицинские услуги\nМедицинские услуги")
        categories_hint = QLabel("💡 Если категорий меньше — добавится 'Медицинские услуги'")
        categories_hint.setStyleSheet(f"color: #888888; font-size: 10px; background: transparent; border: none;")
        layout.addWidget(categories_label)
        layout.addWidget(self.categories_input)
        layout.addWidget(categories_hint)
        
        desc_label = QLabel("📝 Описания для услуг (разделяйте пустой строкой)")
        desc_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.desc_input = QTextEdit()
        self.desc_input.setMinimumHeight(80)
        self.desc_input.setPlaceholderText(
            "Полностью анонимное лечение...\n\n"
            "В штате только опытные психиатры-наркологи..."
        )
        desc_hint = QLabel("💡 Если описаний меньше — будут добавлены шаблонные")
        desc_hint.setStyleSheet(f"color: #888888; font-size: 10px; background: transparent; border: none;")
        layout.addWidget(desc_label)
        layout.addWidget(self.desc_input)
        layout.addWidget(desc_hint)
        
        cities_label = QLabel("🏙️ Города для услуг (каждый с новой строки)")
        cities_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.cities_input = QTextEdit()
        self.cities_input.setMinimumHeight(50)
        self.cities_input.setPlaceholderText("Москва\nСанкт-Петербург")
        cities_hint = QLabel("💡 Если оставить пустым — скрипт пройдёт по ВСЕМ городам")
        cities_hint.setStyleSheet(f"color: #888888; font-size: 10px; background: transparent; border: none;")
        layout.addWidget(cities_label)
        layout.addWidget(self.cities_input)
        layout.addWidget(cities_hint)
        
        button_box = QHBoxLayout()
        button_box.setSpacing(10)
        
        self.all_cities_btn = QPushButton("🌍 Запустить для ВСЕХ")
        self.all_cities_btn.setFixedHeight(45)
        self.all_cities_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #f7971e, stop: 1 #f9d423);
                color: white;
                border: none;
                border-radius: 22px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #f9d423, stop: 1 #f7971e);
            }
        """)
        self.all_cities_btn.clicked.connect(self.save_and_start_all_cities)
        button_box.addWidget(self.all_cities_btn)
        
        self.selected_cities_btn = QPushButton("🎯 Запустить для ВЫБРАННЫХ")
        self.selected_cities_btn.setFixedHeight(45)
        self.selected_cities_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #667eea, stop: 1 #764ba2);
                color: white;
                border: none;
                border-radius: 22px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #764ba2, stop: 1 #667eea);
            }
        """)
        self.selected_cities_btn.clicked.connect(self.save_and_start_selected_cities)
        button_box.addWidget(self.selected_cities_btn)
        
        self.cancel_btn = QPushButton("❌ Отмена")
        self.cancel_btn.setFixedHeight(45)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background: #E57373;
                color: white;
                border: none;
                border-radius: 22px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #C44;
            }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        button_box.addWidget(self.cancel_btn)
        
        layout.addLayout(button_box)
        
    def load_data(self):
        if self.initial_data:
            self.services_input.setPlainText(self.initial_data.get('services', ''))
            self.links_input.setPlainText(self.initial_data.get('links', ''))
            self.prices_input.setPlainText(self.initial_data.get('prices', ''))
            self.categories_input.setPlainText(self.initial_data.get('categories', ''))
            self.desc_input.setPlainText(self.initial_data.get('desc', ''))
            self.cities_input.setPlainText(self.initial_data.get('cities', ''))
    
    def get_data(self):
        return {
            'services': [s.strip() for s in self.services_input.toPlainText().split('\n') if s.strip()],
            'links': [l.strip() for l in self.links_input.toPlainText().split('\n') if l.strip()],
            'prices': [p.strip() for p in self.prices_input.toPlainText().split('\n') if p.strip()],
            'categories': [c.strip() for c in self.categories_input.toPlainText().split('\n') if c.strip()],
            'desc': [d.strip() for d in self.desc_input.toPlainText().split('\n\n') if d.strip()],
            'cities': [c.strip() for c in self.cities_input.toPlainText().split('\n') if c.strip()]
        }
    
    def validate_data(self, data):
        errors = []
        warnings = []
        if not data['services']:
            errors.append("Введите хотя бы одну услугу")
            return errors, warnings
        if len(data['links']) != len(data['services']):
            errors.append(f"Ссылок: {len(data['links'])} — должно быть {len(data['services'])}")
        if len(data['prices']) != len(data['services']):
            errors.append(f"Цен: {len(data['prices'])} — должно быть {len(data['services'])}")
        if data['categories'] and len(data['categories']) != len(data['services']):
            warnings.append(f"⚠️ Категорий: {len(data['categories'])} — будет добавлено 'Медицинские услуги' для недостающих")
        if data['desc'] and len(data['desc']) != len(data['services']):
            warnings.append(f"⚠️ Описаний: {len(data['desc'])} — будут добавлены шаблонные описания")
        return errors, warnings
    
    def get_message_box_style(self):
        if self.dark_mode:
            return """
                QMessageBox { background-color: #1a1b2f; }
                QMessageBox QLabel { color: #e0e0e0; background: transparent; border: none; font-size: 13px; }
                QMessageBox QPushButton {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #667eea, stop:1 #764ba2);
                    color: white; border: none; border-radius: 15px; padding: 8px 25px;
                    font-weight: bold; font-size: 13px; min-width: 80px; min-height: 30px;
                }
                QMessageBox QPushButton:first-child {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #43e97b, stop:1 #38f9d7);
                }
                QMessageBox QPushButton:last-child { background: #E57373; }
            """
        else:
            return """
                QMessageBox { background-color: #f5f7fa; }
                QMessageBox QLabel { color: #2c3e50; background: transparent; border: none; font-size: 13px; }
                QMessageBox QPushButton {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #667eea, stop:1 #764ba2);
                    color: white; border: none; border-radius: 15px; padding: 8px 25px;
                    font-weight: bold; font-size: 13px; min-width: 80px; min-height: 30px;
                }
                QMessageBox QPushButton:first-child {
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #43e97b, stop:1 #38f9d7);
                }
                QMessageBox QPushButton:last-child { background: #E57373; }
            """
    
    def show_warning_dialog(self, warnings, action):
        dialog = QDialog(self)
        dialog.setWindowTitle("⚠️ Предупреждение")
        dialog.setMinimumWidth(500)
        dialog.setModal(True)
        
        if self.dark_mode:
            bg_color = "#1a1b2f"
            text_color = "#e0e0e0"
            border_color = "#4a4a6a"
            warning_color = "#ff6b6b"
        else:
            bg_color = "#f5f7fa"
            text_color = "#2c3e50"
            border_color = "#d0d0d0"
            warning_color = "#e74c3c"
        
        dialog.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_color};
                border-radius: 15px;
            }}
            QLabel {{
                color: {text_color};
                background-color: transparent;
                border: none;
            }}
        """)
        
        layout = QVBoxLayout(dialog)
        layout.setSpacing(15)
        layout.setContentsMargins(25, 25, 25, 25)
        
        title_label = QLabel("⚠️ Внимание!")
        title_label.setFont(QFont('Segoe UI', 16, QFont.Bold))
        title_label.setStyleSheet(f"color: {warning_color};")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        icon_label = QLabel("⚡")
        icon_label.setFont(QFont('Segoe UI', 40))
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)
        
        warnings_text = "\n".join([f"• {w}" for w in warnings])
        warnings_label = QLabel(warnings_text)
        warnings_label.setFont(QFont('Segoe UI', 12))
        warnings_label.setWordWrap(True)
        warnings_label.setStyleSheet(f"""
            color: {text_color};
            padding: 15px;
            border: 2px solid {border_color};
            border-radius: 10px;
            background-color: {'#2d2f4a' if self.dark_mode else '#ffffff'};
        """)
        layout.addWidget(warnings_label)
        
        question_label = QLabel(f"Продолжить {action}?")
        question_label.setFont(QFont('Segoe UI', 13, QFont.Bold))
        question_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(question_label)
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        yes_btn = QPushButton("✅ Да, продолжить")
        yes_btn.setFont(QFont('Segoe UI', 12, QFont.Bold))
        yes_btn.setCursor(Qt.PointingHandCursor)
        yes_btn.setMinimumHeight(40)
        yes_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #43e97b, stop: 1 #38f9d7);
                color: white;
                border: none;
                border-radius: 20px;
                padding: 0 25px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #38f9d7, stop: 1 #43e97b);
            }
        """)
        button_layout.addWidget(yes_btn)
        
        no_btn = QPushButton("❌ Нет, отмена")
        no_btn.setFont(QFont('Segoe UI', 12, QFont.Bold))
        no_btn.setCursor(Qt.PointingHandCursor)
        no_btn.setMinimumHeight(40)
        no_btn.setStyleSheet("""
            QPushButton {
                background: #E57373;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 0 25px;
            }
            QPushButton:hover {
                background: #C44;
            }
        """)
        button_layout.addWidget(no_btn)
        
        layout.addLayout(button_layout)
        
        result = False
        def on_yes():
            nonlocal result
            result = True
            dialog.accept()
        def on_no():
            nonlocal result
            result = False
            dialog.reject()
        
        yes_btn.clicked.connect(on_yes)
        no_btn.clicked.connect(on_no)
        
        dialog.exec_()
        return result
    
    def save_and_start_all_cities(self):
        data = self.get_data()
        errors, warnings = self.validate_data(data)
        if errors:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("⚠️ Ошибка")
            msg.setText("\n".join(errors))
            msg.setStyleSheet(self.get_message_box_style())
            msg.exec_()
            return
        if warnings:
            if not self.show_warning_dialog(warnings, "запуск для ВСЕХ городов"):
                return
        data['cities'] = []
        self.parent.services_data = data
        self.parent.save_services_data()
        self.accept()
        self.parent.start_services_script()
    
    def save_and_start_selected_cities(self):
        data = self.get_data()
        errors, warnings = self.validate_data(data)
        if errors:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("⚠️ Ошибка")
            msg.setText("\n".join(errors))
            msg.setStyleSheet(self.get_message_box_style())
            msg.exec_()
            return
        if not data['cities']:
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Warning)
            msg.setWindowTitle("⚠️ Ошибка")
            msg.setText("Введите хотя бы один город или используйте кнопку 'Запустить для ВСЕХ'")
            msg.setStyleSheet(self.get_message_box_style())
            msg.exec_()
            return
        if warnings:
            if not self.show_warning_dialog(warnings, "запуск для выбранных городов"):
                return
        self.parent.services_data = data
        self.parent.save_services_data()
        self.accept()
        self.parent.start_services_script()

class ScriptRunner(QThread):
    log_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(bool)
    
    def __init__(self, script_path, data, images_folder, browser_port):
        super().__init__()
        self.script_path = script_path
        self.data = data
        self.images_folder = images_folder
        self.browser_port = browser_port
        
    def run(self):
        try:
            with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False)
                data_file = f.name
            
            self.log_signal.emit(f"📁 Данные сохранены")
            
            cmd = ['node', self.script_path, '--data', data_file, '--images-folder', self.images_folder, '--port', str(self.browser_port), '--force']
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                bufsize=1,
                encoding='utf-8',
                errors='ignore'
            )
            
            for line in process.stdout:
                line = line.strip()
                if line:
                    self.log_signal.emit(line)
            
            for line in process.stderr:
                line = line.strip()
                if line:
                    self.log_signal.emit(f"⚠️ {line}")
            
            process.wait()
            
            try:
                os.unlink(data_file)
            except:
                pass
            
            if process.returncode == 0:
                self.finished_signal.emit(True)
            else:
                self.log_signal.emit(f"❌ Скрипт завершился с кодом: {process.returncode}")
                self.finished_signal.emit(False)
            
        except Exception as e:
            self.log_signal.emit(f"❌ Ошибка: {str(e)}")
            self.finished_signal.emit(False)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        
        self.refresh_paths(base_path)
        self.images_root = os.path.join(base_path, 'images')
        self.browser_port = 9230
        self.browser_process = None
        self.dark_mode = False
        self.runner = None
        self.services_data = {}
        
        self.initUI()
        self.load_last_data()
        
    def refresh_paths(self, base_path=None):
        if base_path is None:
            if getattr(sys, 'frozen', False):
                base_path = os.path.dirname(sys.executable)
            else:
                base_path = os.path.dirname(os.path.abspath(__file__))
        scripts_path = os.path.join(base_path, 'Скрипты')
        self.script_basic = os.path.join(scripts_path, 'basic.back.js')
        self.script_full = os.path.join(scripts_path, 'full.back.js')
        self.script_services = os.path.join(scripts_path, 'services.back.js')
        self.script_media = os.path.join(scripts_path, 'media.back.js')
        
    def validate_company_name(self, text):
        cleaned = re.sub(r'[^\w\s\.\,\-\/а-яА-Яa-zA-Z0-9]', '', text)
        return cleaned
        
    def initUI(self):
        self.setWindowTitle('Yandex Business Master')
        self.setGeometry(100, 100, 1100, 950)
        self.setMinimumSize(400, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        
        content = QWidget()
        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)
        
        title = QLabel("⚡ Yandex Business Master")
        title.setFont(QFont('Segoe UI', 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)
        
        # ============ ЗАПУСК БРАУЗЕРА ============
        browser_frame = QFrame()
        browser_frame.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
                border-radius: 12px;
                padding: 12px;
            }
        """)
        browser_layout = QVBoxLayout(browser_frame)
        
        browser_label = QLabel("🌐 Управление")
        browser_label.setFont(QFont('Segoe UI', 11, QFont.Bold))
        browser_layout.addWidget(browser_label)
        
        browser_controls = QHBoxLayout()
        browser_controls.setSpacing(10)
        
        self.start_browser_btn = QPushButton("🚀 Запустить браузер")
        self.start_browser_btn.setCursor(Qt.PointingHandCursor)
        self.start_browser_btn.setMinimumHeight(40)
        self.start_browser_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #43e97b, stop: 1 #38f9d7);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
                padding: 0 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #38f9d7, stop: 1 #43e97b);
            }
        """)
        self.start_browser_btn.clicked.connect(self.start_browser)
        browser_controls.addWidget(self.start_browser_btn)
        
        self.close_browser_btn = QPushButton("⏹ Закрыть браузер")
        self.close_browser_btn.setCursor(Qt.PointingHandCursor)
        self.close_browser_btn.setMinimumHeight(40)
        self.close_browser_btn.setEnabled(False)
        self.close_browser_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #fa709a, stop: 1 #fee140);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
                padding: 0 20px;
            }
            QPushButton:hover:!disabled {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #fee140, stop: 1 #fa709a);
            }
            QPushButton:disabled {
                background: #888888;
                color: #cccccc;
            }
        """)
        self.close_browser_btn.clicked.connect(self.close_browser)
        browser_controls.addWidget(self.close_browser_btn)
        
        self.load_last_btn = QPushButton("📂 Загрузить последнее")
        self.load_last_btn.setCursor(Qt.PointingHandCursor)
        self.load_last_btn.setMinimumHeight(40)
        self.load_last_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #f9d423, stop: 1 #f7971e);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
                padding: 0 20px;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #f7971e, stop: 1 #f9d423);
            }
        """)
        self.load_last_btn.clicked.connect(self.load_last_data)
        browser_controls.addWidget(self.load_last_btn)
        
        browser_controls.addStretch()
        browser_layout.addLayout(browser_controls)
        
        self.browser_status = QLabel("⚪ Браузер не запущен | Порт: 9230")
        self.browser_status.setFont(QFont('Segoe UI', 10))
        self.browser_status.setStyleSheet("color: #888888;")
        browser_layout.addWidget(self.browser_status)
        
        main_layout.addWidget(browser_frame)
        
        # ============ ВЫБОР ПАПКИ С КАРТИНКАМИ ============
        images_frame = QFrame()
        images_frame.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
                border-radius: 12px;
                padding: 12px;
            }
        """)
        images_layout = QVBoxLayout(images_frame)
        
        images_label = QLabel("📁 Корневая папка с картинками")
        images_label.setFont(QFont('Segoe UI', 11, QFont.Bold))
        images_layout.addWidget(images_label)
        
        folder_layout = QHBoxLayout()
        self.images_path_input = QLineEdit()
        self.images_path_input.setText(self.images_root)
        self.images_path_input.setReadOnly(True)
        self.images_path_input.setMinimumHeight(35)
        folder_layout.addWidget(self.images_path_input)
        
        self.browse_images_btn = QPushButton("Обзор")
        self.browse_images_btn.setCursor(Qt.PointingHandCursor)
        self.browse_images_btn.setFixedWidth(80)
        self.browse_images_btn.setMinimumHeight(35)
        self.browse_images_btn.clicked.connect(self.browse_images_folder)
        folder_layout.addWidget(self.browse_images_btn)
        
        images_layout.addLayout(folder_layout)
        
        hint_label = QLabel("📌 Внутри корневой папки должны быть подпапки:\n"
                           "   ├── bazovoe/     (для Базового наполнения)\n"
                           "   ├── polnoe/      (для Полного наполнения)\n"
                           "   ├── services/    (для Добавления услуг)\n"
                           "   └── media/       (для Картинок и описания)")
        hint_label.setFont(QFont('Segoe UI', 9))
        hint_label.setStyleSheet("color: #888888; border: none;")
        images_layout.addWidget(hint_label)
        
        main_layout.addWidget(images_frame)
        
        # ============ КНОПКИ ДЕЙСТВИЙ ============
        btn_widget = QWidget()
        btn_layout = QGridLayout(btn_widget)
        btn_layout.setSpacing(10)
        
        buttons = [
            ("📋 Базовое наполнение", self.start_basic, "#4caf50", "#45a049"),
            ("🔧 Полное наполнение", self.start_full, "#ff9800", "#fb8c00"),
            ("💊 Добавить услуги", self.open_services_dialog, "#2196f3", "#1e88e5"),
            ("🖼️ Картинки и описание", self.start_media, "#9c27b0", "#8e24aa")
        ]
        
        self.action_buttons = []
        for i, (text, handler, color1, color2) in enumerate(buttons):
            btn = QPushButton(text)
            btn.setFont(QFont('Segoe UI', 10, QFont.Bold))
            btn.setCursor(Qt.PointingHandCursor)
            btn.setMinimumHeight(50)
            btn.clicked.connect(handler)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                        stop: 0 {color1}, stop: 1 {color2});
                    color: white;
                    border: none;
                    border-radius: 22px;
                    font-weight: bold;
                    padding: 10px 15px;
                }}
                QPushButton:hover {{
                    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                        stop: 0 {color2}, stop: 1 {color1});
                }}
                QPushButton:disabled {{
                    background: #888888;
                    color: #cccccc;
                }}
            """)
            btn_layout.addWidget(btn, i // 2, i % 2)
            self.action_buttons.append(btn)
        
        main_layout.addWidget(btn_widget)
        
        # ============ КНОПКА ОБНОВИТЬ ВСЁ ============
        refresh_widget = QWidget()
        refresh_layout = QHBoxLayout(refresh_widget)
        refresh_layout.addStretch()
        
        self.refresh_btn = QPushButton("🔄 Обновить всё")
        self.refresh_btn.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.setMinimumHeight(40)
        self.refresh_btn.setFixedWidth(150)
        self.refresh_btn.clicked.connect(self.refresh_scripts)
        self.refresh_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #607d8b, stop: 1 #455a64);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 #455a64, stop: 1 #607d8b);
            }
        """)
        refresh_layout.addWidget(self.refresh_btn)
        refresh_layout.addStretch()
        
        main_layout.addWidget(refresh_widget)
        
        # ============ ФОРМА ВВОДА ДАННЫХ ============
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
                border-radius: 12px;
                padding: 15px;
            }
        """)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(10)
        
        name_label = QLabel("🏢 Название компании")
        name_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.company_name = QLineEdit()
        self.company_name.setPlaceholderText("Например: ООО Медицинский центр")
        self.company_name.setMinimumHeight(40)
        form_layout.addWidget(name_label)
        form_layout.addWidget(self.company_name)
        
        cities_label = QLabel("📍 Города (каждый с новой строки)")
        cities_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.cities = QTextEdit()
        self.cities.setMinimumHeight(80)
        self.cities.setPlaceholderText("Москва\nСанкт-Петербург\nКазань")
        form_layout.addWidget(cities_label)
        form_layout.addWidget(self.cities)
        
        sites_label = QLabel("🔗 Сайты / соцсети (каждый с новой строки)")
        sites_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.sites = QTextEdit()
        self.sites.setMinimumHeight(80)
        self.sites.setPlaceholderText("https://example1.ru\nhttps://example2.ru")
        form_layout.addWidget(sites_label)
        form_layout.addWidget(self.sites)
        
        phones_label = QLabel("📞 Телефоны (каждый с новой строки)")
        phones_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.phones = QTextEdit()
        self.phones.setMinimumHeight(80)
        self.phones.setPlaceholderText("+7 (495) 123-45-67\n+7 (812) 765-43-21")
        form_layout.addWidget(phones_label)
        form_layout.addWidget(self.phones)
        
        emails_label = QLabel("📧 Email (каждый с новой строки)")
        emails_label.setFont(QFont('Segoe UI', 10, QFont.Bold))
        self.emails = QTextEdit()
        self.emails.setMinimumHeight(60)
        self.emails.setPlaceholderText("info@example.ru\nsupport@example.ru")
        form_layout.addWidget(emails_label)
        form_layout.addWidget(self.emails)
        
        main_layout.addWidget(form_frame)
        
        log_label = QLabel("📋 Лог выполнения:")
        log_label.setFont(QFont('Segoe UI', 11, QFont.Bold))
        main_layout.addWidget(log_label)
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont('Consolas', 10))
        self.log_text.setMinimumHeight(150)
        main_layout.addWidget(self.log_text)
        
        log_btn_layout = QHBoxLayout()
        log_btn_layout.addStretch()
        
        self.clear_log_btn = QPushButton("🗑️ Очистить лог")
        self.clear_log_btn.setCursor(Qt.PointingHandCursor)
        self.clear_log_btn.setFixedSize(130, 35)
        self.clear_log_btn.clicked.connect(self.clear_log)
        log_btn_layout.addWidget(self.clear_log_btn)
        
        self.copy_log_btn = QPushButton("📋 Копировать лог")
        self.copy_log_btn.setCursor(Qt.PointingHandCursor)
        self.copy_log_btn.setFixedSize(130, 35)
        self.copy_log_btn.clicked.connect(self.copy_log)
        log_btn_layout.addWidget(self.copy_log_btn)
        
        main_layout.addLayout(log_btn_layout)
        
        logo_layout = QHBoxLayout()
        logo_layout.addStretch()
        self.logo = QLabel('ShahZodik')
        self.logo.setFont(QFont('Arial', 12, QFont.Bold))
        self.logo.setCursor(Qt.PointingHandCursor)
        self.logo.setFixedSize(110, 38)
        self.logo.setAlignment(Qt.AlignCenter)
        self.logo.mousePressEvent = self.toggle_theme
        logo_layout.addWidget(self.logo)
        main_layout.addLayout(logo_layout)
        
        scroll.setWidget(content)
        
        central_layout = QVBoxLayout(central_widget)
        central_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.addWidget(scroll)
        
        self.input_style_light = """
            QLineEdit, QTextEdit {
                background-color: #ffffff;
                color: #2c3e50;
                border: 2px solid #d0d0d0;
                border-radius: 10px;
                padding: 10px;
                font-size: 12px;
                font-family: 'Segoe UI';
            }
            QLineEdit:focus, QTextEdit:focus {
                border-color: #667eea;
            }
            QLineEdit::placeholder, QTextEdit::placeholder {
                color: #aaaaaa;
            }
        """
        
        self.input_style_dark = """
            QLineEdit, QTextEdit {
                background-color: #2d2f4a;
                color: #e0e0e0;
                border: 2px solid #4a4a6a;
                border-radius: 10px;
                padding: 10px;
                font-size: 12px;
                font-family: 'Segoe UI';
            }
            QLineEdit:focus, QTextEdit:focus {
                border-color: #8b74ff;
            }
            QLineEdit::placeholder, QTextEdit::placeholder {
                color: #7a7a9a;
            }
        """
        
        self.logo_timer = QTimer()
        self.logo_timer.timeout.connect(self.animate_logo)
        self.logo_timer.start(3000)
        self.gradient_index = 0
        self.gradients = [
            ("#e0c3fc", "#8ec5fc"), ("#a8edea", "#fed6e3"), 
            ("#fbc2eb", "#a6c1ee"), ("#ff9a9e", "#fecfef"),
            ("#a1c4fd", "#c2e9fb"), ("#d4fc79", "#96e6a1")
        ]
        
        self.apply_light_theme()
    
    def save_last_data(self):
        try:
            data = {
                'companyName': self.company_name.text(),
                'cities': self.cities.toPlainText(),
                'sites': self.sites.toPlainText(),
                'phones': self.phones.toPlainText(),
                'emails': self.emails.toPlainText(),
                'images_root': self.images_root
            }
            with open(get_save_file_path(), 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения данных: {e}")
    
    def save_services_data(self):
        try:
            data = {
                'services': '\n'.join(self.services_data.get('services', [])),
                'links': '\n'.join(self.services_data.get('links', [])),
                'prices': '\n'.join(self.services_data.get('prices', [])),
                'categories': '\n'.join(self.services_data.get('categories', [])),
                'desc': '\n\n'.join(self.services_data.get('desc', [])),
                'cities': '\n'.join(self.services_data.get('cities', []))
            }
            with open(get_services_file_path(), 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения данных услуг: {e}")
    
    def load_last_data(self):
        file_path = get_save_file_path()
        if not os.path.exists(file_path):
            self.log("📂 Нет сохраненных данных")
            return
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.company_name.setText(data.get('companyName', ''))
            self.cities.setPlainText(data.get('cities', ''))
            self.sites.setPlainText(data.get('sites', ''))
            self.phones.setPlainText(data.get('phones', ''))
            self.emails.setPlainText(data.get('emails', ''))
            if data.get('images_root'):
                self.images_root = data['images_root']
                self.images_path_input.setText(self.images_root)
            self.log("📂 Последние данные загружены")
        except Exception as e:
            self.log(f"❌ Ошибка загрузки данных: {e}")
        
        services_file = get_services_file_path()
        if os.path.exists(services_file):
            try:
                with open(services_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.services_data = {
                    'services': [s.strip() for s in data.get('services', '').split('\n') if s.strip()],
                    'links': [l.strip() for l in data.get('links', '').split('\n') if l.strip()],
                    'prices': [p.strip() for p in data.get('prices', '').split('\n') if p.strip()],
                    'categories': [c.strip() for c in data.get('categories', '').split('\n') if c.strip()],
                    'desc': [d.strip() for d in data.get('desc', '').split('\n\n') if d.strip()],
                    'cities': [c.strip() for c in data.get('cities', '').split('\n') if c.strip()]
                }
            except Exception as e:
                print(f"Ошибка загрузки данных услуг: {e}")
    
    def open_services_dialog(self):
        initial_data = {
            'services': '\n'.join(self.services_data.get('services', [])),
            'links': '\n'.join(self.services_data.get('links', [])),
            'prices': '\n'.join(self.services_data.get('prices', [])),
            'categories': '\n'.join(self.services_data.get('categories', [])),
            'desc': '\n\n'.join(self.services_data.get('desc', [])),
            'cities': '\n'.join(self.services_data.get('cities', []))
        }
        dialog = ServicesDialog(self, initial_data)
        dialog.exec_()
    
    def start_services_script(self):
        if not self.services_data:
            self.log("❌ Нет данных для услуг")
            return
        
        data = self.get_data()
        data['services'] = self.services_data.get('services', [])
        data['links'] = self.services_data.get('links', [])
        data['prices'] = self.services_data.get('prices', [])
        data['categories'] = self.services_data.get('categories', [])
        data['services_desc'] = self.services_data.get('desc', [])
        data['services_cities'] = self.services_data.get('cities', [])
        
        if not data['services']:
            self.log("❌ Нет услуг для добавления")
            return
        
        images_folder = os.path.join(self.images_root, 'services')
        if not os.path.exists(images_folder):
            self.log(f"⚠️ Папка с картинками не найдена: {images_folder}")
            os.makedirs(images_folder, exist_ok=True)
            self.log(f"✅ Папка создана: {images_folder}")
        
        self.log_text.clear()
        self.log(f"▶️ Запуск: Добавление услуг")
        self.log(f"💊 Услуг: {len(data['services'])}")
        if data.get('services_cities') and len(data['services_cities']) > 0:
            self.log(f"🎯 Городов из списка: {len(data['services_cities'])}")
        else:
            self.log(f"🌍 Режим: ВСЕ города на странице")
        self.log(f"📁 Папка с картинками: {images_folder}")
        
        self.save_last_data()
        self.save_services_data()
        
        for btn in self.action_buttons:
            btn.setEnabled(False)
        
        self.runner = ScriptRunner(self.script_services, data, images_folder, self.browser_port)
        self.runner.log_signal.connect(self.log)
        self.runner.finished_signal.connect(lambda success: self.on_finished(success))
        self.runner.start()
    
    # ============================================================
    # ГЛАВНАЯ ФУНКЦИЯ — ЗАПУСК БРАУЗЕРА СО ВСЕМИ ФЛАГАМИ
    # ============================================================
    def start_browser(self):
        try:
            port = 9230
            self.browser_port = port
            
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
            ]
            
            chrome_path = None
            for path in chrome_paths:
                if os.path.exists(path):
                    chrome_path = path
                    break
            
            if not chrome_path:
                self.log("❌ Chrome не найден. Убедитесь, что он установлен.")
                return
            
            # ПОСТОЯННЫЙ ПРОФИЛЬ
            user_data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chrome_profile")
            if not os.path.exists(user_data_dir):
                os.makedirs(user_data_dir)
                self.log("📁 Создан новый профиль браузера")
            else:
                self.log("📁 Используется существующий профиль браузера")
            
            auth_url = "https://passport.yandex.ru/pwl-yandex/auth/add?retpath=https%3A%2F%2Fbusiness.yandex.ru%2Fab%2Fpromo%2Fpromocode10"
            
            # ============================================================
            # ВСЕ ФЛАГИ ДЛЯ РАБОТЫ В ФОНЕ (как в твоих скриптах!)
            # ============================================================
            cmd = f'"{chrome_path}" --remote-debugging-port={port} --user-data-dir="{user_data_dir}" --disable-features=OutOfBlinkCors --disable-background-timer-throttling --disable-renderer-backgrounding --disable-background-networking --disable-backgrounding-occluded-windows --disable-session-crashed-bubble --disable-infobars --disable-features=TranslateUI --disable-sync --no-first-run "{auth_url}"'
            
            self.browser_process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            self.browser_status.setText(f"✅ Браузер запущен на порту {port}")
            self.browser_status.setStyleSheet("color: #43e97b; font-weight: bold;")
            self.start_browser_btn.setEnabled(False)
            self.close_browser_btn.setEnabled(True)
            self.log(f"🚀 Браузер запущен на порту {port}")
            self.log(f"📁 Профиль: {user_data_dir}")
            self.log(f"🔒 Профиль постоянный — авторизация сохранится")
            self.log(f"💡 ТЕПЕРЬ МОЖНО СВЕРНУТЬ БРАУЗЕР — СКРИПТ ПРОДОЛЖИТ РАБОТАТЬ!")
            self.log(f"✅ Добавлены все флаги для фоновой работы")
            
        except Exception as e:
            self.log(f"❌ Ошибка запуска браузера: {str(e)}")

    def close_browser(self):
        try:
            if self.browser_process:
                self.browser_process.terminate()
                self.browser_process = None
            self.browser_status.setText("⚪ Браузер остановлен | Порт: 9230")
            self.browser_status.setStyleSheet("color: #888888;")
            self.start_browser_btn.setEnabled(True)
            self.close_browser_btn.setEnabled(False)
            self.log("⏹ Браузер закрыт")
        except Exception as e:
            self.log(f"❌ Ошибка закрытия браузера: {str(e)}")
        
    def browse_images_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Выберите КОРНЕВУЮ папку с картинками", self.images_root)
        if folder:
            self.images_root = folder
            self.images_path_input.setText(folder)
            self.log(f"📁 Выбрана корневая папка: {folder}")
            self.save_last_data()
            
    def refresh_scripts(self):
        self.log("🔄 Обновление...")
        if getattr(sys, 'frozen', False):
            base_path = os.path.dirname(sys.executable)
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        self.refresh_paths(base_path)
        scripts_path = os.path.join(base_path, 'Скрипты')
        scripts = {
            'basic.back.js': self.script_basic,
            'full.back.js': self.script_full,
            'services.back.js': self.script_services,
            'media.back.js': self.script_media
        }
        changes = []
        for name, path in scripts.items():
            if not os.path.exists(path):
                changes.append(f"❌ {name} отсутствует")
        if changes:
            for change in changes:
                self.log(change)
        else:
            self.log("✅ Все скрипты актуальны")
        
    def animate_logo(self):
        color1, color2 = self.gradients[self.gradient_index]
        self.logo.setStyleSheet(f"""
            QLabel {{
                border-radius: 19px;
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 {color1}, stop: 1 {color2});
                color: white;
                font-weight: bold;
            }}
            QLabel:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                    stop: 0 {color2}, stop: 1 {color1});
            }}
        """)
        self.gradient_index = (self.gradient_index + 1) % len(self.gradients)
        
    def apply_light_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget, QScrollArea, QFrame, QLabel {
                background-color: #f5f7fa;
            }
            QLabel { color: #2c3e50; border: none; }
            QFrame { border: none; }
            QScrollArea { border: none; }
            QPushButton { border-radius: 22px; font-weight: bold; }
        """)
        self.company_name.setStyleSheet(self.input_style_light)
        self.cities.setStyleSheet(self.input_style_light)
        self.sites.setStyleSheet(self.input_style_light)
        self.phones.setStyleSheet(self.input_style_light)
        self.emails.setStyleSheet(self.input_style_light)
        self.log_text.setStyleSheet("""
            QTextEdit {
                border: 2px solid #d0d0d0;
                border-radius: 12px;
                padding: 10px;
                background-color: #ffffff;
                color: #333333;
            }
        """)
        self.clear_log_btn.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                color: #333333;
                border: none;
                border-radius: 17px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #d0d0d0; }
        """)
        self.copy_log_btn.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                color: #333333;
                border: none;
                border-radius: 17px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #d0d0d0; }
        """)
        self.browse_images_btn.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                color: #333333;
                border: none;
                border-radius: 17px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #d0d0d0; }
        """)
        for widget in self.findChildren(QLabel):
            if widget.text() == "⚡ Yandex Business Master":
                widget.setStyleSheet("color: #667eea; border: none; background-color: transparent;")
                break
        
    def apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow, QWidget, QScrollArea, QFrame, QLabel {
                background-color: #1a1b2f;
            }
            QLabel { color: #e0e0e0; border: none; }
            QFrame { border: none; }
            QScrollArea { border: none; }
            QPushButton { border-radius: 22px; font-weight: bold; }
        """)
        self.company_name.setStyleSheet(self.input_style_dark)
        self.cities.setStyleSheet(self.input_style_dark)
        self.sites.setStyleSheet(self.input_style_dark)
        self.phones.setStyleSheet(self.input_style_dark)
        self.emails.setStyleSheet(self.input_style_dark)
        self.log_text.setStyleSheet("""
            QTextEdit {
                border: 2px solid #4a4a6a;
                border-radius: 12px;
                padding: 10px;
                background-color: #2d2f4a;
                color: #b8b8ff;
            }
        """)
        self.clear_log_btn.setStyleSheet("""
            QPushButton {
                background-color: #3d3f5a;
                color: #e0e0e0;
                border: none;
                border-radius: 17px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #4d4f6a; }
        """)
        self.copy_log_btn.setStyleSheet("""
            QPushButton {
                background-color: #3d3f5a;
                color: #e0e0e0;
                border: none;
                border-radius: 17px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #4d4f6a; }
        """)
        self.browse_images_btn.setStyleSheet("""
            QPushButton {
                background-color: #3d3f5a;
                color: #e0e0e0;
                border: none;
                border-radius: 17px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #4d4f6a; }
        """)
        for widget in self.findChildren(QLabel):
            if widget.text() == "⚡ Yandex Business Master":
                widget.setStyleSheet("color: #8b74ff; border: none; background-color: transparent;")
                break
        
    def toggle_theme(self, event):
        if self.dark_mode:
            self.apply_light_theme()
        else:
            self.apply_dark_theme()
        self.dark_mode = not self.dark_mode
        self.log("✨ Тема изменена")
        
    def log(self, message):
        self.log_text.append(message)
        cursor = self.log_text.textCursor()
        cursor.movePosition(cursor.End)
        self.log_text.setTextCursor(cursor)
        
    def clear_log(self):
        self.log_text.clear()
        
    def copy_log(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.log_text.toPlainText())
        self.log("📋 Лог скопирован")
        
    def get_data(self):
        return {
            'companyName': self.validate_company_name(self.company_name.text()),
            'cities': [c.strip() for c in self.cities.toPlainText().split('\n') if c.strip()],
            'sites': [s.strip() for s in self.sites.toPlainText().split('\n') if s.strip()],
            'phones': [p.strip() for p in self.phones.toPlainText().split('\n') if p.strip()],
            'emails': [e.strip() for e in self.emails.toPlainText().split('\n') if e.strip()]
        }
        
    def validate_data(self, data):
        if not data['companyName']:
            QMessageBox.warning(self, "Ошибка", "Введите название компании")
            return False
        if not data['cities']:
            QMessageBox.warning(self, "Ошибка", "Введите хотя бы один город")
            return False
        if not data['sites']:
            QMessageBox.warning(self, "Ошибка", "Введите хотя бы один сайт")
            return False
        if not data['phones']:
            QMessageBox.warning(self, "Ошибка", "Введите хотя бы один телефон")
            return False
        main_lengths = [len(data['cities']), len(data['sites']), len(data['phones'])]
        if data['emails']:
            main_lengths.append(len(data['emails']))
        if len(set(main_lengths)) > 1:
            QMessageBox.warning(self, "Ошибка", 
                f"Количество городов, сайтов и телефонов должно совпадать:\n"
                f"Города: {main_lengths[0]}\nСайты: {main_lengths[1]}\nТелефоны: {main_lengths[2]}\n"
                f"Email: {main_lengths[3] if len(main_lengths) > 3 else 'не указаны'}")
            return False
        return True
        
    def run_script(self, script_path, action_name, images_subfolder):
        if not os.path.exists(script_path):
            self.log(f"❌ Скрипт не найден: {script_path}")
            QMessageBox.warning(self, "Ошибка", f"Скрипт не найден:\n{script_path}\n\nНажмите 'Обновить всё'")
            return
        
        data = self.get_data()
        if not self.validate_data(data):
            return
        
        images_folder = os.path.join(self.images_root, images_subfolder)
        if not os.path.exists(images_folder):
            self.log(f"⚠️ Папка с картинками не найдена: {images_folder}")
            os.makedirs(images_folder, exist_ok=True)
            self.log(f"✅ Папка создана: {images_folder}")
        
        self.log_text.clear()
        self.log(f"▶️ Запуск: {action_name}")
        self.log(f"📊 Данные: {len(data['cities'])} городов, {len(data['sites'])} сайтов, {len(data['phones'])} телефонов")
        if data['emails']:
            self.log(f"📧 Email: {len(data['emails'])} адресов")
        self.log(f"📁 Папка с картинками: {images_folder}")
        self.log(f"🌐 Порт браузера: {self.browser_port}")
        self.log(f"💡 МОЖНО СВЕРНУТЬ БРАУЗЕР — СКРИПТ ПРОДОЛЖИТ РАБОТАТЬ")
        
        self.save_last_data()
        for btn in self.action_buttons:
            btn.setEnabled(False)
        
        self.runner = ScriptRunner(script_path, data, images_folder, self.browser_port)
        self.runner.log_signal.connect(self.log)
        self.runner.finished_signal.connect(lambda success: self.on_finished(success))
        self.runner.start()
        
    def on_finished(self, success):
        for btn in self.action_buttons:
            btn.setEnabled(True)
        if success:
            self.log("✅ Готово!")
        else:
            self.log("❌ Завершено с ошибками")
        
    def start_basic(self):
        self.run_script(self.script_basic, "Базовое наполнение", "bazovoe")
        
    def start_full(self):
        self.run_script(self.script_full, "Полное наполнение", "polnoe")
        
    def start_media(self):
        self.run_script(self.script_media, "Картинки и описание", "media")

def get_save_file_path():
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, 'last_data.json')

def get_services_file_path():
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, 'services_data.json')

def main():
    app = QApplication(sys.argv)
    app.setFont(QFont('Segoe UI', 10))
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()