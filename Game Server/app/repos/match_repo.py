from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.match import PveMatch, MatchStatus
from datetime import datetime

class MatchRepo:
    def __init__(self, ses: AsyncSession): self.ses = ses

    async def create(self, m: PveMatch) -> PveMatch:
        self.ses.add(m); 
        await self.ses.flush(); 
        return m

    async def get(self, match_id: int) -> PveMatch | None:
        res = await self.ses.execute(select(PveMatch).where(PveMatch.id == match_id))
        return res.scalar_one_or_none()

    async def finish(self, match_id: int, winner: str | None):
        await self.ses.execute(
            update(PveMatch).where(PveMatch.id == match_id)
            .values(status=MatchStatus.finished, winner=winner, ended_at=datetime.now())
        )
