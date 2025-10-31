from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ai import AIProfile, AIDifficulty

class AIRepo:
    def __init__(self, ses: AsyncSession): self.ses = ses

    async def get_by_name_level(self, name: str, level: AIDifficulty) -> AIProfile | None:
        q = select(AIProfile).where(AIProfile.name == name, AIProfile.level == level)
        res = await self.ses.execute(q)
        return res.scalar_one_or_none()

    async def list_all(self) -> list[AIProfile]:
        res = await self.ses.execute(select(AIProfile))
        return list(res.scalars())
