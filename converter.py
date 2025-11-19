# converter.py
import time
from youtube_auth import search_video, add_video_to_playlist, create_playlist

def transfer_playlist(sp_tracks, yt_service, yt_playlist_title, progress_callback=None):
    """
    sp_tracks: list of dicts with keys 'title', 'artists', 'duration_ms'
    yt_service: authenticated YouTube service
    progress_callback(percent:int, message:str) - optional
    """
    if progress_callback:
        progress_callback(0, "Creating YouTube playlist...")
    playlist_id = create_playlist(yt_service, yt_playlist_title)
    total = len(sp_tracks)
    added = 0
    skipped = 0

    for idx, t in enumerate(sp_tracks, start=1):
        query = f"{t['title']} {t['artists']}"
        if progress_callback:
            progress_callback(int((idx-1)/total*100), f"Searching: {query}")
        try:
            video_id = search_video(yt_service, query)
            if video_id:
                add_video_to_playlist(yt_service, playlist_id, video_id)
                added += 1
                if progress_callback:
                    progress_callback(int(idx/total*100), f"Added: {t['title']}")
            else:
                skipped += 1
                if progress_callback:
                    progress_callback(int(idx/total*100), f"Not found: {t['title']}")
        except Exception as e:
            skipped += 1
            if progress_callback:
                progress_callback(int(idx/total*100), f"Failed: {t['title']} ({e})")
        time.sleep(0.6)  # be polite to YouTube API
    if progress_callback:
        progress_callback(100, f"Done. Added: {added}. Skipped: {skipped}. Playlist id: {playlist_id}")
    return {"playlist_id": playlist_id, "added": added, "skipped": skipped}
