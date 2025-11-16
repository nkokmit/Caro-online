from typing import Literal, Optional
from pydantic import BaseModel, Field

AIDifficulty = Literal["easy", "medium", "hard"]

class AIInfo(BaseModel):
    name: str = "AlphaCaro"
    level: AIDifficulty = "medium"
    model_tag: Optional[str] = None

class SuggestRequest(BaseModel):
    board: list[list[str]]
    turn: Literal["user", "ai", "unknown"] | None = None
    ai: AIInfo = Field(default_factory=AIInfo)
    ai_stone: Literal["X", "O"]

class SuggestResponse(BaseModel):
    # --- SỬA ---
    # Chỉ trả về bàn cờ mới
    board: list[list[str]]
    # --- (Xóa r, c, policy_argmax, picked_from, meta) ---

