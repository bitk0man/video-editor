#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Программа для работы с видео
Функции:
- Объединение нескольких видео
- Удаление/добавление звука
- Зацикливание видео на определенное время
"""

import os
import sys
import subprocess
import pkg_resources
from pathlib import Path


def check_dependencies():
    """Проверить и установить необходимые зависимости"""
    print("🔍 Проверяю зависимости...")
    
    # Путь к requirements.txt
    requirements_path = Path(__file__).parent / "requirements.txt"
    
    if not requirements_path.exists():
        print("❌ Файл requirements.txt не найден!")
        return False
    
    # Читаем зависимости
    with open(requirements_path, 'r') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    missing_packages = []
    
    for requirement in requirements:
        # Парсим название пакета (убираем версию)
        package_name = requirement.split('>=')[0].split('==')[0].split('<')[0].split('>')[0]
        
        try:
            pkg_resources.get_distribution(package_name)
            print(f"✅ {package_name} - установлен")
        except pkg_resources.DistributionNotFound:
            print(f"❌ {package_name} - не найден")
            missing_packages.append(requirement)
    
    if missing_packages:
        print(f"\n📦 Найдено {len(missing_packages)} отсутствующих пакетов:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        
        install = input("\n🚀 Установить недостающие пакеты? (y/n): ").lower().strip()
        if install == 'y' or install == 'yes':
            try:
                print("📥 Устанавливаю пакеты...")
                subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing_packages)
                print("✅ Все пакеты успешно установлены!")
                print("🔄 Перезапустите программу для применения изменений")
                return True
            except subprocess.CalledProcessError as e:
                print(f"❌ Ошибка при установке: {e}")
                print("💡 Попробуйте установить вручную: pip install -r requirements.txt")
                return False
        else:
            print("⚠️  Некоторые функции могут не работать без установленных пакетов")
            return False
    
    print("✅ Все зависимости установлены!")
    return True


# Импортируем moviepy только после проверки зависимостей
def import_moviepy():
    """Импортировать moviepy с обработкой ошибок"""
    try:
        global VideoFileClip, concatenate_videoclips, AudioFileClip, volumex
        from moviepy.editor import VideoFileClip, concatenate_videoclips, AudioFileClip
        from moviepy.audio.fx import volumex
        return True
    except ImportError:
        return False

# Глобальные переменные для moviepy
VideoFileClip = None
concatenate_videoclips = None
AudioFileClip = None
volumex = None


class VideoEditor:
    def __init__(self):
        self.video_clips = []
        
    def add_video(self, video_path):
        """Добавить видео в список для обработки"""
        if not os.path.exists(video_path):
            print(f"❌ Файл не найден: {video_path}")
            return False
        
        try:
            clip = VideoFileClip(video_path)
            self.video_clips.append(clip)
            print(f"✅ Видео добавлено: {video_path}")
            print(f"   Длительность: {clip.duration:.2f} сек")
            return True
        except Exception as e:
            print(f"❌ Ошибка при загрузке видео {video_path}: {e}")
            return False
    
    def concatenate_videos(self, output_path="merged_video.mp4"):
        """Объединить все добавленные видео"""
        if len(self.video_clips) < 2:
            print("❌ Нужно минимум 2 видео для объединения")
            return False
        
        try:
            print("🔄 Объединяю видео...")
            final_clip = concatenate_videoclips(self.video_clips)
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            print(f"✅ Видео объединено и сохранено: {output_path}")
            final_clip.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка при объединении: {e}")
            return False
    
    def remove_audio(self, input_path, output_path="video_no_audio.mp4"):
        """Удалить звук из видео"""
        try:
            print("🔄 Удаляю звук...")
            clip = VideoFileClip(input_path)
            clip_no_audio = clip.without_audio()
            clip_no_audio.write_videofile(output_path, codec='libx264')
            print(f"✅ Звук удален, сохранено: {output_path}")
            clip.close()
            clip_no_audio.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка при удалении звука: {e}")
            return False
    
    def add_audio(self, video_path, audio_path, output_path="video_with_audio.mp4"):
        """Добавить звук к видео"""
        try:
            print("🔄 Добавляю звук...")
            video_clip = VideoFileClip(video_path)
            audio_clip = AudioFileClip(audio_path)
            
            # Обрезаем аудио по длине видео или наоборот
            if audio_clip.duration > video_clip.duration:
                audio_clip = audio_clip.subclip(0, video_clip.duration)
            elif video_clip.duration > audio_clip.duration:
                # Зацикливаем аудио если оно короче видео
                loops_needed = int(video_clip.duration / audio_clip.duration) + 1
                audio_clip = concatenate_videoclips([audio_clip] * loops_needed).subclip(0, video_clip.duration)
            
            final_clip = video_clip.set_audio(audio_clip)
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            print(f"✅ Звук добавлен, сохранено: {output_path}")
            
            video_clip.close()
            audio_clip.close()
            final_clip.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка при добавлении звука: {e}")
            return False
    
    def loop_video(self, input_path, duration_minutes, output_path="looped_video.mp4"):
        """Зациклить видео на определенное количество минут"""
        try:
            print(f"🔄 Зацикливаю видео на {duration_minutes} минут...")
            clip = VideoFileClip(input_path)
            target_duration = duration_minutes * 60  # конвертируем в секунды
            
            if clip.duration >= target_duration:
                # Если видео уже длиннее нужного времени, просто обрезаем
                final_clip = clip.subclip(0, target_duration)
            else:
                # Вычисляем сколько раз нужно повторить видео
                loops_needed = int(target_duration / clip.duration) + 1
                clips_list = [clip] * loops_needed
                looped_clip = concatenate_videoclips(clips_list)
                final_clip = looped_clip.subclip(0, target_duration)
                looped_clip.close()
            
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            print(f"✅ Зацикленное видео сохранено: {output_path}")
            
            clip.close()
            final_clip.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка при зацикливании: {e}")
            return False
    
    def clear_clips(self):
        """Очистить список видео"""
        for clip in self.video_clips:
            clip.close()
        self.video_clips = []
        print("🧹 Список видео очищен")


def print_menu():
    """Показать меню программы"""
    print("\n" + "="*50)
    print("🎬 ВИДЕО РЕДАКТОР")
    print("="*50)
    print("1. Добавить видео для объединения")
    print("2. Объединить добавленные видео")
    print("3. Удалить звук из видео")
    print("4. Добавить звук к видео")
    print("5. Зациклить видео")
    print("6. Показать добавленные видео")
    print("7. Очистить список видео")
    print("0. Выход")
    print("="*50)


def get_file_path(prompt):
    """Получить путь к файлу от пользователя"""
    while True:
        path = input(prompt).strip().strip('"\'')
        if os.path.exists(path):
            return path
        print(f"❌ Файл не найден: {path}")
        retry = input("Попробовать еще раз? (y/n): ").lower()
        if retry != 'y':
            return None


def main():
    print("🎬 Добро пожаловать в Видео Редактор!")
    
    # Проверяем зависимости при запуске
    if not check_dependencies():
        print("\n⚠️  Программа может работать нестабильно без всех зависимостей")
        continue_anyway = input("Продолжить в любом случае? (y/n): ").lower().strip()
        if continue_anyway not in ['y', 'yes']:
            print("👋 До свидания!")
            return
    
    # Импортируем moviepy после проверки зависимостей
    if not import_moviepy():
        print("❌ Не удалось импортировать moviepy. Перезапустите программу.")
        return
    
    print("\n🚀 Все готово к работе!")
    editor = VideoEditor()
    
    while True:
        print_menu()
        choice = input("Выберите действие (0-7): ").strip()
        
        if choice == "0":
            print("👋 До свидания!")
            editor.clear_clips()
            break
            
        elif choice == "1":
            print("\n📁 Добавление видео для объединения")
            video_path = get_file_path("Введите путь к видео файлу: ")
            if video_path:
                editor.add_video(video_path)
                
        elif choice == "2":
            print("\n🔗 Объединение видео")
            if len(editor.video_clips) < 2:
                print("❌ Добавьте минимум 2 видео сначала (пункт 1)")
            else:
                output = input("Имя выходного файла (Enter для 'merged_video.mp4'): ").strip()
                if not output:
                    output = "merged_video.mp4"
                editor.concatenate_videos(output)
                
        elif choice == "3":
            print("\n🔇 Удаление звука")
            video_path = get_file_path("Путь к видео файлу: ")
            if video_path:
                output = input("Имя выходного файла (Enter для 'video_no_audio.mp4'): ").strip()
                if not output:
                    output = "video_no_audio.mp4"
                editor.remove_audio(video_path, output)
                
        elif choice == "4":
            print("\n🔊 Добавление звука")
            video_path = get_file_path("Путь к видео файлу: ")
            if video_path:
                audio_path = get_file_path("Путь к аудио файлу: ")
                if audio_path:
                    output = input("Имя выходного файла (Enter для 'video_with_audio.mp4'): ").strip()
                    if not output:
                        output = "video_with_audio.mp4"
                    editor.add_audio(video_path, audio_path, output)
                    
        elif choice == "5":
            print("\n🔄 Зацикливание видео")
            video_path = get_file_path("Путь к видео файлу: ")
            if video_path:
                try:
                    duration = float(input("На сколько минут зациклить: "))
                    if duration <= 0:
                        print("❌ Время должно быть больше 0")
                        continue
                    output = input("Имя выходного файла (Enter для 'looped_video.mp4'): ").strip()
                    if not output:
                        output = "looped_video.mp4"
                    editor.loop_video(video_path, duration, output)
                except ValueError:
                    print("❌ Введите корректное число")
                    
        elif choice == "6":
            print("\n📋 Добавленные видео:")
            if not editor.video_clips:
                print("📭 Список пуст")
            else:
                for i, clip in enumerate(editor.video_clips, 1):
                    print(f"{i}. Длительность: {clip.duration:.2f} сек")
                    
        elif choice == "7":
            editor.clear_clips()
            
        else:
            print("❌ Неверный выбор, попробуйте снова")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")