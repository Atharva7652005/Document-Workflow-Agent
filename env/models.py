from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Observation(BaseModel):
    document_id: int
    type: str
    amount: float
    vendor: str
    po_number: Optional[str] = None
    signature: bool
    tax_valid: bool
    status: str
    history: list[str] = Field(default_factory=list)


class Action(BaseModel):
    action_type: Literal["request_info", "validate", "approve", "reject"]
    field: Optional[str] = None
    message: str


class Reward(BaseModel):
    score: float
