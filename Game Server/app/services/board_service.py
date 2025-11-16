import json
from app.utils.ai_rules import empty_board, apply_move, check_winner
from app.core.config import settings
from app.repos.board_repo import BoardRepo

class BoardService:
    def __init__(self, board_repo: BoardRepo):
        self.board_repo = board_repo

    async def create_empty(self, match_id: int, size: int | None = None):
        board = empty_board(size or settings.BOARD_SIZE)
        await self.board_repo.save(match_id, json.dumps(board))
        return board

    async def get_current(self, match_id: int):
        cur = await self.board_repo.get_current(match_id)
        return json.loads(cur.board_data) if cur else None
    
    async def get_current_state_model(self, match_id: int):
        # Hàm này lấy cả model BoardState để check seq
        return await self.board_repo.get_current(match_id)

    # --- HÀM MỚI (Thay thế apply_user_move và apply_ai_move) ---
    async def save_board_state(self, match_id: int, new_board: list[list[str]]):
        """
        Chỉ lưu lại bàn cờ đã được tính toán (bởi client hoặc AI) và kiểm tra winner.
        """
        nb = new_board
        winner = check_winner(nb)
        saved_state = await self.board_repo.save(match_id, json.dumps(nb))
        return nb, winner, saved_state.id

