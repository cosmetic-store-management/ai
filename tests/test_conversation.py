from adapters.llm import ModelDecision, ModelMessage
from agent.shopping_agent import ShoppingAgent
from bootstrap import build_tool_registry
from conversation.store import InMemoryConversationStore
from models.conversation import ChatRequest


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


def test_agent_bounds_context_window_while_persisting_full_history() -> None:
    store = InMemoryConversationStore()
    agent = ShoppingAgent(
        build_tool_registry(demo=True),
        HistoryAwareLLM(),
        store,
        max_history_messages=2,
    )
    agent.respond(ChatRequest(conversation_id="c2", message="Lượt 1"))
    agent.respond(ChatRequest(conversation_id="c2", message="Lượt 2"))
    third = agent.respond(ChatRequest(conversation_id="c2", message="Lượt 3"))

    # Sliding window takes last 2 history messages + 1 current user message = 3
    assert third.message == "history=3"
    assert len(store.load("c2")) == 6

