from collections.abc import Sequence
import sqlite3
from typing import Protocol

from adapters.llm import ModelMessage


class ConversationStore(Protocol):
    def load(self, conversation_id: str) -> Sequence[ModelMessage]:
        ...

    def append(self, conversation_id: str, messages: Sequence[ModelMessage]) -> None:
        ...


class InMemoryConversationStore:
    def __init__(self) -> None:
        self._messages: dict[str, list[ModelMessage]] = {}

    def load(self, conversation_id: str) -> Sequence[ModelMessage]:
        return tuple(self._messages.get(conversation_id, ()))

    def append(self, conversation_id: str, messages: Sequence[ModelMessage]) -> None:
        self._messages.setdefault(conversation_id, []).extend(messages)


class SqliteConversationStore:
    """Durable local adapter; replaceable with the production database adapter."""

    def __init__(self, database_path: str = "ai_state.sqlite3") -> None:
        self._connection = sqlite3.connect(database_path, check_same_thread=False)
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL
            )
            """
        )
        self._connection.commit()

    def load(self, conversation_id: str) -> Sequence[ModelMessage]:
        rows = self._connection.execute(
            "SELECT role, content FROM conversation_messages "
            "WHERE conversation_id = ? ORDER BY id",
            (conversation_id,),
        ).fetchall()
        return tuple(ModelMessage(role=role, content=content) for role, content in rows)

    def append(self, conversation_id: str, messages: Sequence[ModelMessage]) -> None:
        self._connection.executemany(
            "INSERT INTO conversation_messages(conversation_id, role, content) VALUES (?, ?, ?)",
            [(conversation_id, message.role, message.content) for message in messages],
        )
        self._connection.commit()

    def close(self) -> None:
        self._connection.close()

