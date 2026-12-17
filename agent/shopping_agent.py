from agent.loop import AgentLoop
from agent.state import AgentState
from adapters.llm import LLMAdapter, ModelMessage
from conversation.store import ConversationStore, InMemoryConversationStore
from guardrails.policy import GuardrailPolicy
from models.conversation import ChatRequest, ChatResponse, ToolCallRecord
from rag.platform import is_platform_query
from tools.registry import ToolRegistry
from routing.classifier import RequestClassifier

DEFAULT_SYSTEM_PROMPT = (
    "Bạn là Beauty Assistant tư vấn mỹ phẩm cho GlowUp Cosmetics. "
    "Hãy trả lời ngắn gọn, tự nhiên bằng tiếng Việt, chỉ dựa trên dữ liệu từ tool của cửa hàng, "
    "và không bao giờ khẳng định đã thêm sản phẩm vào giỏ hàng trước khi khách hàng xác nhận. "
    "Khi khách hỏi về nền tảng hoặc chính sách (đặt hàng, thanh toán, vận chuyển, đổi trả, liên hệ), "
    "luôn gọi search_knowledge(query, scope='platform') và trả lời đúng sự thật từ tài liệu, không bịa thêm."
    " Phân biệt direct và sequence theo request plan; direct ưu tiên một tool, sequence phải đi từng bước."
    " Với cart mutation, chỉ tạo pending action và luôn chờ xác nhận rõ ràng."
)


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
        guardrails: GuardrailPolicy | None = None,
        system_prompt: str | None = None,
        max_history_messages: int = 10,
    ) -> None:
        self._tools = tools
        self._loop = AgentLoop(llm, tools) if llm is not None else None
        self._conversations = conversations or InMemoryConversationStore()
        self._guardrails = guardrails or GuardrailPolicy()
        self._system_prompt = system_prompt
        self._max_history_messages = max(0, max_history_messages)
        self._classifier = RequestClassifier()

    def respond(self, request: ChatRequest) -> ChatResponse:
        check = self._guardrails.validate_input(request.message)
        if not check.allowed:
            return ChatResponse(
                conversation_id=request.conversation_id,
                message=check.safe_message or "Yêu cầu không hợp lệ.",
            )

        plan = self._classifier.classify(request.message)
        # The deterministic fallback owns simple conversational responses.
        # When an LLM adapter is injected, keep the conversation path intact so
        # history and the model's response contract remain observable.
        if plan.intent == "greeting" and self._loop is None:
            return ChatResponse(
                conversation_id=request.conversation_id,
                message="Xin chào! Mình có thể giúp bạn tìm và chọn mỹ phẩm phù hợp.",
                intent=plan.intent,
                mode=plan.mode,
            )
        if plan.requires_clarification and self._loop is None:
            return ChatResponse(
                conversation_id=request.conversation_id,
                message="Bạn cho mình biết loại da, nhu cầu hoặc ngân sách để mình tư vấn chính xác hơn nhé.",
                intent=plan.intent,
                mode=plan.mode,
                requires_clarification=True,
            )

        # Fresh-context path for platform/policy queries: zero conversation history
        # contamination and grounded strictly in curated platform documents.
        if is_platform_query(request.message):
            hits = self._tools.search_knowledge(request.message, scope="platform")
            if hits:
                return ChatResponse(
                    conversation_id=request.conversation_id,
                    message=self._guardrails.validate_output(str(hits[0]["text"])),
                    products=[],
                    tool_calls=[ToolCallRecord(name="search_knowledge", status="completed")],
                    intent=plan.intent,
                    mode=plan.mode,
                )

        user_message = ModelMessage(role="user", content=request.message)

        if self._loop is not None:
            history = list(self._conversations.load(request.conversation_id))
            if self._max_history_messages == 0:
                history = []
            elif len(history) > self._max_history_messages:
                history = history[-self._max_history_messages:]
            system_message = self._build_system_message(request, plan)
            prompt_messages = (
                [system_message, *history, user_message]
                if system_message is not None
                else [*history, user_message]
            )
            trace = self._loop.run(prompt_messages, auth_header=request.auth_header)
            final_text = self._guardrails.validate_output(trace.decision.content)
            assistant_message = ModelMessage(role="assistant", content=final_text)
            self._conversations.append(
                request.conversation_id,
                [user_message, assistant_message],
            )
            return ChatResponse(
                conversation_id=request.conversation_id,
                message=final_text,
                products=trace.products,
                tool_calls=trace.tool_calls,
                pending_actions=trace.pending_actions,
                intent=plan.intent,
                mode=plan.mode,
                requires_confirmation=plan.requires_confirmation,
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

        if result and plan.mode == "sequence":
            raw_reply = (
                "Mình đã tìm thấy sản phẩm phù hợp. Bạn chọn sản phẩm/variant cụ thể, "
                "sau đó xác nhận nếu muốn mình chuẩn bị thêm vào giỏ nhé."
            )
        else:
            raw_reply = (
                "Mình tìm thấy một số sản phẩm phù hợp để bạn tham khảo."
                if result
                else (
                    "Mình chưa tìm thấy sản phẩm phù hợp trong catalog hiện tại. "
                    "Bạn có thể thử thêm loại sản phẩm, ngân sách hoặc vấn đề da."
                )
            )
        final_reply = self._guardrails.validate_output(raw_reply)
        self._conversations.append(
            request.conversation_id,
            [user_message, ModelMessage(role="assistant", content=final_reply)],
        )
        return ChatResponse(
            conversation_id=state.conversation_id,
            message=final_reply,
            products=state.products,
            tool_calls=state.tool_calls,
            intent=plan.intent,
            mode=plan.mode,
            requires_confirmation=plan.requires_confirmation,
        )

    def _build_system_message(self, request: ChatRequest, plan=None) -> ModelMessage | None:
        context_parts: list[str] = []
        if request.page_product_id:
            context_parts.append(f"page_product_id={request.page_product_id}")
        if request.cart_id:
            context_parts.append(f"cart_id={request.cart_id}")
        if request.user_id:
            context_parts.append(f"user_id={request.user_id}")
        if request.auth_header:
            context_parts.append("authenticated=true")
        if plan is not None and self._system_prompt is not None:
            context_parts.append(
                "request_intent="
                f"{plan.intent}; mode={plan.mode}; planned_tools={','.join(plan.tools) or 'none'}; "
                f"confirmation_required={str(plan.requires_confirmation).lower()}"
            )
        if not self._system_prompt and not context_parts:
            return None
        base = self._system_prompt or DEFAULT_SYSTEM_PROMPT
        if not context_parts:
            return ModelMessage(role="system", content=base)
        return ModelMessage(
            role="system",
            content=f"{base}\nNgữ cảnh hiện tại: {', '.join(context_parts)}.",
        )
