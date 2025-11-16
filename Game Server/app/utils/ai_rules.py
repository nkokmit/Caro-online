# thuần luật chơi, không dính AI

from typing import Literal

Stone = Literal["", "X", "O"]

def empty_board(n: int) -> list[list[Stone]]:
    return [["" for _ in range(n)] for _ in range(n)]

def apply_move(board: list[list[Stone]], r: int, c: int, stone: Stone) -> list[list[Stone]]:
    n = len(board)
    if not (0 <= r < n and 0 <= c < n):
        raise ValueError("Move out of board")
    if stone not in ("X", "O"):
        raise ValueError("Invalid stone")
    if board[r][c] != "":
        raise ValueError("Cell already occupied")
    nb = [row[:] for row in board]
    nb[r][c] = stone
    return nb

def check_winner(board: list[list[Stone]], need: int = 5) -> str | None:
    """Trả về 'user' nếu X thắng, 'ai' nếu O thắng, 'draw' nếu full board, None nếu chưa kết thúc."""
    n = len(board)
    dirs = [(1,0),(0,1),(1,1),(1,-1)]
    for r in range(n):
        for c in range(n):
            s = board[r][c]
            if s == "": 
                continue
            for dr, dc in dirs:
                cnt = 0
                rr, cc = r, c
                while 0 <= rr < n and 0 <= cc < n and board[rr][cc] == s:
                    cnt += 1
                    if cnt == need:
                        return "user" if s == "X" else "ai"
                    rr += dr; cc += dc
    if all(cell != "" for row in board for cell in row):
        return "draw"
    return None

# --- HÀM MỚI BỊ THIẾU ---
def infer_turn_from_board(board: list[list[Stone]]) -> Literal["user", "ai"]:
    """
    Suy luận lượt đi kế: nếu số X == số O -> X (user) đi,
    ngược lại (số X > số O) -> O (ai) đi.
    """
    cnt_x = 0
    cnt_o = 0
    for row in board:
        for cell in row:
            if cell == "X":
                cnt_x += 1
            elif cell == "O":
                cnt_o += 1
    
    # X luôn đi trước
    if cnt_x == cnt_o:
        return "user"  # Lượt của X
    else:
        return "ai"    # Lượt của O
