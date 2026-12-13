from fastapi import FastAPI
import os

from agent.shopping_agent import ShoppingAgent
from adapters.langchain_openai import LangChainOpenAIAdapter
from app.chat_api import router as chat_router
from conversation.store import SqliteConversationStore
from tools.registry import build_tool_registry


def create_app(*, demo: bool | None = None) -> FastAPI:
    use_demo = demo if demo is not None else os.getenv("AI_CATALOG_MODE") == "demo"
    state_db = os.getenv("AI_STATE_DB")
    conversations = SqliteConversationStore(state_db) if state_db else None
    llm = (
        LangChainOpenAIAdapter()
        if os.getenv("AI_LLM_PROVIDER") == "langchain-openai"
        else None
    )
    agent = ShoppingAgent(
        tools=build_tool_registry(demo=use_demo),
        llm=llm,
        conversations=conversations,
    )
    app = FastAPI(title="Cosmetic Shop AI", version="0.1.0")
    app.state.shopping_agent = agent
    app.state.conversation_store = conversations
    app.include_router(chat_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "ai"}

    return app


app = create_app()

