
import pygame
import threading
import time
from typing import Optional, Callable

class AudioPlayer:
    """Real audio player using pygame mixer"""

    def __init__(self):
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=2048)
        pygame.mixer.init()

        self.current_file: Optional[str] = None
        self.is_playing = False
        self.is_paused = False
        self.position = 0.0  # Current position in seconds
        self.duration = 0.0  # Total duration in seconds

        # Callbacks
        self.on_song_end: Optional[Callable] = None
        self.on_position_change: Optional[Callable] = None

        # Position tracking thread
        self._position_thread = None
        self._stop_position_tracking = False

    def load_song(self, file_path: str) -> bool:
        """Load a song for playback"""
        try:
            pygame.mixer.music.load(file_path)
            self.current_file = file_path
            self.position = 0.0
            return True
        except pygame.error as e:
            print(f"Error loading {file_path}: {e}")
            return False

    def play(self, start_pos: float = 0.0) -> bool:
        """Start playback"""
        if not self.current_file:
            return False

        try:
            pygame.mixer.music.play(start=start_pos)
            self.is_playing = True
            self.is_paused = False
            self.position = start_pos

            # Start position tracking
            self._start_position_tracking()
            return True
        except pygame.error as e:
            print(f"Error playing: {e}")
            return False

    def pause(self):
        """Pause playback"""
        if self.is_playing and not self.is_paused:
            pygame.mixer.music.pause()
            self.is_paused = True
            self._stop_position_tracking_thread()

    def resume(self):
        """Resume playback"""
        if self.is_playing and self.is_paused:
            pygame.mixer.music.unpause()
            self.is_paused = False
            self._start_position_tracking()

    def stop(self):
        """Stop playback"""
        pygame.mixer.music.stop()
        self.is_playing = False
        self.is_paused = False
        self.position = 0.0
        self._stop_position_tracking_thread()

    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(volume)

    def get_volume(self) -> float:
        """Get current volume"""
        return pygame.mixer.music.get_volume()

    def seek(self, position: float):
        """Seek to position (in seconds) - Limited pygame support"""
        # Note: pygame doesn't support seeking in MP3s directly
        # This would require reloading and playing from start
        print("Seeking not fully supported with pygame mixer")

    def is_busy(self) -> bool:
        """Check if currently playing"""
        return pygame.mixer.music.get_busy()

    def _start_position_tracking(self):
        """Start the position tracking thread"""
        self._stop_position_tracking = False
        if self._position_thread is None or not self._position_thread.is_alive():
            self._position_thread = threading.Thread(target=self._track_position)
            self._position_thread.daemon = True
            self._position_thread.start()

    def _stop_position_tracking_thread(self):
        """Stop the position tracking thread"""
        self._stop_position_tracking = True
        if self._position_thread:
            self._position_thread.join(timeout=0.5)

    def _track_position(self):
        """Track playback position"""
        while not self._stop_position_tracking and self.is_playing:
            if not self.is_paused and pygame.mixer.music.get_busy():
                self.position += 0.1
                if self.on_position_change:
                    self.on_position_change(self.position)
            elif not pygame.mixer.music.get_busy() and self.is_playing:
                # Song ended
                self.is_playing = False
                self.is_paused = False
                if self.on_song_end:
                    self.on_song_end()
                break

            time.sleep(0.1)

    def cleanup(self):
        """Cleanup resources"""
        self._stop_position_tracking_thread()
        pygame.mixer.quit()
