#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Видео Редактор - Пакет для работы с видео файлами

Основные модули:
- video_editor: Интерактивная программа с меню
- video_editor_simple: Упрощенная версия с примерами функций
- run: Быстрый запуск основной программы
"""

__version__ = "1.0.0"
__author__ = "Video Editor Team"
__description__ = "Программа для работы с видео: объединение, управление звуком, зацикливание"

# Экспортируем основные функции из упрощенной версии
try:
    from .video_editor_simple import (
        merge_videos,
        remove_audio,
        add_audio,
        loop_video,
        check_dependencies
    )
    
    __all__ = [
        'merge_videos',
        'remove_audio', 
        'add_audio',
        'loop_video',
        'check_dependencies'
    ]
    
except ImportError:
    # Если moviepy не установлен, экспортируем только проверку зависимостей
    try:
        from .video_editor_simple import check_dependencies
        __all__ = ['check_dependencies']
    except ImportError:
        __all__ = []

print(f"📦 Видео Редактор v{__version__} загружен")
print("💡 Для запуска интерактивной версии: python video_editor.py")