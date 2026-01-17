import click
import json
import sys
import os
import yaml
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))
from src.youtube.client import configure_youtube
from src.youtube.remove import delete_video

@click.command()
@click.argument('config_file_path', type=click.Path(exists=True))
@click.option('--key', default=None, help='Specific video ID to delete')
@click.option('--all', 'delete_all', is_flag=True, help='Delete all videos')
def delete_videos(config_file_path, key, delete_all):

    with open(config_file_path, "r") as f:
        config = yaml.safe_load(f)

    video_metadata_path = config["paths"]["video_metadata"]

    with open(video_metadata_path, 'r') as f:
        video_metadata = json.load(f)

    youtube_client = configure_youtube(config)

    if key:
        delete_video(youtube=youtube_client, json_path=video_metadata_path, key=key)

    elif delete_all:
        if not click.confirm("Are you sure you want to delete **ALL** videos?"):
            click.echo("Aborted.")
            return

        for video_id in video_metadata.keys():
            delete_video(youtube=youtube_client, json_path=video_metadata_path, key=video_id)
    else:
        click.echo("Please provide a key or use --all to delete all videos.")


if __name__ == '__main__':
    delete_videos()