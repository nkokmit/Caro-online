import os
import numpy as np
import tensorflow as tf

BOARD_N = int(os.getenv("BOARD_N", "15"))
BOARD_SIZE = BOARD_N * BOARD_N

def make_channels(board: np.ndarray, current_player: int) -> np.ndarray:
    ch0 = (board == current_player).astype(np.float32)
    ch1 = (board == -current_player).astype(np.float32)
    return np.stack([ch0, ch1], axis=-1)

def board_from_strings(bmat: list[list[str]]) -> np.ndarray:
    m = np.zeros((BOARD_N, BOARD_N), dtype=np.int8)
    for r in range(min(BOARD_N, len(bmat))):
        row = bmat[r]
        for c in range(min(BOARD_N, len(row))):
            v = row[c]
            if v == "X": m[r, c] = 1
            elif v == "O": m[r, c] = -1
    return m

def mask_occupied(policy: np.ndarray, board: np.ndarray):
    occ = (board.reshape(-1) != 0)
    policy = policy.copy()
    policy[occ] = 0.0
    return policy

def pick_move(policy: np.ndarray, level: str) -> int:
    flat = policy.reshape(-1)
    legal_idx = np.where(flat > 0)[0]
    if len(legal_idx) == 0:
        legal_idx = np.where(policy.reshape(-1) >= 0)[0]
    if level == "hard":
        return int(np.argmax(flat))
    k = 10 if level == "easy" else 5
    top_idx = legal_idx[np.argsort(flat[legal_idx])[::-1][:min(k, len(legal_idx))]]
    if len(top_idx) == 0:
        return int(np.argmax(flat))
    T = 1.5 if level == "easy" else 1.0
    logits = flat[top_idx] / max(T, 1e-6)
    logits = logits - np.max(logits)
    probs = np.exp(logits)
    s = probs.sum()
    if s <= 0:
        return int(top_idx[0])
    probs /= s
    return int(np.random.choice(top_idx, p=probs))

def predict_policy(model, board_channels: np.ndarray) -> np.ndarray:
    preds = model.predict(board_channels, verbose=0)[0]
    preds = np.maximum(preds, 0.0)
    return preds

# --- CÁC HÀM MỚI ---
def apply_move_int(board_int: np.ndarray, r: int, c: int, stone_int: int) -> np.ndarray:
    """Áp dụng nước đi (dạng số) vào bàn cờ (dạng số)."""
    if not (0 <= r < BOARD_N and 0 <= c < BOARD_N):
        raise ValueError("Move out of board")
    if stone_int not in (1, -1):
        raise ValueError("Invalid stone")
    if board_int[r, c] != 0:
        raise ValueError(f"Cell ({r},{c}) already occupied")
    
    nb = np.copy(board_int)
    nb[r, c] = stone_int
    return nb

def board_to_strings(board_int: np.ndarray) -> list[list[str]]:
    """Chuyển bàn cờ int8 {0,+1,-1} -> list[list[str]] ["","X","O"]"""
    n = board_int.shape[0]
    b_str = [["" for _ in range(n)] for _ in range(n)]
    for r in range(n):
        for c in range(n):
            if board_int[r, c] == 1:
                b_str[r][c] = "X"
            elif board_int[r, c] == -1:
                b_str[r][c] = "O"
    return b_str

