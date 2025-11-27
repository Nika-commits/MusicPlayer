"""
models/song.py
Enhanced song model for MP3 files
"""
import os
from typing import Dict, Any, Optional
from mutagen.mp3 import MP3
from mutagen.id3 import ID3NoHeaderError

class Song:
    """Song data model for MP3 files"""
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.filename = os.path.basename(file_path)
        self.title = ""
        self.artist = ""
        self.album = ""
        self.duration = 0  # in seconds
        self.genre = ""
        self.year = ""
        self.track_number = ""

        # Load metadata
        self._load_metadata()

    def _load_metadata(self):
        """Load metadata from MP3 file"""
        try:
            audio_file = MP3(self.file_path)

            # Get basic info
            self.duration = int(audio_file.info.length) if audio_file.info.length else 0

            # Get ID3 tags
            if audio_file.tags:
                self.title = str(audio_file.tags.get('TIT2', [''])[0]) or self._extract_title_from_filename()
                self.artist = str(audio_file.tags.get('TPE1', ['Unknown Artist'])[0])
                self.album = str(audio_file.tags.get('TALB', ['Unknown Album'])[0])
                self.genre = str(audio_file.tags.get('TCON', ['Unknown'])[0])
                self.year = str(audio_file.tags.get('TDRC', [''])[0])
                self.track_number = str(audio_file.tags.get('TRCK', [''])[0])
            else:
                # Fallback to filename
                self.title = self._extract_title_from_filename()
                self.artist = "Unknown Artist"
                self.album = "Unknown Album"
                self.genre = "Unknown"

        except (ID3NoHeaderError, Exception) as e:
            print(f"Warning: Could not read metadata for {self.filename}: {e}")
            self.title = self._extract_title_from_filename()
            self.artist = "Unknown Artist"
            self.album = "Unknown Album"
            self.genre = "Unknown"

    def _extract_title_from_filename(self) -> str:
        """Extract title from filename"""
        # Remove extension and common patterns
        title = os.path.splitext(self.filename)[0]

        # Remove common patterns like "01 - " or "Artist - "
        if ' - ' in title:
            parts = title.split(' - ')
            if len(parts) >= 2:
                title = parts[-1]  # Take the last part as title

        return title

    def to_dict(self) -> Dict[str, Any]:
        """Convert song to dictionary"""
        return {
            'file_path': self.file_path,
            'filename': self.filename,
            'title': self.title,
            'artist': self.artist,
            'album': self.album,
            'duration': self.duration,
            'genre': self.genre,
            'year': self.year,
            'track_number': self.track_number
        }

    def __str__(self):
        return f"{self.title} by {self.artist}"

    def __repr__(self):
        return f"Song('{self.file_path}')"
