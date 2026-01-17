import click
import yaml
import json


@click.command()
@click.option('--config_file_path', type=str, required=True, help='Path to the config file')
def check_entries_in_metadata(config_file_path):

    with open(config_file_path, "r") as f:
        config = yaml.safe_load(f)


    video_metadata_path = config["paths"]["video_metadata"]
    with open(video_metadata_path, 'r') as f:
        video_metadata = json.load(f) 

    print(f"There are {len(video_metadata)} entries in the video metadata file.")


if __name__ == "__main__":
    check_entries_in_metadata()