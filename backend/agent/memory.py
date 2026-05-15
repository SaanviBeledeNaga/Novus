"""
backend/agent/memory.py — Per-session conversation memory management.

Maintains a BufferWindowMemory (k=5 exchanges) keyed by session_id.
Sessions expire after TTLS seconds of inactivity.
"""
from __future__ import annotations

import logging
import time
from threading import Lock

logger = logging.getLogger(__name__)

SESSION_TTL_SECONDS = 3600  # 1 hour


class ConversationMemory:
    """Stores the last k (question, answer) pairs for one session."""

    def __init__(self, k: int = 5):
        self.k = k
        self._history: list[dict] = []
        self._last_accessed: float = time.time()

    def add_exchange(self, question: str, answer: str) -> None:
        self._history.append({"role": "user", "content": question})
        self._history.append({"role": "assistant", "content": answer})
        # Keep only last k exchanges (k user + k assistant messages)
        if len(self._history) > self.k * 2:
            self._history = self._history[-(self.k * 2):]
        self._last_accessed = time.time()

    def get_history(self) -> list[dict]:
        self._last_accessed = time.time()
        return list(self._history)

    def format_for_prompt(self) -> str:
        """Format history as a readable conversation string."""
        if not self._history:
            return ""
        lines: list[str] = ["## Conversation History"]
        for msg in self._history:
            role = "User" if msg["role"] == "user" else "Assistant"
            lines.append(f"{role}: {msg['content']}")
        return "\n".join(lines)

    def clear(self) -> None:
        self._history = []

    @property
    def is_expired(self) -> bool:
        return (time.time() - self._last_accessed) > SESSION_TTL_SECONDS


class MemoryStore:
    """Thread-safe store of ConversationMemory instances keyed by session_id."""

    def __init__(self, window_k: int = 5):
        self.window_k = window_k
        self._sessions: dict[str, ConversationMemory] = {}
        self._lock = Lock()

    def get(self, session_id: str) -> ConversationMemory:
        with self._lock:
            self._evict_expired()
            if session_id not in self._sessions:
                self._sessions[session_id] = ConversationMemory(k=self.window_k)
                logger.debug("Created new memory session: %s", session_id)
            return self._sessions[session_id]

    def delete(self, session_id: str) -> None:
        with self._lock:
            self._sessions.pop(session_id, None)

    def list_sessions(self) -> list[str]:
        with self._lock:
            return list(self._sessions.keys())

    def _evict_expired(self) -> None:
        expired = [sid for sid, mem in self._sessions.items() if mem.is_expired]
        for sid in expired:
            del self._sessions[sid]
            logger.debug("Evicted expired session: %s", sid)


# Singleton store used across the application
_memory_store = MemoryStore(window_k=5)


def get_memory_store() -> MemoryStore:
    return _memory_store
