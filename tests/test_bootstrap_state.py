from pathlib import Path
from uuid import uuid4

from app.main import create_app
from bootstrap import AISettings, bootstrap_runtime


def test_app_can_boot_with_persistent_state(monkeypatch) -> None:
    state_path = Path(f".test-bootstrap-{uuid4().hex}.sqlite3")
    try:
        monkeypatch.setenv("AI_STATE_DB", str(state_path))
        app = create_app(demo=True)
        assert app.state.conversation_store is not None
        app.state.conversation_store.close()
        app.state.feedback_store.close()
        app.state.customer_context_store.close()
    finally:
        state_path.unlink(missing_ok=True)


def test_global_bootstrap_reads_settings_from_env(monkeypatch) -> None:
    monkeypatch.setenv("BACKEND_URL", "http://127.0.0.1:4000/")
    monkeypatch.setenv("AI_CATALOG_MODE", "demo")
    settings = AISettings.from_env()
    assert settings.backend_url == "http://127.0.0.1:4000"
    runtime = bootstrap_runtime(settings=settings)
    assert runtime.shopping_agent is not None
    assert runtime.tools.search_products("kem")[0].product_id == "demo-product-001"


def test_no_scattered_init_files_exist() -> None:
    ai_root = Path(__file__).resolve().parent.parent
    init_files = [
        p for p in ai_root.iterdir()
        if p.is_dir() and not p.name.startswith(".") and (p / "__init__.py").exists()
    ]
    assert init_files == []
