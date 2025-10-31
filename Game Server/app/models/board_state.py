from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, DateTime, func, ForeignKey, Text
from app.core.db import Base

class BoardState(Base):
    __tablename__ = "board_state"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    match_id: Mapped[int] = mapped_column(ForeignKey("pve_matches.id"), index=True)
    board_data: Mapped[str] = mapped_column(Text)   # JSON (matrix/list moves)
    saved_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
