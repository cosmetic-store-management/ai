from collections.abc import Sequence
from dataclasses import dataclass, field

from adapters.llm import LLMAdapter, ModelDecision, ModelMessage
from models.actions import PendingAction
from models.conversation import ProductCard, ToolCallRecord
from tools.registry import ToolRegistry


@dataclass
class LoopResult:
    decision: ModelDecision
    products: list[ProductCard] = field(default_factory=list)
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    pending_actions: list[PendingAction] = field(default_factory=list)


class AgentLoop:
    """The minimal bounded single-agent loop.

    The loop is intentionally independent from LangChain/LangGraph. Those
    frameworks can implement the same decisions and state transitions later.
    """

    def __init__(self, llm: LLMAdapter, tools: ToolRegistry, max_steps: int = 6) -> None:
        self._llm = llm
        self._tools = tools
        self._max_steps = max_steps

    def run(
        self,
        messages: Sequence[ModelMessage],
        *,
        auth_header: str | None = None,
    ) -> LoopResult:
        working = list(messages)
        products: list[ProductCard] = []
        tool_calls: list[ToolCallRecord] = []
        pending_actions: list[PendingAction] = []

        for _ in range(self._max_steps):
            decision = self._llm.decide(working, self._tools.definitions())
            if not decision.tool_name:
                return LoopResult(
                    decision=decision,
                    products=products,
                    tool_calls=tool_calls,
                    pending_actions=pending_actions,
                )
            if decision.tool_arguments is None:
                raise ValueError("Tool call is missing arguments")
            args = dict(decision.tool_arguments)
            if decision.tool_name == "get_cart_summary" and auth_header and "auth_header" not in args:
                args["auth_header"] = auth_header
            result = self._tools.invoke(decision.tool_name, args)
            tool_calls.append(ToolCallRecord(name=decision.tool_name, status="completed"))
            if isinstance(result, list):
                products.extend(item for item in result if isinstance(item, ProductCard))
            elif isinstance(result, PendingAction):
                pending_actions.append(result)
            working.append(ModelMessage(role="tool", content=repr(result)))
        raise RuntimeError("Agent exceeded its maximum tool steps")
