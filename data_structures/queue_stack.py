import heapq
from typing import List, Dict, Any, Optional

class ListeningHistory:
    """Stack implementation for listening history"""
    def __init__(self, max_size: int = 50):
        self.history: List[Dict[str, Any]] = []
        self.max_size = max_size

    def add_song(self, song_data: Dict[str, Any]):
        """Add a song to history (push)"""
        if len(self.history) >= self.max_size:
            self.history.pop(0)  # Remove oldest
        self.history.append(song_data)

    def get_last_played(self) -> Optional[Dict[str, Any]]:
        """Get last played song (peek)"""
        return self.history[-1] if self.history else None

    def get_history(self, count: int = 10) -> List[Dict[str, Any]]:
        """Get recent history"""
        return self.history[-count:] if self.history else []

    def size(self) -> int:
        return len(self.history)

class PlayNextQueue:
    """Queue implementation for play next feature"""
    def __init__(self):
        self.queue: List[Dict[str, Any]] = []

    def add_song(self, song_data: Dict[str, Any]):
        """Add song to queue (enqueue)"""
        self.queue.append(song_data)

    def get_next_song(self) -> Optional[Dict[str, Any]]:
        """Get next song from queue (dequeue)"""
        return self.queue.pop(0) if self.queue else None

    def is_empty(self) -> bool:
        return len(self.queue) == 0

    def size(self) -> int:
        return len(self.queue)

class PriorityQueueSong:
    """Wrapper for priority queue songs"""
    def __init__(self, song_data: Dict[str, Any], priority: int = 0):
        self.song_data = song_data
        self.priority = priority
        self.votes = 0

    def __lt__(self, other):
        return (-self.priority, -self.votes) < (-other.priority, -other.votes)

class PartyMode:
    """Priority queue implementation for party mode"""
    def __init__(self):
        self.priority_queue: List[PriorityQueueSong] = []
        self.song_votes: Dict[str, PriorityQueueSong] = {}

    def add_song(self, song_data: Dict[str, Any], priority: int = 0):
        """Add song to party queue"""
        song_id = f"{song_data['title']}_{song_data['artist']}"
        if song_id not in self.song_votes:
            pq_song = PriorityQueueSong(song_data, priority)
            heapq.heappush(self.priority_queue, pq_song)
            self.song_votes[song_id] = pq_song

    def upvote_song(self, title: str, artist: str) -> bool:
        """Upvote a song to increase its priority"""
        song_id = f"{title}_{artist}"
        if song_id in self.song_votes:
            self.song_votes[song_id].votes += 1
            self.song_votes[song_id].priority += 1
            heapq.heapify(self.priority_queue)
            return True
        return False

    def get_next_song(self) -> Optional[Dict[str, Any]]:
        """Get highest priority song"""
        while self.priority_queue:
            pq_song = heapq.heappop(self.priority_queue)
            song_id = f"{pq_song.song_data['title']}_{pq_song.song_data['artist']}"
            if song_id in self.song_votes:
                del self.song_votes[song_id]
                return pq_song.song_data
        return None

    def size(self) -> int:
        return len(self.priority_queue)

    def is_empty(self) -> bool:
        return len(self.priority_queue) == 0
