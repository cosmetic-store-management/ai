import pytest

from app.main import create_app
from bootstrap import AISettings


def test_default_app_does_not_require_llm_provider(monkeypatch) -> None:
    monkeypatch.delenv("AI_LLM_PROVIDER", raising=False)
    app = create_app(demo=True)
    assert app.state.shopping_agent is not None


def test_langchain_openai_provider_requires_api_key() -> None:
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        AISettings(llm_provider="langchain-openai", llm_api_key=None).validate()
