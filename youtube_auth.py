# youtube_auth.py
import os
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/youtube"]

def get_youtube_service():
    """
    Runs installed app flow, opens browser and returns a googleapiclient service object.
    Requires client_secret.json (downloaded from Google Cloud Console).
    """
    if not os.path.exists("client_secret.json"):
        raise FileNotFoundError("client_secret.json not found in project folder. Download from Google Cloud Console and place it here.")

    flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
    creds = flow.run_local_server(port=8080, open_browser=True)
    service = build("youtube", "v3", credentials=creds)
    return service

def create_playlist(service, title, description="Imported from Spotify", privacy="private"):
    body = {
        "snippet": {"title": title, "description": description},
        "status": {"privacyStatus": privacy}
    }
    req = service.playlists().insert(part="snippet,status", body=body)
    res = req.execute()
    return res["id"]

def search_video(service, query, max_results=3):
    """
    Search and return best matching videoId or None
    """
    res = service.search().list(part="snippet", q=query, maxResults=max_results, type="video").execute()
    items = res.get("items", [])
    if not items:
        return None
    # take top result
    return items[0]["id"]["videoId"]

def add_video_to_playlist(service, playlist_id, video_id):
    body = {
        "snippet": {
            "playlistId": playlist_id,
            "resourceId": {"kind": "youtube#video", "videoId": video_id}
        }
    }
    return service.playlistItems().insert(part="snippet", body=body).execute()
