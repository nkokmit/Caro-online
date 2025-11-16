
def diff_user_move(prev: list[list[str]], new: list[list[str]]) -> tuple[int,int]:
    """Tìm đúng 1 ô từ "" -> "X"; các ô còn lại giữ nguyên."""
    if len(prev) != len(new) or any(len(a)!=len(b) for a,b in zip(prev,new)):
        raise ValueError("board size mismatch")
    add = []
    for r in range(len(prev)):
      for c in range(len(prev)):
        if prev[r][c] == new[r][c]:
            continue
        if prev[r][c] == "" and new[r][c] == "X":
            add.append((r,c))
        else:
            raise ValueError("invalid change (only one empty->X allowed)")
    if len(add) != 1:
        raise ValueError("must apply exactly one new X")
    return add[0]
