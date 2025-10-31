from pydantic import BaseModel, Field
from typing import Literal

class Move(BaseModel):
    r: int = Field(ge=0)
    c: int = Field(ge=0)
    stone: Literal["X", "O"]  # X: user, O: ai

class BoardStateOut(BaseModel):
    match_id: int
    size: int
    board: list[list[str]]  # "", "X", "O"
    turn: Literal["user","ai"]
