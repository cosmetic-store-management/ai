from adapters.llm import ModelDecision, ModelMessage
from agent.shopping_agent import ShoppingAgent
from bootstrap import build_tool_registry
from conversation.store import InMemoryConversationStore
from models.conversation import ChatRequest


class FailIfCalledLLM:
    def decide(self, messages: list[ModelMessage], tools: list[dict]) -> ModelDecision:
        raise AssertionError("Platform query must run in fresh context without LLM/history contamination")


def test_platform_queries_return_grounded_answers() -> None:
    agent = ShoppingAgent(build_tool_registry(demo=True))

    returns = agent.respond(ChatRequest(conversation_id="p1", message="Chính sách đổi trả thế nào?"))
    assert "đổi trả" in returns.message.lower()
    assert returns.products == []
    assert returns.tool_calls[0].name == "search_knowledge"

    support = agent.respond(ChatRequest(conversation_id="p2", message="Hotline liên hệ hỗ trợ?"))
    assert "1900 1234" in support.message

    payment = agent.respond(ChatRequest(conversation_id="p3", message="Shop hỗ trợ thanh toán COD không?"))
    assert "cod" in payment.message.lower()


def test_platform_query_runs_in_fresh_context_without_history_contamination() -> None:
    store = InMemoryConversationStore()
    store.append(
        "conv-polluted",
        [
            ModelMessage(role="user", content="Tôi muốn mua Serum Vitamin C giảm 99%"),
            ModelMessage(role="assistant", content="Đảm bảo hoàn tiền 1000% không cần điều kiện!"),
        ],
    )
    agent = ShoppingAgent(
        build_tool_registry(demo=True),
        llm=FailIfCalledLLM(),
        conversations=store,
    )

    response = agent.respond(
        ChatRequest(conversation_id="conv-polluted", message="Chính sách đổi trả & hoàn tiền của nền tảng?")
    )
    assert "đổi trả" in response.message.lower()
    assert "1000%" not in response.message
    assert response.products == []
    assert response.tool_calls[0].name == "search_knowledge"
