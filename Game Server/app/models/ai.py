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
    name: Mapped[str] = mapped_column(String(50), nullable=False)      
    level: Mapped[AIDifficulty] =mapped_column(Enum(AIDifficulty))   
    description: Mapped[str | None] = mapped_column(String(255))
    model_tag: Mapped[str | None] = mapped_column(String(100), nullable=True)
