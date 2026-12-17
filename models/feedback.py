from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    conversation_id: str = Field(min_length=1)
    rating: int = Field(description="1 = hữu ích, -1 = không hữu ích")
    comment: str | None = Field(default=None, max_length=1000)
