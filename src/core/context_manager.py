from datetime import datetime, timezone
from typing import List, Dict


class ContextManager:
    """Manages short-term and long-term conversation memory."""

    def __init__(self, max_history: int = 20):
        self.history: List[Dict[str, str]] = []
        self.max_history = max_history

    def add_message(self, role: str, content: str):
        """Appends a timestamped message to the context history."""
        self.history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get_history(self) -> List[Dict[str, str]]:
        """Returns the current conversation context."""
        return self.history

    def get_recent(self, limit: int = 5) -> List[Dict[str, str]]:
        """Returns the most recent N conversation turns."""
        if limit <= 0:
            return []
        return self.history[-limit:]

    def prune_by_chars(self, max_chars: int = 4000) -> List[Dict[str, str]]:
        """Returns the newest slice of history fitting within max_chars."""
        budget = max(0, max_chars)
        selected: List[Dict[str, str]] = []
        for entry in reversed(self.history):
            size = len(entry.get("content", ""))
            if budget - size < 0 and selected:
                break
            if size <= budget or not selected:
                selected.append(entry)
                budget -= size
        selected.reverse()
        return selected

    def clear(self):
        """Clears the conversational context."""
        self.history = []
