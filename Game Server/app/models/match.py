from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, ForeignKey, Enum, String
import enum
from app.core.db import Base

class FirstTurn(str, enum.Enum):
    user = "user"
    ai = "ai"

class MatchStatus(str, enum.Enum):
    playing = "playing"
    finished = "finished"

class PveMatch(Base):
    __tablename__ = "pve_matches"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    ai_id: Mapped[int] = mapped_column(ForeignKey("ai.id"))  # tham chiếu AIProfile (name+level)
    board_size: Mapped[int] = mapped_column(default=15)
    first: Mapped[FirstTurn] = mapped_column(Enum(FirstTurn), default=FirstTurn.user)
    status: Mapped[MatchStatus] = mapped_column(Enum(MatchStatus), default=MatchStatus.playing)
    winner: Mapped[str | None] = mapped_column(String(10))
