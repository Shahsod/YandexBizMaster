@echo off
chcp 65001 >nul
title Установка Yandex Business Master

echo =====================================================
echo   🚀 Yandex Business Master - Установка
echo =====================================================
echo.

:: Проверяем, что файлы есть рядом
if not exist "ProgramFiles\YandexBizMaster.exe" (
    echo ❌ Ошибка: файлы программы не найдены!
    echo    Убедитесь, что папка ProgramFiles находится рядом с install.bat
    pause
    exit /b 1
)

:: Копируем программу на рабочий стол
set "INSTALL_DIR=%USERPROFILE%\Desktop\Yandex Business Master"
echo 📁 Копирование файлов в: %INSTALL_DIR%
xcopy "ProgramFiles" "%INSTALL_DIR%\" /E /I /Y /Q

:: Создаём ярлык
set "SHORTCUT=%USERPROFILE%\Desktop\Yandex Business Master.lnk"
set "TARGET=%INSTALL_DIR%\YandexBizMaster.exe"

echo 🔗 Создание ярлыка...
(
echo Set oWS = WScript.CreateObject("WScript.Shell"^)
echo sLinkFile = "%SHORTCUT%"
echo Set oLink = oWS.CreateShortcut(sLinkFile^)
echo oLink.TargetPath = "%TARGET%"
echo oLink.WorkingDirectory = "%INSTALL_DIR%"
echo oLink.IconLocation = "%TARGET%, 0"
echo oLink.Save
) > "%TEMP%\create_shortcut.vbs"

cscript //nologo "%TEMP%\create_shortcut.vbs"
del "%TEMP%\create_shortcut.vbs" 2>nul

echo.
echo ✅ Установка завершена!
echo    📁 Папка: %INSTALL_DIR%
echo    🖥️  Ярлык на рабочем столе
echo.
echo Нажмите любую клавишу, чтобы запустить программу...
pause >nul

start "" "%INSTALL_DIR%\YandexBizMaster.exe"