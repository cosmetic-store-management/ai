import sqlite3
from datetime import datetime, timezone

from models.customer_context import CustomerContextRequest


class SqliteCustomerContextStore:
    """Stores only consented, shopping-related preferences; never credentials."""

    def __init__(self, database_path: str = "ai_state.sqlite3") -> None:
        self._connection = sqlite3.connect(database_path, check_same_thread=False)
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS ai_customer_context (
                conversation_id TEXT PRIMARY KEY,
                user_id TEXT,
                consent INTEGER NOT NULL,
                skin_type TEXT NOT NULL,
                concerns TEXT NOT NULL,
                budget_min_vnd INTEGER,
                budget_max_vnd INTEGER,
                ingredient_avoidance TEXT NOT NULL,
                routine_level TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        self._connection.commit()

    def save(self, context: CustomerContextRequest) -> None:
        if not context.consent:
            self.delete(context.conversation_id)
            return
        import json

        self._connection.execute(
            """
            INSERT INTO ai_customer_context
              (conversation_id, user_id, consent, skin_type, concerns, budget_min_vnd,
               budget_max_vnd, ingredient_avoidance, routine_level, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(conversation_id) DO UPDATE SET
              user_id=excluded.user_id, consent=excluded.consent, skin_type=excluded.skin_type,
              concerns=excluded.concerns, budget_min_vnd=excluded.budget_min_vnd,
              budget_max_vnd=excluded.budget_max_vnd, ingredient_avoidance=excluded.ingredient_avoidance,
              routine_level=excluded.routine_level, updated_at=excluded.updated_at
            """,
            (
                context.conversation_id,
                context.user_id,
                int(context.consent),
                context.skin_type,
                json.dumps(context.concerns, ensure_ascii=False),
                context.budget_min_vnd,
                context.budget_max_vnd,
                json.dumps(context.ingredient_avoidance, ensure_ascii=False),
                context.routine_level,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        self._connection.commit()

    def delete(self, conversation_id: str) -> None:
        self._connection.execute(
            "DELETE FROM ai_customer_context WHERE conversation_id = ?",
            (conversation_id,),
        )
        self._connection.commit()

    def close(self) -> None:
        self._connection.close()
