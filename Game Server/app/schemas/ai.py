from pydantic import BaseModel
from typing import Literal

AIDifficulty = Literal["easy","medium","hard"]

class AIOut(BaseModel):
    id: int
    name: str
    level: AIDifficulty
    description: str | None = None
    model_tag: str | None = None
