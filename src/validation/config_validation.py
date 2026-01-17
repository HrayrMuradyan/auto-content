import yaml
import sys
import os
import logging

required_top_keys = [
        "paths", "models", "prompts", "instructions", "output",
        "video_parameters", "youtube", "upload_parameters"
    ]

required_instructions = ["motivational_instructions", "video_title_instructions"]
required_prompts = ["motivational_gen_prompt", "video_title_prompt"]
required_models = ["gen_model"]
required_paths = ["video_metadata", "background_folder", "music_folder", "logs_directory"]
required_output = ["dir", "filename"]
required_video_params = {
  "logo_path": str,
  "font_path": str,
  "channel_name_text": str,
  "main_text_style": (str, type(None)),
  "channel_name_size": (int, float),
  "channel_name_rect_size": list,
  "channel_name_pos": float,
  "channel_name_rect_opacity": float,
  "font_size": (int, float),
  "logo_size": (int, float),
  "logo_position": (list, type(None)),
  "text_padding": (int, float),
  "final_duration": (int, float, type(None)),
  "random_music_clip": bool
}
required_youtube_params = {
    "SCOPES": list,
    "CLIENT_SECRETS_FILE": str,
    "TOKEN_PICKLE_FILE": str
}

required_upload_parameters = {
    "privacy_status": str,
    "category_id": int
}


def check_key_and_type(config_section, key, expected_type, section_name):
    if key not in config_section:
        logging.error(f"Missing {section_name} key: {key}")
        sys.exit(1)
    if not isinstance(config_section[key], expected_type):
        logging.error(f"{section_name} key {key} should be of type {expected_type}.")
        sys.exit(1)


def validate_config(config):

    # Required top-level keys
    for key in required_top_keys:
        if key not in config:
            logging.error(f"Missing top-level key: {key}")
            sys.exit(1)

    # Required low-level keys
    for instruction_key in required_instructions:
        check_key_and_type(config["instructions"], instruction_key, str, "Instruction")

    for prompt_key in required_prompts:
        check_key_and_type(config["prompts"], prompt_key, str, "Prompt")

    for model_key in required_models:
        check_key_and_type(config["models"], model_key, str, "Model")

    for path_key in required_paths:
        check_key_and_type(config["paths"], path_key, str, "Path")

    for output_key in required_output:
        check_key_and_type(config["output"], output_key, str, "Output")

    for video_parameter_key, required_dtypes in required_video_params.items():
        check_key_and_type(config["video_parameters"], video_parameter_key, required_dtypes, "Video parameter")

    for youtube_parameter_key, required_dtypes in required_youtube_params.items():
        check_key_and_type(config["youtube"], youtube_parameter_key, required_dtypes, "Youtube parameter")

    for upload_parameter_key, required_dtypes in required_upload_parameters.items():
        check_key_and_type(config["upload_parameters"], upload_parameter_key, required_dtypes, "Upload parameter")

    if not all([os.path.exists(config["paths"][key]) for key in config["paths"]]):
        logging.error(f"One of the paths provided in the config doesn't exist.")
        sys.exit(1)
    

        
