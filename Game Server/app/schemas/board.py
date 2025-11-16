# app/schemas/board.py
from pydantic import BaseModel, Field, model_validator
from typing import List, Literal

Cell = Literal["", "X", "O"]

class BoardSubmitIn(BaseModel):
    board: List[List[Cell]]  # nguyên board sau khi user đã đặt X

    @model_validator(mode="after")
    def square_and_size(self):
        n = len(self.board)
        if n == 0 or any(len(r) != n for r in self.board):
            raise ValueError("board must be square NxN")
        return self
