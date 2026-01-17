
import click
import yaml
import json
from datetime import datetime
import sys
import os
from pathlib import Path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))

from src.main import get_most_recent_texts, configure_logs
from src.generation.text_generation import auth_client, generate_response, generate_response_with_context
from src.generation.utils import clean_main_text
from src.validation.generation_validation import test_response
from src.validation.config_validation import validate_config
from src.helpers import format_filename, log_error_and_exit
from src.exceptions.input_exceptions import InvalidInputError
from src.content_creation.video import create_video
from src.audio.music import choose_random_music
from src.video.background import choose_random_background
from src.youtube.client import configure_youtube
from src.youtube.upload import upload_video, create_description
from src.email import send_email, sender_email, receiver_email, password

from moviepy.config import change_settings
change_settings({"IMAGEMAGICK_BINARY": r"C:\Program Files\ImageMagick-7.1.1-Q16-HDRI\magick.exe"})


class Stylize:
    BOLD = "\033[1m"
    END = "\033[0m"
    NEW_LINE = "\n"
    SKIP_LINE = "\n\n"


@click.command()
@click.option('--openai_key', type=str, required=True, help='OpenAI Key')
@click.option('--config_file_path', type=str, required=True, help='Path to the config file')
@click.option('--num_generations', type=int, required=True, help='Number of videos to generate')
@click.option('--preserve_historical_k_gens', type=int, required=False, help='Number of previous videos to take into account when generating a new video')
@click.option('--skip_on_issue', type=bool, default=False, required=False, help='True skips the generation of the video if there was at least one issue found in the main text.')
def main(openai_key, config_file_path, num_generations=1, preserve_historical_k_gens=5, skip_on_issue=False):

    # Open the config file
    #----------------------------------------------------------------------

    if not isinstance(config_file_path, str) or not Path(config_file_path).is_file():
        raise FileNotFoundError("Check the config_file_path. Either it's not a string or the file doesn't exist!")

    try:
        with open(config_file_path, "r") as f:
            config = yaml.safe_load(f)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        log_error_and_exit(f"Invalid or missing metadata file: {e}")

    validate_config(config)

    # Initialize Logging
    #----------------------------------------------------------------------

    logging = configure_logs(config)

    # Input checks
    #----------------------------------------------------------------------

    if not isinstance(openai_key, str):
        log_error_and_exit(f"Openai key should be a string. You have {type(openai_key)}")

    if not isinstance(num_generations, int) or (num_generations > 10):
        log_error_and_exit("num_generations should be an integer and should be less than or equal to 10.")

    if not isinstance(preserve_historical_k_gens, int) or (preserve_historical_k_gens > 20):
        log_error_and_exit("preserve_historical_k_gens should be an integer and should be less than or equal to 20")

    if not isinstance(skip_on_issue, bool):
        log_error_and_exit(f"skip_on_issue should be a boolean. You have {type(skip_on_issue)}")

    # Declaring variables
    #----------------------------------------------------------------------
    video_metadata_path = config["paths"]["video_metadata"]
    with open(video_metadata_path, 'r') as f:
        video_metadata = json.load(f)
    
    try:
        gen_client = auth_client(openai_key)

    except Exception as e:
        log_error_and_exit(f"Couldn't authenticate the generative model of OpenAI. Please refer to this error: {e}")

    gen_model = config["models"]["gen_model"]
    
    motivational_instructions = config["instructions"]["motivational_instructions"]
    motivational_gen_prompt = config["prompts"]["motivational_gen_prompt"]

    for gen_index in range(num_generations):

        # Main Text Generation and Validation
        #----------------------------------------------------------------------

        logging.info("="*150)
        logging.info(f"{Stylize.NEW_LINE}-------- Starting Generation [{gen_index}] --------{Stylize.NEW_LINE}")

        # If the argument for contextual generation is provided and higher than 0, then take into account historical generations
        if preserve_historical_k_gens > 0:
            try:
                previous_generations = get_most_recent_texts(video_metadata, top_k=preserve_historical_k_gens)
            except Exception as e:
                log_error_and_exit(e)

            main_text = generate_response_with_context(gen_model, gen_client, motivational_instructions, motivational_gen_prompt, previous_generations=previous_generations)
            
            logging.info(f"{Stylize.NEW_LINE}-------- Previous Generations --------{Stylize.NEW_LINE}")
            logging.info(Stylize.NEW_LINE + f"{Stylize.SKIP_LINE}".join(previous_generations) + Stylize.NEW_LINE)
        else:
            main_text = generate_response(gen_model, gen_client, motivational_instructions, motivational_gen_prompt)
        
        main_text = clean_main_text(main_text)
        test_result = test_response(main_text)

        logging.info(f"{Stylize.NEW_LINE}-------- Current Generations --------{Stylize.NEW_LINE}")
        logging.info(f"{Stylize.NEW_LINE}{main_text}")

        if test_result:
            if skip_on_issue:
                logging.warning(f"{Stylize.SKIP_LINE}Warning! Issues were found in the response: {test_result}. Skipping this generation...") 
                continue
            else:
                logging.warning(f"{Stylize.SKIP_LINE}Warning! Issues were found in the response: {test_result}.")
            
        # Video Generation
        #-------------------------------------------------------------------------
    
        background_folder_path = config["paths"]["background_folder"]
        music_folder_path = config["paths"]["music_folder"]
        
        output_directory, output_file_name = format_filename(config["output"]["filename"], config["output"]["dir"]) 
        output_file_path = output_directory / output_file_name
        output_file_path_str = str(output_file_path)

        final, video_params = create_video(
            main_text = main_text,
            video_path = choose_random_background(background_folder_path),
            music_path = choose_random_music(music_folder_path),
            logo_path = config["video_parameters"]["logo_path"],
            font_path = config["video_parameters"]["font_path"],
            channel_name_text = config["video_parameters"]["channel_name_text"],
            main_text_style = config["video_parameters"]["main_text_style"],
            channel_name_size = config["video_parameters"]["channel_name_size"],
            channel_name_rect_size = config["video_parameters"]["channel_name_rect_size"],
            channel_name_pos = config["video_parameters"]["channel_name_pos"],
            channel_name_rect_opacity = config["video_parameters"]["channel_name_rect_opacity"],
            font_size = config["video_parameters"]["font_size"],
            logo_size = config["video_parameters"]["logo_size"],
            logo_position = config["video_parameters"]["logo_position"], 
            text_padding = config["video_parameters"]["text_padding"],
            final_duration = config["video_parameters"]["final_duration"],
            random_music_clip = config["video_parameters"]["random_music_clip"]
        )

        final.write_videofile(output_file_path_str, codec="libx264", audio_codec="aac", fps=final.fps)

        # Generate title for the video
        #-------------------------------------------------------------------------

        video_title_prompt = config["prompts"]["video_title_prompt"] + main_text
        video_title_instruction = config["instructions"]["video_title_instructions"]

        video_title = generate_response(gen_model, gen_client, video_title_instruction, video_title_prompt)

        logging.info(f"{Stylize.NEW_LINE}-------- Title Generation --------{Stylize.NEW_LINE}")
        logging.info(f"{Stylize.NEW_LINE}{video_title}")

        # Upload to YouTube
        #-------------------------------------------------------------------------

        youtube_client = configure_youtube(config)

        privacy_status = config["upload_parameters"]["privacy_status"]
        category_id = config["upload_parameters"]["category_id"]
        description = create_description(main_text, video_params["music_path"])

        upload_response = upload_video(
            youtube=youtube_client,
            file=output_file_path_str,
            title=video_title,
            description=description,
            categoryId=category_id,  
            privacyStatus=privacy_status
        )

        logging.info(f"{Stylize.NEW_LINE}-------- Video Upload --------{Stylize.NEW_LINE}")
        logging.info(f"{Stylize.NEW_LINE}Upload complete. Video ID: {upload_response['id']}")

        # Save the video metadata
        #-------------------------------------------------------------------------

        video_metadata[upload_response["id"]] = {
            "video_id": upload_response["id"],
            "date": datetime.today().isoformat(),
            "title": upload_response["snippet"]["title"],
            "description": upload_response["snippet"]["description"],
            "thumbnails": upload_response["snippet"]["thumbnails"],
            "categoryId": upload_response["snippet"]["categoryId"],
            "status": upload_response["status"],
            "video_file": output_file_path_str,
            "parameters": video_params
        }
        
        with open(video_metadata_path, "w") as f:
            json.dump(video_metadata, f, indent=4)
        
        email_response = send_email(
            sender_email=sender_email,
            receiver_email=receiver_email,
            password=password,
            video_metadata=video_metadata[upload_response["id"]],
            subject="Your Shorts is Uploaded to YouTube!"
        )

        logging.info(f"{Stylize.NEW_LINE}-------- Email --------{Stylize.NEW_LINE}")
        logging.info(f"{Stylize.NEW_LINE}{email_response}{upload_response['id']}")

        logging.info(f"{Stylize.NEW_LINE}-------- Done --------{Stylize.NEW_LINE}")
        logging.info(f"{Stylize.NEW_LINE}Generated, Uploaded, Saved, Reported! {output_file_path_str}")


if __name__ == "__main__":
    main()



