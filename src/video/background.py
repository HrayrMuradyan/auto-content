import random
from pathlib import Path

def choose_random_background(video_folder_path):
    video_folder_path = Path(video_folder_path)
    all_video_files = list(video_folder_path.glob("*"))
    return str(random.choice(all_video_files))