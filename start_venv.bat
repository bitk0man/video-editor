@echo off
REM Скрипт для запуска видео редактора в виртуальном окружении (Windows)

echo 🚀 Запуск видео редактора в виртуальном окружении...

REM Переходим в папку проекта
cd /d "%~dp0"

REM Проверяем существование виртуального окружения
if not exist "video_editor_venv" (
    echo 📦 Создаю виртуальное окружение...
    python -m venv video_editor_venv
)

REM Активируем виртуальное окружение
echo 🔧 Активирую виртуальное окружение...
call video_editor_venv\Scripts\activate.bat

REM Проверяем и устанавливаем зависимости
echo 📥 Проверяю зависимости...
pip install -r requirements.txt --quiet

REM Запускаем программу
echo 🎬 Запускаю видео редактор...
echo.
python video_editor_working.py

pause