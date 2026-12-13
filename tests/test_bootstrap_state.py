from pathlib import Path
from uuid import uuid4

from app.main import create_app


def test_app_can_boot_with_persistent_state(monkeypatch) -> None:
    state_path = Path(f".test-bootstrap-{uuid4().hex}.sqlite3")
    try:
        monkeypatch.setenv("AI_STATE_DB", str(state_path))
        app = create_app(demo=True)
        assert app.state.conversation_store is not None
        app.state.conversation_store.close()
    finally:
        state_path.unlink(missing_ok=True)
