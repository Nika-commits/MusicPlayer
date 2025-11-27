import os
from typing import List, Dict, Any, Optional
from models.song import Song

class LibraryService:
    """Service for managing MP3 music library"""

    def __init__(self, music_directory: str = None):
        self.music_directory = music_directory or self._get_default_music_directory()
        self.songs: List[Song] = []
        self._scan_library()

    def _get_default_music_directory(self) -> str:
        """Get default music directory based on OS"""
        import platform
        system = platform.system()

        if system == "Windows":
            return os.path.join(os.path.expanduser("~"), "Music")
        elif system == "Darwin":  # macOS
            return os.path.join(os.path.expanduser("~"), "Music")
        else:  # Linux
            return os.path.join(os.path.expanduser("~"), "Music")

    def set_music_directory(self, directory: str):
        """Set and scan a new music directory"""
        if os.path.exists(directory):
            self.music_directory = directory
            self._scan_library()
            return True
        return False

    def _scan_library(self):
        """Scan the music directory for MP3 files"""
        self.songs.clear()

        if not os.path.exists(self.music_directory):
            print(f"Music directory not found: {self.music_directory}")
            return

        print(f"Scanning for MP3 files in: {self.music_directory}")

        # Recursively find all MP3 files
        for root, dirs, files in os.walk(self.music_directory):
            for file in files:
                if file.lower().endswith(('.mp3', '.MP3')):
                    file_path = os.path.join(root, file)
                    try:
                        song = Song(file_path)
                        self.songs.append(song)
                    except Exception as e:
                        print(f"Error processing {file}: {e}")

        print(f"Found {len(self.songs)} MP3 files")

    def rescan_library(self):
        """Rescan the library for new files"""
        self._scan_library()

    def get_all_songs(self) -> List[Dict[str, Any]]:
        """Get all songs as dictionaries"""
        return [song.to_dict() for song in self.songs]

    def find_song_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        """Find a song by title"""
        for song in self.songs:
            if song.title.lower() == title.lower():
                return song.to_dict()
        return None

    def find_song_by_filename(self, filename: str) -> Optional[Dict[str, Any]]:
        """Find a song by filename"""
        for song in self.songs:
            if song.filename.lower() == filename.lower():
                return song.to_dict()
        return None

    def filter_songs_by_artist(self, artist: str) -> List[Dict[str, Any]]:
        """Filter songs by artist"""
        return [song.to_dict() for song in self.songs
                if artist.lower() in song.artist.lower()]

    def filter_songs_by_genre(self, genre: str) -> List[Dict[str, Any]]:
        """Filter songs by genre"""
        return [song.to_dict() for song in self.songs
                if genre.lower() in song.genre.lower()]

    def filter_songs_by_album(self, album: str) -> List[Dict[str, Any]]:
        """Filter songs by album"""
        return [song.to_dict() for song in self.songs
                if album.lower() in song.album.lower()]

    def search_songs(self, query: str) -> List[Dict[str, Any]]:
        """Search songs by title, artist, album, or filename"""
        query = query.lower()
        results = []
        for song in self.songs:
            if (query in song.title.lower() or
                query in song.artist.lower() or
                query in song.album.lower() or
                query in song.filename.lower()):
                results.append(song.to_dict())
        return results

    def get_artists(self) -> List[str]:
        """Get all unique artists"""
        artists = set()
        for song in self.songs:
            if song.artist and song.artist != "Unknown Artist":
                artists.add(song.artist)
        return sorted(list(artists))

    def get_albums(self) -> List[str]:
        """Get all unique albums"""
        albums = set()
        for song in self.songs:
            if song.album and song.album != "Unknown Album":
                albums.add(song.album)
        return sorted(list(albums))

    def get_genres(self) -> List[str]:
        """Get all unique genres"""
        genres = set()
        for song in self.songs:
            if song.genre and song.genre != "Unknown":
                genres.add(song.genre)
        return sorted(list(genres))

    def generate_library_stats(self) -> Dict[str, Any]:
        """Generate comprehensive library statistics"""
        if not self.songs:
            return {}

        total_songs = len(self.songs)
        total_duration = sum(song.duration for song in self.songs)

        # Artists
        artists = {}
        for song in self.songs:
            artist = song.artist
            artists[artist] = artists.get(artist, 0) + 1

        # Albums
        albums = {}
        for song in self.songs:
            album = song.album
            albums[album] = albums.get(album, 0) + 1

        # Genres
        genres = {}
        for song in self.songs:
            genre = song.genre
            genres[genre] = genres.get(genre, 0) + 1

        # Years
        years = {}
        for song in self.songs:
            if song.year:
                years[song.year] = years.get(song.year, 0) + 1

        return {
            'total_songs': total_songs,
            'total_duration': total_duration,
            'avg_duration': total_duration / total_songs if total_songs > 0 else 0,
            'artists': artists,
            'albums': albums,
            'genres': genres,
            'years': years,
            'music_directory': self.music_directory
        }
