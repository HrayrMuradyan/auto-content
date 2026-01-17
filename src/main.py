from datetime import datetime
from pathlib import Path
import logging
from src.exceptions.input_exceptions import InvalidInputError

class Stylize:
    BOLD = "\033[1m"
    END = "\033[0m"
    NEW_LINE = "\n"
    SKIP_LINE = "\n\n"

def get_most_recent_texts(video_metadata, top_k=5):

    if not isinstance(video_metadata, dict):
        raise InvalidInputError("video_metadata", video_metadata, dict)

    if not isinstance(top_k, int):
        raise InvalidInputError("top_k", top_k, int)

    top_k = min(top_k, len(video_metadata))
    
    parsed = [
        (datetime.fromisoformat(entry["date"]), entry["parameters"]["main_text"])
        for entry in video_metadata.values()
    ]
    
    sorted_entries = sorted(parsed, key=lambda pair: pair[0], reverse=True)
    
    return [text for _, text in sorted_entries[:top_k]]



def configure_logs(config, filemode="a"):
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_save_dir = config["paths"]["logs_directory"]

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s\n%(message)s',
        filename= str(Path(log_save_dir) / Path(f'autocontent_{date_str}.log')),
        filemode=filemode
    )

    return logging


