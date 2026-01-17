import random
import colorsys

def get_random_dark_color():
    hue = random.random()  
    saturation = random.uniform(0.1, 0.3)  
    lightness = random.uniform(0.05, 0.12)  

    r, g, b = colorsys.hls_to_rgb(hue, lightness, saturation)
    return tuple(int(c * 255) for c in (r, g, b))