from pydantic import BaseModel, Field


class AddToCartAction(BaseModel):
    variant_id: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1, le=99)
    product_name: str = Field(min_length=1)


class PendingAction(BaseModel):
    action_type: str = "add_to_cart"
    action: AddToCartAction
    confirmation_required: bool = True

