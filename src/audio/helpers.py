import os

def get_music_name_from_path(music_path):
    return '_'.join(os.path.basename(music_path).split('_')[:-2])