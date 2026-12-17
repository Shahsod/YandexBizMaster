# Yandex Business Master

## 📌 Что это
Десктопное приложение для автоматического заполнения карточек организаций в Яндекс.Бизнес через браузер. Работает локально, без облачных сервисов.

## 🛠️ Стек
- **Python 3.14+** (PyQt5) — интерфейс
- **Node.js** + **Puppeteer** — управление браузером
- **Chrome** — браузер для автоматизации

## 📁 Структура проекта

YandexBizMaster/
├── main.py # Интерфейс на PyQt5
├── Скрипты/
│ ├── basic.back.js # Базовое наполнение
│ ├── full.back.js # Полное наполнение
│ ├── services.back.js # Услуги (в разработке)
│ └── media.back.js # Картинки+описание (в разработке)
├── images/ # Корневая папка с картинками
│ ├── bazovoe/ # Для базового наполнения
│ ├── polnoe/ # Для полного наполнения
│ ├── services/ # Для услуг
│ └── media/ # Для картинок и описания
├── dist/ # Собранный EXE (после сборки)
├── package.json # Зависимости Node.js
└── README.md # Этот файл


## 🚀 Как работает
1. Пользователь запускает браузер через кнопку "Запустить браузер" (порт 9230)
2. Вводит данные (название, города, сайты, телефоны, email)
3. Нажимает одну из 4 кнопок
4. Скрипт автоматически заполняет карточки в Яндекс.Бизнес
5. Картинки подгружаются по названиям из папок

## 🎯 Готовые функции
- ✅ Запуск браузера с портом 9230
- ✅ Светлая/тёмная тема
- ✅ Базовое наполнение (2 картинки)
- ✅ Полное наполнение (все блоки, кроме видео)
- ✅ Лог выполнения с копированием/очисткой
- ✅ Кнопка "Обновить всё"

## 🔑 Ключевые XPath (используются в скриптах)
```javascript
// Название компании
input.Textinput-Control[name="a_n"]

// Кнопка "Продолжить"
//button[contains(@class, "CreateForm-Submit")]

// Круглосуточно
//div[contains(@class, "ya-business-chip")]//div[contains(text(), "Круглосуточно")]

// Email (XPath)
//*[@id="root"]/div/div[2]/div[2]/div/div[3]/div[1]/div[7]/div/div[2]/div/span/span/label/span[2]/input

Картинки (поиск по ключевым словам)
Базовое (bazovoe/):
логотип, logo, лого → блок Логотип

интерьер, interior, intrier, внутри → блок Интерьер

Полное (polnoe/):
логотип, logo, лого → Логотип

услуги, services, услуг → Услуги

доступность, accessibility, доступ, пандус, инвалид → Доступность

вход, enter → Вход

интерьер, interior, intrier, внутри → Интерьер

оборудование, devices, оборуд, техника → Оборудование

экстерьер, exterior, снаружи, фасад → Экстерьер

🏃 Запуск

Для разработки:
bash
python main.py
Сборка EXE:
bash

C:\Users\sodikov.sf\AppData\Roaming\Python\Python314\Scripts\pyinstaller --onefile --windowed --name "YandexBizMaster" --paths "C:\Users\sodikov.sf\AppData\Roaming\Python\Python314\site-packages" --hidden-import PyQt5 --hidden-import PyQt5.QtWidgets --hidden-import PyQt5.QtCore --hidden-import PyQt5.QtGui --hidden-import PyQt5.QtNetwork --hidden-import PyQt5.QtPrintSupport main.py

Готовый EXE в папке dist/

📦 Зависимости
Python:
bash
pip install PyQt5 pyinstaller
Node.js:
bash
npm install puppeteer
🐞 Известные нюансы
Браузер должен быть запущен с портом 9230 (кнопка в интерфейсе)

При сборке EXE нужно добавить скрытые импорты PyQt5

Картинки должны быть в форматах: jpg, jpeg, png, webp, gif, bmp

📌 Что нужно доделать
□ Кнопка "Добавить услуги"
□ Кнопка "Картинки и описание"
□ Тестирование всех сценариев
👤 Автор
ShahZodik

text

---

## 📁 Как создать и где сохранить

1. **Открой папку проекта** (например, `C:\Users\sodikov.sf\Desktop\Яндекс Бизнес Мастер\`)

2. **Создай новый текстовый файл** → назови его `README.md`
   - Windows: ПКМ → Создать → Текстовый документ → переименовать в `README.md`

3. **Открой файл в любом редакторе** (Блокнот, VS Code, Notepad++)

4. **Вставь туда текст** (который я дал выше)

5. **Сохрани**

---

**Всё! Теперь в новом чате просто скажи:**
"У меня есть проект Yandex Business Master. Все файлы приложены. Прочитай README.md и продолжай работу."
