from agent.state import AgentState
from adapters.llm import LLMAdapter, ModelMessage
from agent.loop import AgentLoop
from models.conversation import ChatRequest, ChatResponse, ProductCard, ToolCallRecord
from tools.registry import ToolRegistry
from conversation.store import ConversationStore, InMemoryConversationStore


class ShoppingAgent:
    """The single bounded shopping agent.

    The initial implementation is deterministic so the application is runnable
    before an LLM adapter is selected. The agent contract stays stable when the
    LLM-driven loop is introduced.
    """

    def __init__(
        self,
        tools: ToolRegistry,
        llm: LLMAdapter | None = None,
        conversations: ConversationStore | None = None,
    ) -> None:
        self._tools = tools
        self._loop = AgentLoop(llm, tools) if llm is not None else None
        self._conversations = conversations or InMemoryConversationStore()

    def respond(self, request: ChatRequest) -> ChatResponse:
        if self._loop is not None:
            history = list(self._conversations.load(request.conversation_id))
            user_message = ModelMessage(role="user", content=request.message)
            decision = self._loop.run(
                [*history, user_message]
            )
            assistant_message = ModelMessage(
                role="assistant",
                content=decision.content or "Mình chưa thể hoàn tất yêu cầu này.",
            )
            self._conversations.append(
                request.conversation_id,
                [user_message, assistant_message],
            )
            return ChatResponse(
                conversation_id=request.conversation_id,
                message=decision.content or "Mình chưa thể hoàn tất yêu cầu này.",
            )

        state = AgentState(
            conversation_id=request.conversation_id,
            user_id=request.user_id,
            message=request.message,
            page_product_id=request.page_product_id,
            cart_id=request.cart_id,
        )

        result = self._tools.search_products(request.message)
        state.tool_calls.append(
            ToolCallRecord(name="search_products", status="completed")
        )
        state.products.extend(result)

        if not result:
            return ChatResponse(
                conversation_id=state.conversation_id,
                message=(
                    "Mình chưa tìm thấy sản phẩm phù hợp trong catalog hiện tại. "
                    "Bạn có thể thử thêm loại sản phẩm, ngân sách hoặc vấn đề da."
                ),
                products=[],
                tool_calls=state.tool_calls,
            )

        return ChatResponse(
            conversation_id=state.conversation_id,
            message="Mình tìm thấy một số sản phẩm phù hợp để bạn tham khảo.",
            products=state.products,
            tool_calls=state.tool_calls,
        )

