# app/repos/board_repo.py
from sqlalchemy import select, desc
from app.models.board_state import BoardState

class BoardRepo:
    def __init__(self, ses): self.ses = ses

    async def get_current(self, match_id: int) -> BoardState | None:
        q = (
            select(BoardState)
            .where(BoardState.match_id == match_id)
            # --- SỬA LỖI Ở ĐÂY ---
            # Sắp xếp theo `id` là cách duy nhất đảm bảo chính xác,
            # vì `saved_at` có thể giống nhau khi commit 2 bản ghi cùng lúc.
            .order_by(desc(BoardState.id)) 
            .limit(1)
        )
        res = await self.ses.execute(q)
        return res.scalar_one_or_none()

    async def save(self, match_id: int, board_data: str) -> BoardState:
        st = BoardState(match_id=match_id, board_data=board_data)
        self.ses.add(st)
        await self.ses.flush()
        return st
