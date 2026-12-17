import sqlite3
from datetime import datetime, timezone
from typing import Protocol


class FeedbackStore(Protocol):
    def record(self, *, conversation_id: str, rating: int, comment: str | None = None) -> None: ...
    def close(self) -> None: ...


class SqliteFeedbackStore:
    """Durable seam for user feedback consumed by evaluation workflows."""

    def __init__(self, database_path: str = "ai_state.sqlite3") -> None:
        self._connection = sqlite3.connect(database_path, check_same_thread=False)
        self._connection.execute(
            "CREATE TABLE IF NOT EXISTS ai_feedback ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id TEXT NOT NULL, "
            "rating INTEGER NOT NULL CHECK (rating IN (-1, 1)), comment TEXT, created_at TEXT NOT NULL)"
        )
        self._connection.commit()

    def record(self, *, conversation_id: str, rating: int, comment: str | None = None) -> None:
        if rating not in (-1, 1):
            raise ValueError("rating must be -1 or 1")
        self._connection.execute(
            "INSERT INTO ai_feedback(conversation_id, rating, comment, created_at) VALUES (?, ?, ?, ?)",
            (conversation_id, rating, comment, datetime.now(timezone.utc).isoformat()),
        )
        self._connection.commit()

    def close(self) -> None:
        self._connection.close()
