
# ====================== utils/shuffle.py ======================
"""
utils/shuffle.py
Recursive shuffle implementation (Week 2)
"""
import random
from typing import List, Dict, Any

class ShuffleAlgorithms:
    """Collection of shuffle algorithms"""

    @staticmethod
    def recursive_shuffle(songs: List[Dict[str, Any]], start: int = 0) -> List[Dict[str, Any]]:
        """Recursive implementation of Fisher-Yates shuffle"""
        if start >= len(songs) - 1:
            return songs

        # Choose random index from remaining elements
        rand_idx = random.randint(start, len(songs) - 1)

        # Swap current with random
        songs[start], songs[rand_idx] = songs[rand_idx], songs[start]

        # Recursively shuffle the rest
        return ShuffleAlgorithms.recursive_shuffle(songs, start + 1)

