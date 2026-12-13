from pathlib import Path
from uuid import uuid4

from adapters.llm import ModelMessage
from conversation.store import SqliteConversationStore


def test_sqlite_store_persists_messages() -> None:
    path = Path(f".test-state-{uuid4().hex}.sqlite3")
    try:
        first = SqliteConversationStore(str(path))
        first.append("c1", [ModelMessage(role="user", content="Xin chào")])
        first.close()

        second = SqliteConversationStore(str(path))
        assert list(second.load("c1")) == [ModelMessage(role="user", content="Xin chào")]
        second.close()
    finally:
        path.unlink(missing_ok=True)

