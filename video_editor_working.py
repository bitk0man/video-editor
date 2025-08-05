#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Рабочая версия видео редактора без зависаний
"""

import os
import sys
import subprocess
import pkg_resources
from pathlib import Path


def check_dependencies():
    """Проверить и установить необходимые зависимости"""
    print("🔍 Проверяю зависимости...")
    
    requirements_path = Path(__file__).parent / "requirements.txt"
    
    if not requirements_path.exists():
        print("❌ Файл requirements.txt не найден!")
        return False
    
    with open(requirements_path, 'r') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    missing_packages = []
    
    for requirement in requirements:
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
                return False
        else:
            print("⚠️  Некоторые функции могут не работать без установленных пакетов")
            return False
    
    print("✅ Все зависимости установлены!")
    return True


def lazy_import_moviepy():
    """Ленивый импорт moviepy только когда нужно"""
    try:
        from moviepy.editor import VideoFileClip, concatenate_videoclips, AudioFileClip
        return VideoFileClip, concatenate_videoclips, AudioFileClip
    except ImportError as e:
        print(f"❌ Ошибка импорта moviepy: {e}")
        return None, None, None


class VideoEditor:
    def __init__(self):
        self.video_clips = []
        self.moviepy_imported = False
        self.VideoFileClip = None
        self.concatenate_videoclips = None
        self.AudioFileClip = None
    
    def _ensure_moviepy(self):
        """Убедиться что moviepy импортирован"""
        if not self.moviepy_imported:
            print("📥 Импортирую MoviePy...")
            self.VideoFileClip, self.concatenate_videoclips, self.AudioFileClip = lazy_import_moviepy()
            if self.VideoFileClip is None:
                return False
            self.moviepy_imported = True
            print("✅ MoviePy готов к работе!")
        return True
    
    def _fix_output_path(self, output_path, default_extension=".mp4"):
        """Исправить путь выходного файла, добавив расширение если нужно"""
        if not output_path:
            return f"output{default_extension}"
        
        # Проверяем есть ли расширение
        if '.' not in os.path.basename(output_path):
            output_path += default_extension
            print(f"💡 Добавлено расширение: {output_path}")
        
        # Проверяем корректность расширения для видео
        video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm']
        file_ext = os.path.splitext(output_path)[1].lower()
        
        if default_extension == ".mp4" and file_ext not in video_extensions:
            output_path = os.path.splitext(output_path)[0] + ".mp4"
            print(f"💡 Исправлено расширение на .mp4: {output_path}")
        
        return output_path
    
    def add_video(self, video_path):
        """Добавить видео в список для обработки"""
        if not self._ensure_moviepy():
            return False
            
        if not os.path.exists(video_path):
            print(f"❌ Файл не найден: {video_path}")
            return False
        
        try:
            clip = self.VideoFileClip(video_path)
            self.video_clips.append(clip)
            print(f"✅ Видео добавлено: {video_path}")
            print(f"   Длительность: {clip.duration:.2f} сек")
            return True
        except Exception as e:
            print(f"❌ Ошибка при загрузке видео {video_path}: {e}")
            return False
    
    def concatenate_videos(self, output_path="merged_video.mp4"):
        """Объединить все добавленные видео"""
        if not self._ensure_moviepy():
            return False
            
        if len(self.video_clips) < 2:
            print("❌ Нужно минимум 2 видео для объединения")
            return False
        
        # Исправляем путь выходного файла
        output_path = self._fix_output_path(output_path, ".mp4")
        
        try:
            print("🔄 Объединяю видео...")
            final_clip = self.concatenate_videoclips(self.video_clips)
            final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
            print(f"✅ Видео объединено и сохранено: {output_path}")
            final_clip.close()
            return True
        except Exception as e:
            print(f"❌ Ошибка при объединении: {e}")
            return False
    
    def remove_audio(self, input_path, output_path="video_no_audio.mp4"):
        """Удалить звук из видео"""
        if not self._ensure_moviepy():
            return False
        
        # Исправляем путь выходного файла
        output_path = self._fix_output_path(output_path, ".mp4")
            
        try:
            print("🔄 Удаляю звук...")
            clip = self.VideoFileClip(input_path)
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
        if not self._ensure_moviepy():
            return False
        
        # Исправляем путь выходного файла
        output_path = self._fix_output_path(output_path, ".mp4")
            
        try:
            print("🔄 Добавляю звук...")
            video_clip = self.VideoFileClip(video_path)
            audio_clip = self.AudioFileClip(audio_path)
            
            if audio_clip.duration > video_clip.duration:
                audio_clip = audio_clip.subclip(0, video_clip.duration)
            elif video_clip.duration > audio_clip.duration:
                loops_needed = int(video_clip.duration / audio_clip.duration) + 1
                audio_clips = [audio_clip] * loops_needed
                audio_clip = self.concatenate_videoclips(audio_clips).subclip(0, video_clip.duration)
            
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
        if not self._ensure_moviepy():
            return False
        
        # Исправляем путь выходного файла
        output_path = self._fix_output_path(output_path, ".mp4")
            
        try:
            print(f"🔄 Зацикливаю видео на {duration_minutes} минут...")
            clip = self.VideoFileClip(input_path)
            target_duration = duration_minutes * 60
            
            if clip.duration >= target_duration:
                final_clip = clip.subclip(0, target_duration)
            else:
                loops_needed = int(target_duration / clip.duration) + 1
                clips_list = [clip] * loops_needed
                looped_clip = self.concatenate_videoclips(clips_list)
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
    print("🎬 ВИДЕО РЕДАКТОР (Рабочая версия)")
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
    print("🎬 Добро пожаловать в Видео Редактор (Рабочая версия)!")
    
    # Проверяем зависимости при запуске
    if not check_dependencies():
        print("\n⚠️  Программа может работать нестабильно без всех зависимостей")
        continue_anyway = input("Продолжить в любом случае? (y/n): ").lower().strip()
        if continue_anyway not in ['y', 'yes']:
            print("👋 До свидания!")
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