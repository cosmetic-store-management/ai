from collections.abc import Sequence

from adapters.llm import ModelDecision, ModelMessage


class LangChainOpenAIAdapter:
    """Optional LangChain adapter for the bounded single-agent loop.

    Imports are lazy so the deterministic test path does not require provider
    packages or credentials.
    """

    def __init__(
        self,
        model: str = "gpt-4o-mini",
        temperature: float = 0.2,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
    ) -> None:
        try:
            from langchain_openai import ChatOpenAI
        except ImportError as error:
            raise RuntimeError(
                "Install the agent extra to use LangChainOpenAIAdapter: "
                "pip install -e .[agent]"
            ) from error

        self._model = ChatOpenAI(
            api_key=api_key,
            base_url=base_url,
            model=model,
            temperature=temperature,
        )

    def decide(self, messages: Sequence[ModelMessage], tools: Sequence[dict]) -> ModelDecision:
        bound_model = self._model.bind_tools(list(tools))
        response = bound_model.invoke(
            [{"role": message.role, "content": message.content} for message in messages]
        )
        tool_calls = getattr(response, "tool_calls", None) or []
        if tool_calls:
            call = tool_calls[0]
            return ModelDecision(
                tool_name=call["name"],
                tool_arguments=call.get("args", {}),
            )
        content = response.content
        if isinstance(content, list):
            content = "".join(
                item.get("text", "") for item in content if isinstance(item, dict)
            )
        return ModelDecision(content=str(content))

