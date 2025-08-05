#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Быстрый запуск видео редактора
"""

import sys
from pathlib import Path

# Добавляем текущую папку в путь
sys.path.insert(0, str(Path(__file__).parent))

# Импортируем и запускаем основную программу
if __name__ == "__main__":
    try:
        from video_editor import main
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        print("💡 Убедитесь, что все файлы находятся в папке video_editor")