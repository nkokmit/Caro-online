# app/services/board_service.py
import json
from app.utils.ai_rules import empty_board, apply_move, check_winner
from app.core.config import settings
from app.repos.board_repo import BoardRepo

class BoardService:
    def __init__(self, board_repo: BoardRepo):
        self.board_repo = board_repo

    async def create_empty(self, match_id: int, size: int | None = None):
        # Ưu tiên size truyền vào; rồi tới settings.BOARD_N; fallback sqrt(BOARD_SIZE) hoặc 15
        try:
            n = size or getattr(settings, "BOARD_N", None)
            if n is None:
                bs = int(getattr(settings, "BOARD_SIZE", 225))
                n = int(bs ** 0.5) if bs > 0 else 15
        except Exception:
            n = size or 15

        board = empty_board(n)
        await self.board_repo.save(match_id, json.dumps(board))
        return board

    async def get_current(self, match_id: int):
        cur = await self.board_repo.get_current(match_id)
        return json.loads(cur.board_data) if cur else None

    async def apply_user_move(self, match_id: int, r: int, c: int):
        board = await self.get_current(match_id)
        nb = apply_move(board, r, c, "X")
        saved_state = await self.board_repo.save(match_id, json.dumps(nb))
        winner = check_winner(nb)
        return nb, winner, saved_state.id

    # Sử dụng trực tiếp current_board để tránh đọc lại DB (chặn race condition)
    async def apply_ai_move(self, match_id: int, r: int, c: int, current_board: list[list[str]]):
        nb = apply_move(current_board, r, c, "O")
        saved_state = await self.board_repo.save(match_id, json.dumps(nb))
        winner = check_winner(nb)
        return nb, winner, saved_state.id
