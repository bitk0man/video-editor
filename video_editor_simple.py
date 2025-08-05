#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Упрощенная версия видео редактора с примерами использования
"""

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


# Пытаемся импортировать moviepy сразу
try:
    from moviepy.editor import VideoFileClip, concatenate_videoclips, AudioFileClip
    MOVIEPY_AVAILABLE = True
except ImportError:
    VideoFileClip = None
    concatenate_videoclips = None
    AudioFileClip = None
    MOVIEPY_AVAILABLE = False

def import_moviepy():
    """Импортировать moviepy с обработкой ошибок"""
    global VideoFileClip, concatenate_videoclips, AudioFileClip, MOVIEPY_AVAILABLE
    try:
        from moviepy.editor import VideoFileClip, concatenate_videoclips, AudioFileClip
        MOVIEPY_AVAILABLE = True
        return True
    except ImportError:
        MOVIEPY_AVAILABLE = False
        return False


def merge_videos(video_paths, output_path="merged_video.mp4"):
    """
    Объединить несколько видео
    
    Args:
        video_paths (list): Список путей к видео файлам
        output_path (str): Путь для сохранения результата
    """
    print(f"🔄 Объединяю {len(video_paths)} видео...")
    
    clips = []
    for path in video_paths:
        print(f"   Загружаю: {path}")
        clip = VideoFileClip(path)
        clips.append(clip)
    
    final_clip = concatenate_videoclips(clips)
    final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
    
    # Закрываем клипы
    for clip in clips:
        clip.close()
    final_clip.close()
    
    print(f"✅ Видео объединено: {output_path}")


def remove_audio(input_path, output_path="video_no_audio.mp4"):
    """Удалить звук из видео"""
    print(f"🔇 Удаляю звук из: {input_path}")
    
    clip = VideoFileClip(input_path)
    clip_no_audio = clip.without_audio()
    clip_no_audio.write_videofile(output_path, codec='libx264')
    
    clip.close()
    clip_no_audio.close()
    
    print(f"✅ Звук удален: {output_path}")


def add_audio(video_path, audio_path, output_path="video_with_audio.mp4"):
    """Добавить звук к видео"""
    print(f"🔊 Добавляю звук к видео: {video_path}")
    
    video_clip = VideoFileClip(video_path)
    audio_clip = AudioFileClip(audio_path)
    
    # Подгоняем длину аудио под видео
    if audio_clip.duration > video_clip.duration:
        audio_clip = audio_clip.subclip(0, video_clip.duration)
    elif video_clip.duration > audio_clip.duration:
        # Зацикливаем аудио
        loops_needed = int(video_clip.duration / audio_clip.duration) + 1
        audio_clips = [audio_clip] * loops_needed
        audio_clip = concatenate_videoclips(audio_clips).subclip(0, video_clip.duration)
    
    final_clip = video_clip.set_audio(audio_clip)
    final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
    
    video_clip.close()
    audio_clip.close()
    final_clip.close()
    
    print(f"✅ Звук добавлен: {output_path}")


def loop_video(input_path, duration_minutes, output_path="looped_video.mp4"):
    """Зациклить видео на определенное время"""
    print(f"🔄 Зацикливаю видео на {duration_minutes} минут")
    
    clip = VideoFileClip(input_path)
    target_duration = duration_minutes * 60
    
    if clip.duration >= target_duration:
        final_clip = clip.subclip(0, target_duration)
    else:
        loops_needed = int(target_duration / clip.duration) + 1
        clips_list = [clip] * loops_needed
        looped_clip = concatenate_videoclips(clips_list)
        final_clip = looped_clip.subclip(0, target_duration)
        looped_clip.close()
    
    final_clip.write_videofile(output_path, codec='libx264', audio_codec='aac')
    
    clip.close()
    final_clip.close()
    
    print(f"✅ Зацикленное видео: {output_path}")


# Примеры использования
if __name__ == "__main__":
    print("🎬 Примеры использования видео редактора")
    
    # Проверяем зависимости при запуске
    if not check_dependencies():
        print("\n⚠️  Некоторые функции могут не работать без всех зависимостей")
        sys.exit(1)
    
    # Проверяем импорт moviepy
    if not MOVIEPY_AVAILABLE:
        if not import_moviepy():
            print("❌ Не удалось импортировать moviepy. Проверьте установку.")
            sys.exit(1)
    
    print("✅ MoviePy успешно импортирован!")
    print()
    
    # Пример 1: Объединение видео
    print("📝 Пример 1 - Объединение видео:")
    print("merge_videos(['video1.mp4', 'video2.mp4', 'video3.mp4'], 'result.mp4')")
    print()
    
    # Пример 2: Удаление звука
    print("📝 Пример 2 - Удаление звука:")
    print("remove_audio('input_video.mp4', 'silent_video.mp4')")
    print()
    
    # Пример 3: Добавление звука
    print("📝 Пример 3 - Добавление звука:")
    print("add_audio('silent_video.mp4', 'music.mp3', 'video_with_music.mp4')")
    print()
    
    # Пример 4: Зацикливание
    print("📝 Пример 4 - Зацикливание на 5 минут:")
    print("loop_video('short_video.mp4', 5, 'long_video.mp4')")
    print()
    
    print("💡 Для запуска интерактивной версии используйте: python video_editor.py")
    
    # Раскомментируйте нужные строки для использования:
    
    # merge_videos(['video1.mp4', 'video2.mp4'], 'merged.mp4')
    # remove_audio('input.mp4', 'no_sound.mp4')
    # add_audio('video.mp4', 'audio.mp3', 'with_sound.mp4')
    # loop_video('short.mp4', 3, 'looped_3min.mp4')