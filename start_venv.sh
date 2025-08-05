#!/bin/bash
# Скрипт для запуска видео редактора в виртуальном окружении

echo "🚀 Запуск видео редактора в виртуальном окружении..."

# Переходим в папку проекта
cd "$(dirname "$0")"

# Проверяем существование виртуального окружения
if [ ! -d "video_editor_venv" ]; then
    echo "📦 Создаю виртуальное окружение..."
    python -m venv video_editor_venv
fi

# Активируем виртуальное окружение
echo "🔧 Активирую виртуальное окружение..."
source video_editor_venv/bin/activate

# Проверяем и устанавливаем зависимости
echo "📥 Проверяю зависимости..."
pip install -r requirements.txt --quiet

# Запускаем программу
echo "🎬 Запускаю видео редактор..."
echo ""
python video_editor_working.py