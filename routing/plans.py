from dataclasses import dataclass
from typing import Literal


RequestMode = Literal["direct", "sequence"]


@dataclass(frozen=True)
class RequestPlan:
    intent: str
    mode: RequestMode
    tools: list[str]
    requires_clarification: bool = False
    requires_confirmation: bool = False
