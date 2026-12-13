from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ModelMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ModelDecision:
    content: str | None = None
    tool_name: str | None = None
    tool_arguments: dict | None = None


class LLMAdapter(Protocol):
    def decide(self, messages: Sequence[ModelMessage], tools: Sequence[dict]) -> ModelDecision:
        """Return either a final response or one typed tool call."""


class UnconfiguredLLM:
    """Explicit default used until a provider is configured."""

    def decide(self, messages: Sequence[ModelMessage], tools: Sequence[dict]) -> ModelDecision:
        raise RuntimeError(
            "No LLM adapter configured. Install the 'agent' extra and configure a provider."
        )

