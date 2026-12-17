from typing import Literal

from pydantic import BaseModel, Field


SkinType = Literal["oily", "dry", "combination", "normal", "sensitive", "unknown"]
RoutineLevel = Literal["beginner", "intermediate", "advanced"]


class CustomerContextRequest(BaseModel):
    conversation_id: str = Field(min_length=1)
    user_id: str | None = Field(default=None, max_length=128)
    consent: bool
    skin_type: SkinType = "unknown"
    concerns: list[str] = Field(default_factory=list, max_length=10)
    budget_min_vnd: int | None = Field(default=None, ge=0)
    budget_max_vnd: int | None = Field(default=None, ge=0)
    ingredient_avoidance: list[str] = Field(default_factory=list, max_length=10)
    routine_level: RoutineLevel = "beginner"


class CustomerContextResponse(BaseModel):
    conversation_id: str
    stored: bool
