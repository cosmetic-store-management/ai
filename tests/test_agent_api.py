from adapters.llm import ModelDecision, ModelMessage
from agent.shopping_agent import ShoppingAgent
from models.conversation import ChatRequest
from tools.registry import build_tool_registry


class FakeLLM:
    def decide(self, messages: list[ModelMessage], tools: list[dict]) -> ModelDecision:
        if any(message.role == "tool" for message in messages):
            return ModelDecision(content="Đã tìm thấy sản phẩm.")
        return ModelDecision(
            tool_name="search_products",
            tool_arguments={"query": "kem dưỡng"},
        )


def test_chat_uses_injected_agent_loop() -> None:
    agent = ShoppingAgent(build_tool_registry(demo=True), llm=FakeLLM())
    response = agent.respond(
        ChatRequest(conversation_id="c1", message="Tìm kem dưỡng")
    )
    assert response.message == "Đã tìm thấy sản phẩm."

