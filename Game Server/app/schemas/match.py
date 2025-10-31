from pydantic import BaseModel
from typing import Literal

class MatchCreate(BaseModel):
    ai_name: str
    ai_level: Literal["easy","medium","hard"]     # <- thêm level
    size: int = 15
    first: Literal["user","ai"] = "user"


class MatchOut(BaseModel):
    id: int
    ai_name: str
    size: int
    first: str
    status: str
    winner: str | None = None
