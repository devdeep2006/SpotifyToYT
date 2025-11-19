from spotify_pkce import get_spotify_client, get_playlist_tracks, get_user_playlists
from youtube_auth import (
    get_youtube_service,
    create_youtube_playlist,
    search_youtube_video,
    add_video_to_playlist
)

def main():
    print("Authenticating Spotify...")
    sp = get_spotify_client()

    print("\nFetching your Spotify playlists...")
    playlists = get_user_playlists(sp)

    # Show playlists
    for i, playlist in enumerate(playlists["items"]):
        print(f"{i+1}. {playlist['name']}")

    choice = int(input("\nSelect a playlist number: ")) - 1
    playlist_id = playlists["items"][choice]["id"]
    playlist_name = playlists["items"][choice]["name"]

    print("\nGetting tracks from Spotify...")
    tracks = get_playlist_tracks(sp, playlist_id)

    print("\nAuthenticating YouTube...")
    yt = get_youtube_service()

    print("\nCreating YouTube playlist...")
    yt_playlist_id = create_youtube_playlist(yt, playlist_name)
    print("YouTube playlist created:", yt_playlist_id)

    print("\nSearching and adding songs...")
    for track in tracks:
        print(f"Searching: {track}")
        video_id = search_youtube_video(yt, track)
        if video_id:
            add_video_to_playlist(yt, yt_playlist_id, video_id)
            print("✔ Added:", track)
        else:
            print("❌ Not found:", track)

    print("\nDone! Playlist transferred successfully.")


if __name__ == "__main__":
    main()
