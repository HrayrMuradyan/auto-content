import googleapiclient

from src.mappings import file_name_music_mapping
from src.audio.helpers import get_music_name_from_path


def upload_video(youtube, file, title, description="", categoryId="22", privacyStatus="public"):
    request_body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": categoryId,
        },
        "status": {
            "privacyStatus": privacyStatus,
            "selfDeclaredMadeForKids": False,
        }
    }

    media_file = googleapiclient.http.MediaFileUpload(file, mimetype="video/*", resumable=True)

    request = youtube.videos().insert(
        part="snippet,status",
        body=request_body,
        media_body=media_file
    )

    response = None
    while response is None:
        _, response = request.next_chunk()

    return response




def create_description(main_text, music_path):
    music_name = file_name_music_mapping[get_music_name_from_path(music_path)]

    return f"""▶ Copy the quote below 👇
    
            "{main_text}"
            
            🔥 Your inner power fades without daily attention. @PowerYourMotive 🔥
            
            🎵 {music_name} 
            
            ▶ Follow for daily motivation  
            ▶ Write your thoughts in the comments  
            ▶ More content on IG & TikTok: @PowerYourMotive
            
            #Motivation #Inspiration #DailyInspiration #MindsetShift #SuccessQuotes #Shorts #MotivationalVideo"""