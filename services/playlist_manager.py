

# ====================== services/playlist_manager.py ======================
"""
services/playlist_manager.py
Playlist management service
"""
from typing import Dict, List, Any
from data_structures.linked_list import Playlist
from utils.shuffle import ShuffleAlgorithms

class PlaylistManager:
    """Service for managing playlists"""

    def __init__(self):
        self.playlists: Dict[str, Playlist] = {}
        self.current_playlist: Playlist = Playlist("Main Playlist")
        self.playlists["Main Playlist"] = self.current_playlist

    def create_playlist(self, name: str) -> bool:
        """Create a new playlist"""
        if name in self.playlists:
            return False
        self.playlists[name] = Playlist(name)
        return True

    def switch_playlist(self, name: str) -> bool:
        """Switch to a different playlist"""
        if name in self.playlists:
            self.current_playlist = self.playlists[name]
            return True
        return False

    def get_current_playlist(self) -> Playlist:
        """Get current playlist"""
        return self.current_playlist

    def shuffle_current_playlist(self):
        """Shuffle the current playlist using recursive algorithm"""
        if self.current_playlist.size > 1:
            songs = self.current_playlist.get_all_songs()
            shuffled_songs = ShuffleAlgorithms.recursive_shuffle(songs.copy())

            # Rebuild the linked list
            self.current_playlist.clear()
            for song in shuffled_songs:
                self.current_playlist.add_song(song)
