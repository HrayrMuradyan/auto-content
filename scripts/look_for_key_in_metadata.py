import click
import yaml
import json


@click.command()
@click.option('--config_file_path', type=str, required=True, help='Path to the config file')
@click.option('--key', type=str, required=True, help='Key to look in the metadata')
def look_for_key_in_metadata(config_file_path, key):

    with open(config_file_path, "r") as f:
        config = yaml.safe_load(f)


    video_metadata_path = config["paths"]["video_metadata"]
    with open(video_metadata_path, 'r') as f:
        video_metadata = json.load(f) 

    
    if key in video_metadata.keys():
        return video_metadata[key]
    else:
        print(f"The key {key} was not present in the video_metadata file: {video_metadata_path}")


if __name__ == "__main__":
    look_for_key_in_metadata()