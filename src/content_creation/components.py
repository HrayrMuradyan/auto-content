from moviepy.editor import TextClip, ColorClip, ImageClip, VideoClip, VideoFileClip, CompositeVideoClip
import textwrap
import numpy as np


def add_logo(video, logo_path, height=200, position = (540, 660)):
    logo = (ImageClip(logo_path)
        .set_duration(video.duration)
        .resize(height=height)
        .set_pos(position))

    return logo



def add_video_logo(video, logo_video_path, logo_position, logo_size=300):
    logo_video = VideoFileClip(logo_video_path)
    w, h = logo_video.size

    def make_circle_mask(t):
        Y, X = np.ogrid[:h, :w]
        center_x, center_y = w // 2, h // 2
        radius = min(w, h) // 2
        mask = ((X - center_x)**2 + (Y - center_y)**2 <= radius**2).astype(float)
        return mask
        
    circle_mask = VideoClip(make_circle_mask, ismask=True).set_duration(logo_video.duration)

    logo_video = logo_video.set_mask(circle_mask)

    logo_video = logo_video.set_position(logo_position).resize(height=logo_size)

    return logo_video.set_duration(video.duration)



def add_channel_name(channel_name, 
                     duration, 
                     font_path, 
                     video_width=1080, 
                     video_height=1920, 
                     font_size=50, 
                     text_size=400, 
                     rect_size=(500, 100), 
                     rect_color=(0, 0, 0),
                     rect_opacity=0.6, 
                     height_pos=0.8):
    
    channel_text = TextClip(
        channel_name,
        fontsize=font_size,
        font=font_path,
        color='white',
        method='caption',
        size=(text_size, None),
        align='center'
    ).set_duration(duration)

    # --- Create the Rectangle ---
    rectangle = ColorClip(size=rect_size, color=rect_color, ismask=False)
    rectangle = rectangle.set_opacity(rect_opacity).set_duration(duration)
    
    # --- Positioning ---
    # Place rectangle at 80% of video height, centered horizontally
    rect_x = (video_width - rect_size[0]) // 2
    rect_y = int(height_pos * video_height) - rect_size[1] // 2
    rectangle = rectangle.set_position((rect_x, rect_y))
    
    # Center the text horizontally (same as before)
    text_x = (video_width - text_size) // 2
    
    # Now center the text vertically **inside** the rectangle
    text_y = rect_y + (rect_size[1] - channel_text.h) // 2
    channel_text = channel_text.set_position((text_x, text_y))

    return rectangle, channel_text



def add_main_text(main_text, 
                    duration,
                    font_path, 
                    rect_opacity=0.6,
                    rect_color=(0, 0, 0),
                    video_width=1080, 
                    video_height=1920, 
                    font_size=50, 
                    text_box_width=800,
                    padding=100,
                    line_fade_duration=None):

    # Create main text clip
    main_text_clip = TextClip(
        main_text,
        fontsize=font_size,
        font=font_path,
        color='white',
        method='caption',
        size=(text_box_width, None),
        align='center'
    ).set_duration(duration)

    # Get text size
    text_w, text_h = main_text_clip.size
    # Calculate rectangle size (add padding on all sides)
    rectangle_size = (text_box_width + padding//2, text_h + padding//2)

    # Create rectangle
    rectangle = ColorClip(size=rectangle_size, color=rect_color, ismask=False)
    rectangle = rectangle.set_opacity(rect_opacity).set_duration(duration)

    # Position rectangle so it's behind the text with padding
    rect_x = (video_width - rectangle_size[0]) // 2
    rect_y = (video_height - rectangle_size[1]) // 2
    rectangle = rectangle.set_position((rect_x, rect_y))

    # Center position of the text on the video
    center_x = (video_width - text_w) // 2
    center_y = (video_height - text_h) // 2

    main_text_clip = main_text_clip.set_position((center_x, center_y))


    return CompositeVideoClip([rectangle, main_text_clip], size=(video_width, video_height)).set_duration(duration), rect_y


def add_main_text_fadein_lines(main_text, 
                              duration,
                              font_path, 
                              rect_opacity=0.6,
                              rect_color=(0, 0, 0),
                              video_width=1080, 
                              video_height=1920, 
                              font_size=50, 
                              text_box_width=800,
                              padding=100,
                              line_fade_duration=0.7):

    # Estimate average character width
    sample_text = "The quick brown fox"
    sample_clip = TextClip(sample_text, fontsize=font_size, font=font_path, method='label')
    sample_width, line_height = sample_clip.size
    avg_char_width = sample_width / len(sample_text)

    # Wrap text
    max_chars_per_line = int(text_box_width / avg_char_width)
    wrapped_lines = textwrap.wrap(main_text, width=max_chars_per_line)
    num_lines = len(wrapped_lines)
    total_text_height = num_lines * line_height

    # Background rectangle
    rectangle_size = (text_box_width, total_text_height + padding // 2)
    rectangle = ColorClip(size=rectangle_size, color=rect_color)
    rectangle = rectangle.set_opacity(rect_opacity).set_duration(duration)
    rect_x = (video_width - rectangle_size[0]) // 2
    rect_y = (video_height - rectangle_size[1]) // 2
    rectangle = rectangle.set_position((rect_x, rect_y))

    clips = [rectangle]

    # Calculate the y of the first line so that all lines are vertically centered
    first_line_y = (video_height - total_text_height) // 2

    for i, line in enumerate(wrapped_lines):
        delay = i * line_fade_duration
        y_offset = i * line_height

        base_line_clip = TextClip(line,
                                  fontsize=font_size,
                                  font=font_path,
                                  color='white',
                                  method='caption',
                                  size=(text_box_width, None),
                                  align='center')

        w, h = base_line_clip.size
        center_x = video_width // 2
        line_center_y = first_line_y + y_offset + h // 2

        line_clip = (base_line_clip
                     .set_start(delay)
                     .set_duration(duration - delay)
                     .fadein(line_fade_duration)
                     .set_position((center_x - w // 2, line_center_y - h // 2)))

        clips.append(line_clip)

    return CompositeVideoClip(clips, size=(video_width, video_height)).set_duration(duration), rect_y