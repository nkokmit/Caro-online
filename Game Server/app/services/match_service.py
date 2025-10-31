# app/services/match_service.py
from app.models.match import PveMatch, FirstTurn
from app.models.ai import AIDifficulty
from app.repos.ai_repo import AIRepo
from app.repos.match_repo import MatchRepo
from app.repos.board_repo import BoardRepo
from app.services.board_service import BoardService
from sqlalchemy.ext.asyncio import AsyncSession

class MatchService:
    def __init__(self, ses: AsyncSession):
        self.ses = ses
        self.mr = MatchRepo(ses)
        self.br = BoardRepo(ses)
        self.board_service = BoardService(self.br)
        self.air = AIRepo(ses)

    async def create_match(self, user_id: int, ai_name: str, ai_level: str, size: int, first: str) -> PveMatch:
        ai = await self.air.get_by_name_level(ai_name, AIDifficulty(ai_level))
        if not ai:
            raise ValueError("AI (name, level) not found")
        m = PveMatch(user_id=user_id, ai_id=ai.id, board_size=size, first=FirstTurn(first))
        await self.mr.create(m)
        await self.board_service.create_empty(m.id, size)
        return m

    # BỔ SUNG: kết thúc trận đấu
    async def end_match(self, match_id: int, winner: str):
        m = await self.mr.get(match_id)
        if not m:
            return
        # Tùy schema thực tế; ví dụ:
        # m.status: 'playing' | 'finished'
        # m.winner: 'user' | 'ai' | 'draw'
        m.status = "finished"
        m.winner = winner
        await self.ses.flush()
