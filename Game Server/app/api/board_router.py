# app/routers/board_router.py
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.repos.board_repo import BoardRepo
from app.services.board_service import BoardService
from app.repos.match_repo import MatchRepo
from app.services.match_service import MatchService
from app.services.ai_service import AIService
from app.ws.ws_manager import manager
from app.utils.deps import match_lock  # khoá tuần tự theo match_id

router = APIRouter(prefix="/board", tags=["board"])

@router.get("/{match_id}")
async def get_board(match_id: int, ses: AsyncSession = Depends(get_session)):
    st = await BoardRepo(ses).get_current(match_id)
    if not st:
        raise HTTPException(404, "Board state not found")
    board = json.loads(st.board_data)
    return {
        "match_id": match_id,
        "size": len(board),
        "board": board,
        "turn": "user",
        "seq": st.id,
    }

@router.post("/{match_id}/move/user")
async def user_move(match_id: int, body: dict, ses: AsyncSession = Depends(get_session)):
    r, c = body.get("r"), body.get("c")
    # optional optimistic concurrency
    client_seq = body.get("seq")  # client có thể gửi seq hiện có

    if r is None or c is None:
        raise HTTPException(400, "Missing r,c")

    async with match_lock(match_id):
        bs = BoardService(BoardRepo(ses))
        mr = MatchRepo(ses)
        m = await mr.get(match_id)
        if not m:
            raise HTTPException(404, "Match not found")

        # (tuỳ chọn) từ chối nếu client_seq cũ hơn DB hiện tại
        if client_seq is not None:
            cur = await BoardRepo(ses).get_current(match_id)
            if cur and cur.id > int(client_seq):
                raise HTTPException(status_code=409, detail="Outdated seq")

        # 1) Người chơi đi (X)
        board, winner, seq = await bs.apply_user_move(match_id, r, c)

        # *** FIX QUAN TRỌNG: Commit TRƯỚC khi broadcast ***
        await ses.commit()

        await manager.broadcast(
            match_id,
            {
                "type": "update",
                "by": "user",
                "move": {"r": r, "c": c},
                "board": board,
                "winner": winner,
                "seq": seq,
            },
        )

        if winner:
            await MatchService(ses).end_match(match_id, winner)
            # end_match chỉ flush, nên commit để chốt
            await ses.commit()
            return {"board": board, "winner": winner, "seq": seq}

        # 2) AI chọn nước (bắt lỗi để không rơi coroutine)
        try:
            from app.models.ai import AIProfile
            ai = await ses.get(AIProfile, m.ai_id)
            # truyền board mới nhất sau nước X
            ar, ac = await AIService().get_move(board=board, turn="ai", ai=ai)
        except Exception as e:
            await manager.broadcast(match_id, {"type": "error", "message": str(e)})
            await ses.commit()
            return {"board": board, "winner": None, "error": "AIService failed"}

        # 3) AI đi (O) — bọc lỗi toạ độ bất hợp lệ
        try:
            board, winner, seq = await bs.apply_ai_move(match_id, ar, ac, current_board=board)
        except Exception as e:
            await manager.broadcast(match_id, {"type": "error", "message": f"AI move invalid: {e}"})
            await ses.commit()
            return {"board": board, "winner": None, "error": "AI move invalid"}

        # *** FIX QUAN TRỌNG: Commit TRƯỚC khi broadcast ***
        await ses.commit()

        await manager.broadcast(
            match_id,
            {
                "type": "update",
                "by": "ai",
                "move": {"r": ar, "c": ac},
                "board": board,
                "winner": winner,
                "seq": seq,
            },
        )

        if winner:
            await MatchService(ses).end_match(match_id, winner)
            await ses.commit()

        return {
            "board": board,
            "winner": winner,
            "ai_move": {"r": ar, "c": ac},
            "seq": seq,
        }
