#!/bin/bash
# Скрипт для автоматической загрузки проекта на GitHub

echo "🚀 Подготовка к загрузке на GitHub..."

# Проверяем что мы в правильной папке
if [ ! -f "video_editor_working.py" ]; then
    echo "❌ Ошибка: Запустите скрипт из папки video_editor"
    exit 1
fi

# Настраиваем Git (временные данные)
echo "📝 Настройка Git..."
git config --global user.name "Mak"
git config --global user.email "mak@example.com"

# Создаем коммит
echo "💾 Создание коммита..."
git commit -m "Initial commit: Video Editor with virtual environment and auto-dependency management"

echo ""
echo "✅ Коммит создан!"
echo ""
echo "📋 Теперь выполните следующие шаги:"
echo ""
echo "1. Откройте https://github.com"
echo "2. Нажмите 'New repository'"
echo "3. Имя репозитория: video-editor"
echo "4. НЕ ставьте галочки на README, .gitignore, license"
echo "5. Нажмите 'Create repository'"
echo ""
echo "6. После создания репозитория выполните:"
echo "   git remote add origin https://github.com/YOUR_USERNAME/video-editor.git"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "🔗 Замените YOUR_USERNAME на ваше имя пользователя GitHub"
echo ""
echo "🎉 После этого ваш проект будет загружен на GitHub!" 