from pydantic import BaseModel, Field

from models.actions import PendingAction


class ChatRequest(BaseModel):
    conversation_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=4000)
    user_id: str | None = None
    page_product_id: str | None = None
    cart_id: str | None = None
    auth_header: str | None = Field(default=None, exclude=True)


class ProductCard(BaseModel):
    product_id: str
    name: str
    price: float
    available: bool = True


class ToolCallRecord(BaseModel):
    name: str
    status: str


class ChatResponse(BaseModel):
    conversation_id: str
    message: str
    products: list[ProductCard] = []
    tool_calls: list[ToolCallRecord] = []
    pending_actions: list[PendingAction] = []
    intent: str = "general"
    mode: str = "direct"
    requires_confirmation: bool = False
    requires_clarification: bool = False

