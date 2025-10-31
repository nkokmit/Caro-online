# app/schemas.py
from typing import Literal, Optional
from pydantic import BaseModel, Field

AIDifficulty = Literal["easy", "medium", "hard"]

class AIInfo(BaseModel):
    name: str = "AlphaCaro"
    level: AIDifficulty = "medium"
    model_tag: Optional[str] = None

class SuggestRequest(BaseModel):
    board: list[list[str]]                   # 15x15
    turn: Literal["user", "ai", "unknown"] | None = None
    ai: AIInfo = Field(default_factory=AIInfo)
    # BẮT BUỘC:
    ai_stone: Literal["X","O"]

class SuggestResponse(BaseModel):
    r: int
    c: int
    policy_argmax: int
    picked_from: list[int]
    meta: dict
