import json

def del_from_youtube(youtube, video_id):
    try:
        youtube.videos().delete(id=video_id).execute()
    except Exception as e:
        raise AssertionError(f"Youtube deletion was unsuccessful because: \n\n{e}")


def del_from_data(json_path, key):
    with open(json_path, 'r') as f:
        video_metadata = json.load(f)

    if key in video_metadata:
        del video_metadata[key]
        
        with open(json_path, "w") as f:
            json.dump(video_metadata, f, indent=4)
    else:
        raise ValueError(f"Key {key} not found.")

def delete_video(youtube, json_path, key):
    try:
        del_from_youtube(youtube=youtube, video_id=key)
        print(f"Video {key} deleted successfully.")
        
        del_from_data(json_path=json_path, key=key)
        print(f"Deleted key: {key}")
        
    except Exception as e:
        print(f"Deletion failed: {e}")
    else:
        print(f"\nVideo {key} successfully removed from YouTube and database!")