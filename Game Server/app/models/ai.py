from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Enum
import enum
from app.core.db import Base

class AIDifficulty(str, enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class AIProfile(Base):
    __tablename__ = "ai"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)      # ví dụ: "AlphaCaro"
    level: Mapped[AIDifficulty] = mapped_column(Enum(AIDifficulty))    # easy/medium/hard
    description: Mapped[str | None] = mapped_column(String(255))
    # Optionally: model_tag để AIServer phân biệt checkpoint
    model_tag: Mapped[str | None] = mapped_column(String(100), nullable=True)
