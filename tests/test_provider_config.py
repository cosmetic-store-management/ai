from app.main import create_app


def test_default_app_does_not_require_llm_provider(monkeypatch) -> None:
    monkeypatch.delenv("AI_LLM_PROVIDER", raising=False)
    app = create_app(demo=True)
    assert app.state.shopping_agent is not None

