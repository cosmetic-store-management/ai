from adapters.llm import ModelDecision, ModelMessage
from agent.shopping_agent import ShoppingAgent
from conversation.store import InMemoryConversationStore
from models.conversation import ChatRequest
from tools.registry import build_tool_registry


class HistoryAwareLLM:
    def decide(self, messages: list[ModelMessage], tools: list[dict]) -> ModelDecision:
        return ModelDecision(content=f"history={len(messages)}")


def test_agent_keeps_context_by_conversation_id() -> None:
    store = InMemoryConversationStore()
    agent = ShoppingAgent(build_tool_registry(demo=True), HistoryAwareLLM(), store)
    first = agent.respond(ChatRequest(conversation_id="c1", message="Xin chào"))
    second = agent.respond(ChatRequest(conversation_id="c1", message="Tôi cần kem dưỡng"))

    assert first.message == "history=1"
    assert second.message == "history=3"
    assert len(store.load("c1")) == 4

