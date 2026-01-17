import random
from pathlib import Path

def choose_random_music(music_folder_path):
    music_folder_path = Path(music_folder_path)
    all_music_files = list(music_folder_path.glob("*"))
    return str(random.choice(all_music_files))


def cut_random_music(music, clip_duration):
    max_start = max(0, music.duration - clip_duration)
    start_time = random.uniform(0, max_start)
    music_clipped = music.subclip(start_time, start_time + clip_duration)

    return music_clipped