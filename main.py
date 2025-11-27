
import os
import sys
from services.library_service import LibraryService
from services.playlist_manager import PlaylistManager
from services.enhanced_playback_service import EnhancedPlaybackService
from ui.console_interface import ConsoleInterface

class RealMusicPlayer:

    def __init__(self):
        self.library_service = None
        self.playlist_manager = PlaylistManager()
        self.playback_service = EnhancedPlaybackService()
        self.ui = ConsoleInterface()

        # Connect playback service to playlist manager
        self.playback_service.set_current_playlist(self.playlist_manager.get_current_playlist())

    def initialize_library(self):
        """Initialize the music library"""
        print("🎵 Welcome to Real MP3 Music Player! 🎵")
        print("="*50)

        # Get music directory
        while True:
            print(f"\nDefault music directory: {os.path.join(os.path.expanduser('~'), 'Music')}")
            choice = input("Use default directory? (y/n): ").lower().strip()

            if choice == 'y':
                music_dir = None
                break
            elif choice == 'n':
                music_dir = input("Enter music directory path: ").strip()
                if not os.path.exists(music_dir):
                    print("Directory not found!")
                    continue
                break
            else:
                print("Please enter 'y' or 'n'")

        # Initialize library
        self.library_service = LibraryService(music_dir)

        if not self.library_service.songs:
            print("No MP3 files found in the music directory!")
            print("Please add some MP3 files and restart the application.")
            return False

        return True

    def run(self):
        """Main application loop"""
        if not self.initialize_library():
            return

        # Add some songs to the main playlist for demonstration
        songs = self.library_service.get_all_songs()
        if songs:
            print("\nAdding first few songs to Main Playlist...")
            for song in songs[:5]:  # Add first 5 songs
                self.playlist_manager.current_playlist.add_song(song)
                print(f"Added '{song['title']}'")

        print(f"\nLibrary loaded with {len(songs)} songs!")
        print("Type 'help' or '?' for available commands")

        while True:
            try:
                # Display current status
                status = self.playback_service.get_playback_status()
                current_playlist = self.playlist_manager.get_current_playlist()

                print(f"\n{'='*60}")
                if status['current_song']:
                    state = "Playing" if status['is_playing'] and not status['is_paused'] else "Paused" if status['is_paused'] else "Stopped"
                    print(f"🎵 {state}: {status['current_song']['title']} by {status['current_song']['artist']}")
                    if status['position'] > 0:
                        duration = status['current_song']['duration']
                        pos_str = f"{int(status['position']//60)}:{int(status['position']%60):02d}"
                        dur_str = f"{duration//60}:{duration%60:02d}"
                        print(f"   Position: {pos_str} / {dur_str}")
                else:
                    print("🎵 No song loaded")

                print(f"Playlist: {current_playlist.name} ({current_playlist.size} songs)")
                print(f"Volume: {int(status['volume'] * 100)}% | Repeat: {status['repeat_mode']} | Party: {'ON' if status['party_mode_active'] else 'OFF'}")

                # Get user command
                command = input("\n> ").strip().lower()

                if command in ['exit', 'quit', 'q']:
                    break
                elif command in ['help', '?']:
                    self.show_help()
                elif command == 'play':
                    self.playback_service.play_song()
                elif command == 'pause':
                    self.playback_service.toggle_pause()
                elif command == 'stop':
                    self.playback_service.stop()
                elif command == 'next':
                    self.playback_service.next_track()
                elif command == 'prev':
                    self.playback_service.previous_track()
                elif command.startswith('vol '):
                    try:
                        vol = float(command.split()[1]) / 100
                        self.playback_service.set_volume(vol)
                    except (ValueError, IndexError):
                        print("Usage: vol <0-100>")
                elif command == 'vol+':
                    self.playback_service.volume_up()
                elif command == 'vol-':
                    self.playback_service.volume_down()
                elif command == 'repeat':
                    self.playback_service.toggle_repeat_mode()
                elif command == 'auto':
                    self.playback_service.toggle_auto_advance()
                elif command == 'party':
                    self.playback_service.toggle_party_mode()
                    print(f"🎉 Party mode: {'ON' if self.playback_service.party_mode_active else 'OFF'}")
                elif command == 'playlist' or command == 'pl':
                    self.show_current_playlist()
                elif command == 'library' or command == 'lib':
                    self.show_library_summary()
                elif command.startswith('search '):
                    query = command[7:]  # Remove 'search '
                    self.search_and_display(query)
                elif command.startswith('artist '):
                    artist = command[7:]  # Remove 'artist '
                    self.filter_by_artist(artist)
                elif command.startswith('album '):
                    album = command[6:]  # Remove 'album '
                    self.filter_by_album(album)
                elif command.startswith('genre '):
                    genre = command[6:]  # Remove 'genre '
                    self.filter_by_genre(genre)
                elif command.startswith('add '):
                    title = command[4:]  # Remove 'add '
                    self.add_song_to_playlist(title)
                elif command.startswith('remove '):
                    title = command[7:]  # Remove 'remove '
                    self.remove_song_from_playlist(title)
                elif command.startswith('playnext '):
                    title = command[9:]  # Remove 'playnext '
                    self.add_to_play_next(title)
                elif command == 'shuffle':
                    self.playlist_manager.shuffle_current_playlist()
                    print("✨ Shuffled current playlist!")
                elif command == 'history':
                    self.show_listening_history()
                elif command == 'queue':
                    self.show_queue_status()
                elif command == 'playlists':
                    self.show_all_playlists()
                elif command.startswith('newpl '):
                    name = command[6:]  # Remove 'newpl '
                    if self.playlist_manager.create_playlist(name):
                        print(f"✅ Created playlist: {name}")
                    else:
                        print(f"❌ Playlist '{name}' already exists")
                elif command.startswith('switchpl '):
                    name = command[9:]  # Remove 'switchpl '
                    if self.playlist_manager.switch_playlist(name):
                        self.playback_service.set_current_playlist(self.playlist_manager.get_current_playlist())
                        print(f"🎵 Switched to playlist: {name}")
                    else:
                        print(f"❌ Playlist '{name}' not found")
                elif command == 'stats':
                    self.show_detailed_stats()
                elif command == 'rescan':
                    print("🔄 Rescanning music library...")
                    self.library_service.rescan_library()
                    print(f"✅ Rescan complete. Found {len(self.library_service.songs)} songs")
                elif command.startswith('setdir '):
                    new_dir = command[7:]  # Remove 'setdir '
                    if self.library_service.set_music_directory(new_dir):
                        print(f"✅ Music directory changed to: {new_dir}")
                    else:
                        print(f"❌ Directory not found: {new_dir}")
                else:
                    print("❌ Unknown command. Type 'help' for available commands.")

            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")

        print("\n👋 Thanks for using Real MP3 Music Player!")
        self.playback_service.cleanup()

    def show_help(self):
        """Display help information"""
        print("\n" + "="*60)
        print("🎵 REAL MP3 MUSIC PLAYER - HELP")
        print("="*60)
        print("PLAYBACK CONTROLS:")
        print("  play          - Play current song")
        print("  pause         - Pause/resume playback")
        print("  stop          - Stop playback")
        print("  next          - Next track")
        print("  prev          - Previous track")
        print("  vol <0-100>   - Set volume (e.g., 'vol 50')")
        print("  vol+          - Increase volume")
        print("  vol-          - Decrease volume")
        print("  repeat        - Cycle repeat mode (none/one/all)")
        print("  auto          - Toggle auto-advance")

        print("\nPLAYLIST MANAGEMENT:")
        print("  playlist, pl  - Show current playlist")
        print("  add <title>   - Add song to playlist")
        print("  remove <title>- Remove song from playlist")
        print("  shuffle       - Shuffle current playlist")
        print("  newpl <name>  - Create new playlist")
        print("  switchpl <name> - Switch to playlist")
        print("  playlists     - Show all playlists")

        print("\nLIBRARY & SEARCH:")
        print("  library, lib  - Show library summary")
        print("  search <query>- Search songs")
        print("  artist <name> - Filter by artist")
        print("  album <name>  - Filter by album")
        print("  genre <name>  - Filter by genre")
        print("  stats         - Show detailed statistics")
        print("  rescan        - Rescan music directory")
        print("  setdir <path> - Change music directory")

        print("\nQUEUE & ADVANCED:")
        print("  playnext <title> - Add to play next queue")
        print("  party         - Toggle party mode")
        print("  queue         - Show queue status")
        print("  history       - Show listening history")

        print("\nGENERAL:")
        print("  help, ?       - Show this help")
        print("  exit, quit, q - Exit application")

    def show_current_playlist(self):
        """Display current playlist"""
        playlist = self.playlist_manager.get_current_playlist()
        songs = playlist.get_all_songs()

        current_title = None
        if self.playback_service.current_song:
            current_title = self.playback_service.current_song['title']

        self.ui.show_playlist(playlist.name, songs, current_title)

    def show_library_summary(self):
        """Show library summary"""
        songs = self.library_service.get_all_songs()
        print(f"\n📚 Music Library Summary")
        print(f"Total Songs: {len(songs)}")
        print(f"Directory: {self.library_service.music_directory}")

        if songs:
            print(f"\nRecent additions:")
            for song in songs[-5:]:  # Show last 5 songs
                duration_str = f"{song['duration']//60}:{song['duration']%60:02d}"
                print(f"  • {song['title']} by {song['artist']} ({duration_str})")

    def search_and_display(self, query: str):
        """Search and display results"""
        results = self.library_service.search_songs(query)
        self.ui.show_search_results(query, results)

        if results:
            print(f"\nCommands: 'add <title>' to add to playlist")

    def filter_by_artist(self, artist: str):
        """Filter and display by artist"""
        songs = self.library_service.filter_songs_by_artist(artist)
        self.ui.show_filtered_songs("artist", artist, songs)

    def filter_by_album(self, album: str):
        """Filter and display by album"""
        songs = self.library_service.filter_songs_by_album(album)
        self.ui.show_filtered_songs("album", album, songs)

    def filter_by_genre(self, genre: str):
        """Filter and display by genre"""
        songs = self.library_service.filter_songs_by_genre(genre)
        self.ui.show_filtered_songs("genre", genre, songs)

    def add_song_to_playlist(self, title: str):
        """Add song to current playlist"""
        song = self.library_service.find_song_by_title(title)
        if not song:
            # Try searching for partial matches
            results = self.library_service.search_songs(title)
            if len(results) == 1:
                song = results[0]
            elif len(results) > 1:
                print(f"Multiple matches found for '{title}':")
                for i, result in enumerate(results[:5], 1):
                    print(f"  {i}. {result['title']} by {result['artist']}")
                return

        if song:
            self.playlist_manager.current_playlist.add_song(song)
            print(f"✅ Added '{song['title']}' by {song['artist']} to playlist")
        else:
            print(f"❌ Song '{title}' not found")

    def remove_song_from_playlist(self, title: str):
        """Remove song from current playlist"""
        if self.playlist_manager.current_playlist.remove_song(title):
            print(f"✅ Removed '{title}' from playlist")
        else:
            print(f"❌ Song '{title}' not found in playlist")

    def add_to_play_next(self, title: str):
        """Add song to play next queue"""
        song = self.library_service.find_song_by_title(title)
        if song:
            self.playback_service.add_to_play_next(song)
            print(f"⏭️  Added '{song['title']}' to play next queue")
        else:
            print(f"❌ Song '{title}' not found")

    def show_listening_history(self):
        """Show listening history"""
        history = self.playback_service.listening_history.get_history()
        self.ui.show_listening_history(history)

    def show_queue_status(self):
        """Show queue status"""
        status = {
            'play_next_size': self.playback_service.play_next_queue.size(),
            'party_mode_active': self.playback_service.party_mode_active,
            'party_queue_size': self.playback_service.party_mode.size(),
            'history_size': self.playback_service.listening_history.size()
        }
        self.ui.show_queue_status(status)

    def show_all_playlists(self):
        """Show all playlists"""
        playlist_info = {}
        current_name = self.playlist_manager.current_playlist.name

        for name, playlist in self.playlist_manager.playlists.items():
            playlist_info[name] = playlist.size

        self.ui.show_all_playlists(playlist_info, current_name)

    def show_detailed_stats(self):
        """Show detailed library statistics"""
        stats = self.library_service.generate_library_stats()
        if stats:
            print("\n" + "="*60)
            print("📊 DETAILED MUSIC LIBRARY STATISTICS")
            print("="*60)

            print(f"📁 Directory: {stats['music_directory']}")
            print(f"🎵 Total Songs: {stats['total_songs']}")

            # Duration stats
            total_hours = stats['total_duration'] // 3600
            total_minutes = (stats['total_duration'] % 3600) // 60
            avg_minutes = stats['avg_duration'] // 60
            avg_seconds = stats['avg_duration'] % 60

            print(f"⏱️  Total Duration: {total_hours}h {total_minutes}m")
            print(f"📊 Average Song Length: {avg_minutes}m {avg_seconds:.0f}s")

            # Top artists
            print(f"\n🎤 Top Artists:")
            sorted_artists = sorted(stats['artists'].items(), key=lambda x: x[1], reverse=True)
            for artist, count in sorted_artists[:10]:
                if artist != "Unknown Artist":
                    print(f"  {artist}: {count} songs")

            # Top genres
            print(f"\n🎸 Genres:")
            for genre, count in sorted(stats['genres'].items(), key=lambda x: x[1], reverse=True):
                if genre != "Unknown":
                    print(f"  {genre}: {count} songs")

            # Years
            if stats['years']:
                print(f"\n📅 Years:")
                for year, count in sorted(stats['years'].items(), reverse=True)[:10]:
                    if year:
                        print(f"  {year}: {count} songs")



# Running the application
if __name__ == "__main__":
    try:
        import pygame
        import mutagen
        print("✅ All required packages found")
    except ImportError as e:
        print("❌ Missing required package!")
        print("Please install required packages:")
        print("pip install pygame mutagen")
        print(f"Error: {e}")
        exit(1)

    # Run the application
    app = RealMusicPlayer()
    app.run()
