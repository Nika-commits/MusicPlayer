
# ====================== ui/console_interface.py ======================
"""
ui/console_interface.py
Enhanced console interface
"""
from typing import List, Dict, Any

class ConsoleInterface:
    """Enhanced console-based user interface"""

    @staticmethod
    def show_playlist(playlist_name: str, songs: List[Dict[str, Any]], current_song_title: str = None):
        """Display playlist contents"""
        print(f"\n🎵 Playlist: '{playlist_name}'")
        if not songs:
            print("  (empty)")
            return

        for i, song in enumerate(songs, 1):
            current_marker = "▶️ " if (current_song_title and
                                    song['title'] == current_song_title) else "   "
            duration_str = f"{song['duration']//60}:{song['duration']%60:02d}"
            print(f"  {current_marker}{i}. {song['title']} by {song['artist']} ({duration_str})")

    @staticmethod
    def show_search_results(query: str, results: List[Dict[str, Any]]):
        """Display search results"""
        if results:
            print(f"\n🔍 Search Results for '{query}': ({len(results)} found)")
            for i, song in enumerate(results[:20], 1):  # Show max 20 results
                duration_str = f"{song['duration']//60}:{song['duration']%60:02d}"
                print(f"  {i}. {song['title']} by {song['artist']} - {song['album']} ({duration_str})")
            if len(results) > 20:
                print(f"  ... and {len(results) - 20} more")
        else:
            print(f"❌ No songs found matching '{query}'")

    @staticmethod
    def show_filtered_songs(filter_type: str, filter_value: str, songs: List[Dict[str, Any]]):
        """Show filtered songs"""
        if songs:
            icon = "🎤" if filter_type == "artist" else "💿" if filter_type == "album" else "🎸"
            print(f"\n{icon} {filter_type.title()}: '{filter_value}' ({len(songs)} songs)")
            for song in songs:
                duration_str = f"{song['duration']//60}:{song['duration']%60:02d}"
                if filter_type == "artist":
                    print(f"  • {song['title']} - {song['album']} ({duration_str})")
                elif filter_type == "album":
                    print(f"  • {song['title']} by {song['artist']} ({duration_str})")
                else:  # genre
                    print(f"  • {song['title']} by {song['artist']} ({duration_str})")
        else:
            print(f"❌ No songs found for {filter_type} '{filter_value}'")

    @staticmethod
    def show_all_playlists(playlists: Dict[str, int], current_playlist: str):
        """Display all playlists"""
        print("\n📋 All Playlists:")
        for name, size in playlists.items():
            current_marker = "▶️ " if name == current_playlist else "   "
            print(f"  {current_marker}{name} ({size} songs)")

    @staticmethod
    def show_queue_status(status: Dict[str, Any]):
        """Show queue status"""
        print(f"\n📊 Queue Status:")
        print(f"  Play Next Queue: {status['play_next_size']} songs")
        print(f"  Party Mode: {'ON' if status['party_mode_active'] else 'OFF'}")
        if status['party_queue_size'] > 0:
            print(f"  Party Queue: {status['party_queue_size']} songs")
        print(f"  History: {status['history_size']} songs")

    @staticmethod
    def show_listening_history(history: List[Dict[str, Any]]):
        """Show listening history"""
        if history:
            print("\n📜 Recent Listening History:")
            for i, song in enumerate(reversed(history), 1):
                print(f"  {i}. {song['title']} by {song['artist']}")
        else:
            print("📜 No listening history yet")
