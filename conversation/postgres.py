from collections.abc import Sequence

import psycopg

from adapters.llm import ModelMessage


class PostgresConversationStore:
    """PostgreSQL-backed conversation store sharing the primary app database."""

    def __init__(self, database_url: str) -> None:
        clean_url = database_url.split("?schema=")[0] if "?schema=" in database_url else database_url
        self._conn = psycopg.connect(clean_url, autocommit=True)
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ai_messages (
                id BIGSERIAL PRIMARY KEY,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
        self._conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_ai_messages_conv ON ai_messages (conversation_id, id)"
        )

    def load(self, conversation_id: str) -> Sequence[ModelMessage]:
        rows = self._conn.execute(
            "SELECT role, content FROM ai_messages WHERE conversation_id = %s ORDER BY id ASC",
            (conversation_id,),
        ).fetchall()
        return [ModelMessage(role=row[0], content=row[1]) for row in rows]

    def append(self, conversation_id: str, messages: Sequence[ModelMessage]) -> None:
        with self._conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO ai_messages (conversation_id, role, content) VALUES (%s, %s, %s)",
                [(conversation_id, msg.role, msg.content) for msg in messages],
            )

    def close(self) -> None:
        self._conn.close()
