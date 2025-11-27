from typing import Optional, Dict, Any
from services.audio_player import AudioPlayer
from data_structures.queue_stack import ListeningHistory, PlayNextQueue, PartyMode

class EnhancedPlaybackService:
    """Enhanced playback service with real audio playback"""

    def __init__(self):
        self.audio_player = AudioPlayer()
        self.listening_history = ListeningHistory()
        self.play_next_queue = PlayNextQueue()
        self.party_mode = PartyMode()
        self.party_mode_active = False

        self.current_song: Optional[Dict[str, Any]] = None
        self.volume = 0.7  # Default volume

        # Set up audio player callbacks
        self.audio_player.on_song_end = self._on_song_end

        # Auto-advance settings
        self.auto_advance = True
        self.repeat_mode = "none"  # "none", "one", "all"
        self.shuffle_mode = False

        # Current playlist reference (set by main app)
        self.current_playlist = None

    def set_current_playlist(self, playlist):
        """Set reference to current playlist"""
        self.current_playlist = playlist

    def play_song(self, playlist=None) -> Optional[Dict[str, Any]]:
        """Play current song with queue priority"""
        if playlist:
            self.current_playlist = playlist

        # Check play next queue first
        if not self.play_next_queue.is_empty():
            song = self.play_next_queue.get_next_song()
            return self._play_song_data(song)

        # Check party mode
        if self.party_mode_active and not self.party_mode.is_empty():
            song = self.party_mode.get_next_song()
            return self._play_song_data(song)

        # Play from current playlist
        if self.current_playlist and self.current_playlist.current:
            song = self.current_playlist.current.song_data
            return self._play_song_data(song)

        return None

    def _play_song_data(self, song_data: Dict[str, Any]) -> Dict[str, Any]:
        """Play a specific song"""
        if self.audio_player.load_song(song_data['file_path']):
            if self.audio_player.play():
                self.current_song = song_data
                self.listening_history.add_song(song_data)
                print(f"🎵 Now playing: {song_data['title']} by {song_data['artist']}")
                return song_data

        print(f"❌ Failed to play: {song_data['title']}")
        return None

    def _on_song_end(self):
        """Handle song end - auto advance if enabled"""
        if self.auto_advance:
            if self.repeat_mode == "one":
                # Repeat current song
                if self.current_song:
                    self._play_song_data(self.current_song)
            else:
                # Advance to next song
                self.next_track()

    def next_track(self) -> Optional[Dict[str, Any]]:
        """Skip to next track"""
        # Check queues first
        if not self.play_next_queue.is_empty():
            song = self.play_next_queue.get_next_song()
            return self._play_song_data(song)

        if self.party_mode_active and not self.party_mode.is_empty():
            song = self.party_mode.get_next_song()
            return self._play_song_data(song)

        # Move to next in playlist
        if self.current_playlist:
            next_node = self.current_playlist.next_song()
            if next_node:
                return self._play_song_data(next_node.song_data)
            elif self.repeat_mode == "all" and not self.current_playlist.is_empty():
                # Go back to beginning
                current = self.current_playlist.head
                if current:
                    self.current_playlist.current = current
                    return self._play_song_data(current.song_data)

        print("❌ End of playlist")
        return None

    def previous_track(self) -> Optional[Dict[str, Any]]:
        """Go to previous track"""
        if self.current_playlist:
            prev_node = self.current_playlist.prev_song()
            if prev_node:
                return self._play_song_data(prev_node.song_data)

        print("❌ No previous song")
        return None

    def pause(self):
        """Pause playback"""
        self.audio_player.pause()
        print("⏸️  Paused")

    def resume(self):
        """Resume playback"""
        self.audio_player.resume()
        if self.current_song:
            print(f"▶️  Resumed: {self.current_song['title']}")

    def toggle_pause(self):
        """Toggle pause/resume"""
        if self.audio_player.is_paused:
            self.resume()
        else:
            self.pause()

    def stop(self):
        """Stop playback"""
        self.audio_player.stop()
        print("⏹️  Stopped")

    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        volume = max(0.0, min(1.0, volume))
        self.volume = volume
        self.audio_player.set_volume(volume)
        print(f"🔊 Volume: {int(volume * 100)}%")

    def volume_up(self, step: float = 0.1):
        """Increase volume"""
        new_volume = min(1.0, self.volume + step)
        self.set_volume(new_volume)

    def volume_down(self, step: float = 0.1):
        """Decrease volume"""
        new_volume = max(0.0, self.volume - step)
        self.set_volume(new_volume)

    def toggle_repeat_mode(self):
        """Cycle through repeat modes"""
        modes = ["none", "one", "all"]
        current_index = modes.index(self.repeat_mode)
        self.repeat_mode = modes[(current_index + 1) % len(modes)]
        print(f"🔁 Repeat mode: {self.repeat_mode}")

    def toggle_auto_advance(self):
        """Toggle auto advance"""
        self.auto_advance = not self.auto_advance
        print(f"⏭️  Auto advance: {'ON' if self.auto_advance else 'OFF'}")

    def get_playback_status(self) -> Dict[str, Any]:
        """Get current playback status"""
        return {
            'current_song': self.current_song,
            'is_playing': self.audio_player.is_playing,
            'is_paused': self.audio_player.is_paused,
            'position': self.audio_player.position,
            'volume': self.volume,
            'repeat_mode': self.repeat_mode,
            'auto_advance': self.auto_advance,
            'party_mode_active': self.party_mode_active
        }

    # Queue management methods (same as before)
    def add_to_play_next(self, song: Dict[str, Any]):
        self.play_next_queue.add_song(song)

    def toggle_party_mode(self):
        self.party_mode_active = not self.party_mode_active

    def add_to_party_queue(self, song: Dict[str, Any]):
        self.party_mode.add_song(song)

    def upvote_party_song(self, title: str, artist: str) -> bool:
        return self.party_mode.upvote_song(title, artist)

    def cleanup(self):
        """Cleanup audio resources"""
        self.audio_player.cleanup()
