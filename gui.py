# gui.py
import threading
import customtkinter as ctk
from tkinter import messagebox, filedialog
from spotify_pkce import get_spotify_client, get_user_playlists, get_playlist_tracks
from youtube_auth import get_youtube_service
from converter import transfer_playlist
import time

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Spotify → YouTube Converter")
        self.geometry("900x640")
        self.resizable(True, True)

        # state
        self.sp = None
        self.yt = None
        self.playlists = []
        self.selected_playlist_id = None
        self.tracks = []

        # layout: left controls, right log
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(self, corner_radius=8)
        left.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        left.grid_rowconfigure(8, weight=1)

        right = ctk.CTkFrame(self, corner_radius=8)
        right.grid(row=0, column=1, sticky="nsew", padx=12, pady=12)
        right.grid_rowconfigure(2, weight=1)

        # Spotify auth
        ctk.CTkLabel(left, text="Spotify", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, padx=8, pady=(8,4), sticky="w")
        self.btn_spotify = ctk.CTkButton(left, text="Authenticate Spotify (PKCE)", command=self.auth_spotify)
        self.btn_spotify.grid(row=1, column=0, padx=8, pady=6, sticky="ew")

        # YouTube auth
        ctk.CTkLabel(left, text="YouTube", font=ctk.CTkFont(size=16, weight="bold")).grid(row=2, column=0, padx=8, pady=(12,4), sticky="w")
        self.btn_youtube = ctk.CTkButton(left, text="Authenticate YouTube", command=self.auth_youtube)
        self.btn_youtube.grid(row=3, column=0, padx=8, pady=6, sticky="ew")

        # Playlist select
        ctk.CTkLabel(left, text="Select Spotify Playlist", font=ctk.CTkFont(size=14)).grid(row=4, column=0, padx=8, pady=(12,4), sticky="w")
        self.playlist_combo = ctk.CTkComboBox(left, values=[], command=self.on_playlist_select)
        self.playlist_combo.grid(row=5, column=0, padx=8, pady=6, sticky="ew")

        # Preview button
        self.btn_preview = ctk.CTkButton(left, text="Load Tracks (Preview)", command=self.load_tracks, state="disabled")
        self.btn_preview.grid(row=6, column=0, padx=8, pady=6, sticky="ew")

        # Transfer options
        ctk.CTkLabel(left, text="YouTube Playlist Title", font=ctk.CTkFont(size=12)).grid(row=7, column=0, padx=8, pady=(12,4), sticky="w")
        self.entry_title = ctk.CTkEntry(left)
        self.entry_title.grid(row=8, column=0, padx=8, pady=6, sticky="ew")

        self.btn_transfer = ctk.CTkButton(left, text="Start Transfer", fg_color="#1f6feb", command=self.start_transfer, state="disabled")
        self.btn_transfer.grid(row=9, column=0, padx=8, pady=(12,8), sticky="ew")

        # Advanced options area
        ctk.CTkLabel(left, text="Advanced", font=ctk.CTkFont(size=12, weight="bold")).grid(row=10, column=0, padx=8, pady=(6,4), sticky="w")
        self.chk_preview_only = ctk.CTkCheckBox(left, text="Preview only (don't create playlist)", command=lambda: None)
        self.chk_preview_only.grid(row=11, column=0, padx=8, pady=6, sticky="w")

        # Right side - log and list
        ctk.CTkLabel(right, text="Track Preview", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, sticky="w", padx=8, pady=6)
        self.listbox = ctk.CTkTextbox(right, height=220)
        self.listbox.grid(row=1, column=0, sticky="nsew", padx=8, pady=4)

        ctk.CTkLabel(right, text="Progress & Log", font=ctk.CTkFont(size=14, weight="bold")).grid(row=2, column=0, sticky="w", padx=8, pady=6)
        self.logbox = ctk.CTkTextbox(right, height=200)
        self.logbox.grid(row=3, column=0, sticky="nsew", padx=8, pady=4)

        self.progress = ctk.CTkProgressBar(right, width=400)
        self.progress.grid(row=4, column=0, pady=8, padx=8, sticky="ew")

    # ---------- helpers ----------
    def append_log(self, text):
        self.logbox.configure(state="normal")
        self.logbox.insert("end", f"{time.strftime('%H:%M:%S')}  {text}\n")
        self.logbox.see("end")
        self.logbox.configure(state="disabled")

    def set_progress(self, fraction):
        self.progress.set(fraction)

    # ---------- actions ----------
    def auth_spotify(self):
        def _auth():
            try:
                self.append_log("Starting Spotify PKCE flow...")
                self.sp = get_spotify_client()
                self.append_log("Spotify authenticated.")
                self.playlists = get_user_playlists(self.sp)
                names = [p["name"] for p in self.playlists]
                self.playlist_combo.configure(values=names)
                self.btn_preview.configure(state="normal")
                self.append_log(f"Loaded {len(self.playlists)} playlists.")
            except Exception as e:
                self.append_log(f"Spotify auth failed: {e}")
                messagebox.showerror("Spotify Auth Error", str(e))
        threading.Thread(target=_auth, daemon=True).start()

    def auth_youtube(self):
        def _auth():
            try:
                self.append_log("Starting YouTube OAuth...")
                self.yt = get_youtube_service()
                self.append_log("YouTube authenticated.")
                if self.sp and self.playlists:
                    self.btn_transfer.configure(state="normal")
            except Exception as e:
                self.append_log(f"YouTube auth failed: {e}")
                messagebox.showerror("YouTube Auth Error", str(e))
        threading.Thread(target=_auth, daemon=True).start()

    def on_playlist_select(self, choice):
        idx = self.playlist_combo.get()
        # find index
        try:
            i = self.playlist_combo._values.index(idx)
            self.selected_playlist_id = self.playlists[i]["id"]
            self.entry_title.delete(0, "end")
            self.entry_title.insert(0, self.playlists[i]["name"])
            self.append_log(f"Selected playlist: {idx}")
        except Exception:
            pass

    def load_tracks(self):
        if not self.sp or not self.selected_playlist_id:
            messagebox.showwarning("Missing", "Authenticate Spotify and select a playlist first.")
            return
        def _load():
            self.append_log("Fetching tracks...")
            tracks = get_playlist_tracks(self.sp, self.selected_playlist_id)
            self.tracks = tracks
            self.listbox.configure(state="normal")
            self.listbox.delete("1.0", "end")
            for t in tracks:
                self.listbox.insert("end", f"{t['title']} — {t['artists']}\n")
            self.listbox.configure(state="disabled")
            self.append_log(f"Loaded {len(tracks)} tracks.")
        threading.Thread(target=_load, daemon=True).start()

    def start_transfer(self):
        if not self.yt:
            messagebox.showwarning("YouTube not authenticated", "Authenticate YouTube first.")
            return
        if not self.tracks:
            messagebox.showwarning("No tracks", "Load tracks first.")
            return
        title = self.entry_title.get().strip() or "Converted Playlist"
        def progress_cb(percent, message):
            # percent 0..100
            self.set_progress(percent/100.0)
            self.append_log(message)

        def _transfer():
            self.append_log("Starting transfer...")
            res = transfer_playlist(self.tracks, self.yt, title, progress_callback=progress_cb)
            self.append_log(f"Transfer finished. Added: {res['added']}, Skipped: {res['skipped']}.")
            messagebox.showinfo("Done", f"Transfer finished. Added: {res['added']}, Skipped: {res['skipped']}.")
        threading.Thread(target=_transfer, daemon=True).start()

if __name__ == "__main__":
    app = App()
    app.mainloop()
