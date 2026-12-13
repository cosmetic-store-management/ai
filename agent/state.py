from dataclasses import dataclass, field

from models.conversation import ProductCard, ToolCallRecord


@dataclass
class AgentState:
    conversation_id: str
    user_id: str | None
    message: str
    page_product_id: str | None = None
    cart_id: str | None = None
    products: list[ProductCard] = field(default_factory=list)
    tool_calls: list[ToolCallRecord] = field(default_factory=list)
    pending_confirmation: str | None = None

