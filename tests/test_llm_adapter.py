import pytest

from adapters.llm import UnconfiguredLLM


def test_unconfigured_llm_fails_explicitly() -> None:
    with pytest.raises(RuntimeError, match="No LLM adapter configured"):
        UnconfiguredLLM().decide([], [])

