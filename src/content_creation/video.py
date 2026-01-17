import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip
from moviepy.video.fx.all import colorx
from src.content_creation.components import (
                                                add_video_logo, 
                                                add_main_text_fadein_lines,
                                                add_main_text,
                                                add_channel_name
)
from src.audio.music import cut_random_music
from src.content_creation.color import get_random_dark_color

from src.helpers import random_chance


def create_video(video_path,
                 music_path,
                 logo_path,
                 font_path,
                 main_text,
                 channel_name_text,
                 main_text_style="random",
                 channel_name_size=400,
                 channel_name_rect_size=(500, 100),
                 channel_name_pos=0.8,
                 channel_name_rect_opacity=0.6,
                 rect_color=None,
                 font_size=50,
                 logo_size=200,
                 logo_position=None,
                 text_padding=100,
                 final_duration=None,
                 random_music_clip=False):
    
    video = VideoFileClip(video_path)
    video = video.fx(colorx, 1.3)             
    video = video.fl_image(lambda frame: (frame * 0.3).astype("uint8"))
    video_no_audio = video.without_audio()

    video_width, video_height = video.size
    video_duration = video.duration
    text_box_width = video_width - 2 * text_padding

    music = AudioFileClip(music_path)
    
    if random_music_clip:
        music = cut_random_music(music=music, clip_duration=video_duration)
    else:
        music = music.subclip(0, 0 + video_duration)

    video = video_no_audio.set_audio(music)

    if not rect_color:
        rect_color = get_random_dark_color()

    
    if (main_text_style == "animated") or (main_text_style == "random" and random_chance()):
        main_text_appear_func = add_main_text_fadein_lines
    else:
        main_text_appear_func = add_main_text
        text_padding += 50


    clips, rect_y_pos = main_text_appear_func(main_text=main_text, 
                                                      duration=video_duration,
                                                      font_path=font_path, 
                                                      rect_opacity=channel_name_rect_opacity,
                                                      rect_color=rect_color,
                                                      video_width=video_width, 
                                                      video_height=video_height, 
                                                      font_size=font_size, 
                                                      text_box_width=text_box_width,
                                                      padding=text_padding)
    
    if not logo_position:
        logo_position = ((video_width - logo_size)//2, (rect_y_pos - logo_size) // 2)

    # Add logo
    logo = add_video_logo(video, logo_path, logo_size=logo_size, logo_position=logo_position)

    # Add main text
    rectangle, channel_text = add_channel_name(channel_name=channel_name_text,
                                               duration=video_duration,
                                               font_path=font_path,
                                               video_width=video_width,
                                               video_height=video_height,
                                               font_size=font_size,
                                               text_size=channel_name_size,
                                               rect_size=channel_name_rect_size,
                                               rect_color=rect_color,
                                               rect_opacity=channel_name_rect_opacity,
                                               height_pos=channel_name_pos)

    final = CompositeVideoClip([video, clips, rectangle, channel_text, logo])

    if not final_duration:
        final_duration = 30
    
    final = final.subclip(0, min(final_duration, final.duration))

    params = {
        "video_path": video_path,
        "music_path": music_path,
        "logo_path": logo_path,
        "font_path": font_path,
        "main_text": main_text,
        "rect_color": rect_color,
        "font_size": font_size,
        "channel_name_size": channel_name_size,
        "channel_name_rect_size": channel_name_rect_size,
        "channel_name_pos": channel_name_pos,
        "logo_size": logo_size,
        "logo_position": logo_position,
        "final_duration": final.duration,
        "text_padding": text_padding,
        "rect_opacity": channel_name_rect_opacity,
        "main_text_style": main_text_style,
        "main_text_appear_func": main_text_appear_func.__name__,
        "random_music_clip": random_music_clip
    }

    return final, params