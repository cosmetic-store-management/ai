from adapters.llm import ModelDecision, ModelMessage
from agent.loop import AgentLoop
from bootstrap import build_tool_registry


class FakeLLM:
    def __init__(self) -> None:
        self.calls = 0

    def decide(self, messages: list[ModelMessage], tools: list[dict]) -> ModelDecision:
        self.calls += 1
        if self.calls == 1:
            assert any(tool["name"] == "search_products" for tool in tools)
            return ModelDecision(
                tool_name="search_products",
                tool_arguments={"query": "kem dưỡng"},
            )
        assert any(message.role == "tool" for message in messages)
        return ModelDecision(content="Đây là sản phẩm phù hợp.")


def test_single_agent_loop_decides_calls_tool_then_finishes() -> None:
    llm = FakeLLM()
    result = AgentLoop(llm, build_tool_registry(demo=True)).run(
        [ModelMessage(role="user", content="Tìm kem dưỡng")]
    )
    assert result.decision.content == "Đây là sản phẩm phù hợp."
    assert llm.calls == 2

