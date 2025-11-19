# spotify_pkce.py
from spotipy import Spotify
from spotipy.oauth2 import SpotifyPKCE
import time

# Put your Spotify client id here
SPOTIFY_CLIENT_ID = "7afb877681104b2b8d91af45b9832857"

SCOPES = "playlist-read-private playlist-read-collaborative"

def get_spotify_client():
    """
    Performs PKCE auth (no client secret needed). Opens browser to authenticate.
    Returns an authenticated spotipy.Spotify client.
    """
    sp_oauth = SpotifyPKCE(
        client_id=SPOTIFY_CLIENT_ID,
        redirect_uri= "http://127.0.0.1:8080/callback",
   # PKCE flow uses this but no dashboard change required
        scope=SCOPES,
        open_browser=True
    )

    # get_access_token may open browser and block until auth completed
    token_info = sp_oauth.get_access_token()
    # token_info may be dict or string depending on spotipy version
    if isinstance(token_info, dict):
        access_token = token_info.get("access_token")
    else:
        access_token = token_info

    sp = Spotify(auth=access_token)
    return sp

def get_user_playlists(sp, limit=50):
    items = []
    results = sp.current_user_playlists(limit=limit)
    items.extend(results.get("items", []))
    while results.get("next"):
        results = sp.next(results)
        items.extend(results.get("items", []))
    return items

def get_playlist_tracks(sp, playlist_id):
    tracks = []
    results = sp.playlist_items(playlist_id, fields="items(track(name,artists,duration_ms,album(name))),next")
    while results:
        for item in results.get("items", []):
            track = item.get("track")
            if not track: continue
            title = track.get("name")
            artists = ", ".join(a["name"] for a in track.get("artists", []))
            duration_ms = track.get("duration_ms")
            tracks.append({"title": title, "artists": artists, "duration_ms": duration_ms})
        if results.get("next"):
            results = sp.next(results)
        else:
            results = None
    return tracks
