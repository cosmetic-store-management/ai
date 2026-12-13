from collections.abc import Sequence

from adapters.llm import LLMAdapter, ModelDecision, ModelMessage
from tools.registry import ToolRegistry


class AgentLoop:
    """The minimal bounded single-agent loop.

    The loop is intentionally independent from LangChain/LangGraph. Those
    frameworks can implement the same decisions and state transitions later.
    """

    def __init__(self, llm: LLMAdapter, tools: ToolRegistry, max_steps: int = 6) -> None:
        self._llm = llm
        self._tools = tools
        self._max_steps = max_steps

    def run(self, messages: Sequence[ModelMessage]) -> ModelDecision:
        working = list(messages)
        for _ in range(self._max_steps):
            decision = self._llm.decide(working, self._tools.definitions())
            if not decision.tool_name:
                return decision
            if decision.tool_arguments is None:
                raise ValueError("Tool call is missing arguments")
            result = self._tools.invoke(decision.tool_name, decision.tool_arguments)
            working.append(ModelMessage(role="tool", content=repr(result)))
        raise RuntimeError("Agent exceeded its maximum tool steps")

