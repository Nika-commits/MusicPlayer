from typing import Optional, List, Dict, Any

class SongNode:
    """Node for the doubly linked list representing a playlist"""
    def __init__(self, song_data: Dict[str, Any]):
        self.song_data = song_data
        self.next: Optional['SongNode'] = None
        self.prev: Optional['SongNode'] = None

    def __str__(self):
        return f"{self.song_data['title']} by {self.song_data['artist']}"

class Playlist:
    """Doubly linked list implementation for playlist management"""
    def __init__(self, name: str = "Default Playlist"):
        self.name = name
        self.head: Optional[SongNode] = None
        self.tail: Optional[SongNode] = None
        self.current: Optional[SongNode] = None
        self.size = 0

    def add_song(self, song_data: Dict[str, Any]):
        """Add a song to the end of the playlist"""
        new_node = SongNode(song_data)
        if not self.head:
            self.head = self.tail = self.current = new_node
        else:
            new_node.prev = self.tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def remove_song(self, title: str) -> bool:
        """Remove a song by title"""
        current = self.head
        while current:
            if current.song_data['title'].lower() == title.lower():
                if current.prev:
                    current.prev.next = current.next
                else:
                    self.head = current.next

                if current.next:
                    current.next.prev = current.prev
                else:
                    self.tail = current.prev

                if current == self.current:
                    self.current = current.next or current.prev

                self.size -= 1
                return True
            current = current.next
        return False

    def next_song(self) -> Optional[SongNode]:
        """Move to next song"""
        if self.current and self.current.next:
            self.current = self.current.next
        return self.current

    def prev_song(self) -> Optional[SongNode]:
        """Move to previous song"""
        if self.current and self.current.prev:
            self.current = self.current.prev
        return self.current

    def get_all_songs(self) -> List[Dict[str, Any]]:
        """Get all songs as a list"""
        songs = []
        current = self.head
        while current:
            songs.append(current.song_data)
            current = current.next
        return songs

    def is_empty(self) -> bool:
        """Check if playlist is empty"""
        return self.size == 0

    def clear(self):
        """Clear all songs from playlist"""
        self.head = self.tail = self.current = None
        self.size = 0
