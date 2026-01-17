import random
from pathlib import Path
from datetime import datetime
import logging
import sys

def random_chance():
    return random.random() < 0.5


def format_filename(output_file_name, output_directory):
    output_directory = Path(output_directory)
    current_date = datetime.today().strftime('%Y-%m-%d')
    n_shorts_in_the_directory = len(list(output_directory.glob("*.mp4")))
    output_file_name = Path(output_file_name.format(NUM=n_shorts_in_the_directory, DATE=current_date))

    return output_directory, output_file_name

def log_error_and_exit(log_error_message):
    logging.error(log_error_message)
    sys.exit(1)



