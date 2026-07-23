import hashlib
from typing import Set, Optional
from collections import OrderedDict

class Deduplicator:
    def __init__(self, max_history_size: int = 100):
        self.max_history_size = max_history_size
        self._last_hash: Optional[str] = None
        self._history_hashes: OrderedDict[str, bool] = OrderedDict()

    @staticmethod
    def compute_hash(text: str) -> str:
        """Compute SHA-256 hash of normalized text."""
        normalized = text.strip()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def is_duplicate(self, text: str) -> bool:
        """
        Check if the text is empty, a consecutive duplicate, or in session history.
        Returns True if text should be skipped (is duplicate/invalid).
        """
        if not text or not text.strip():
            return True

        text_hash = self.compute_hash(text)

        # Check consecutive duplicate
        if text_hash == self._last_hash:
            return True

        # Check session history duplicate
        if text_hash in self._history_hashes:
            return True

        return False

    def record(self, text: str) -> None:
        """Record a new unique clip in memory."""
        if not text or not text.strip():
            return

        text_hash = self.compute_hash(text)
        self._last_hash = text_hash

        self._history_hashes[text_hash] = True
        self._history_hashes.move_to_end(text_hash)

        # Enforce max history size
        if len(self._history_hashes) > self.max_history_size:
            self._history_hashes.popitem(last=False)

    def clear(self) -> None:
        """Clear deduplication history."""
        self._last_hash = None
        self._history_hashes.clear()
