import json
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List, Dict, Any
from pydantic import BaseModel

from app.core.db import get_session
from app.repos.board_repo import BoardRepo
from app.services.board_service import BoardService
from app.repos.match_repo import MatchRepo
from app.services.match_service import MatchService
from app.services.ai_service import AIService
from app.ws.ws_manager import manager
from app.utils.deps import match_lock
from app.utils.ai_rules import infer_turn_from_board

# --- HÀM TÍNH DIFF (ĐÃ XÓA) ---
# def find_move_diff(...):
#     ...

# --- MODEL BODY MỚI ---
class UserMoveRequest(BaseModel):
    board: List[List[str]]
    seq: Optional[int] = None

router = APIRouter(prefix="/board", tags=["board"])

@router.get("/{match_id}")
async def get_board(match_id: int, ses: AsyncSession = Depends(get_session)):
    st = await BoardRepo(ses).get_current(match_id)
    if not st:
        raise HTTPException(404, "Board state not found")
    board = json.loads(st.board_data)
    turn = infer_turn_from_board(board)
    return {
        "match_id": match_id,
        "size": len(board),
        "board": board,
        "turn": turn,
        "seq": st.id,
    }

@router.post("/{match_id}/move/user")
async def user_move(match_id: int, body: UserMoveRequest, ses: AsyncSession = Depends(get_session)):
    
    client_board = body.board
    client_seq = body.seq

    async with match_lock(match_id):
        bs = BoardService(BoardRepo(ses))
        mr = MatchRepo(ses)
        m = await mr.get(match_id)
        if not m:
            raise HTTPException(404, "Match not found")
        
   
        current_state = await bs.get_current_state_model(match_id)
        if not current_state:
             raise HTTPException(404, "Match has no board state")
        
        if client_seq is not None:
            if current_state.id > int(client_seq):
                raise HTTPException(status_code=409, detail="Outdated seq")

        try:
            board, winner, seq = await bs.save_board_state(match_id, client_board)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

      

        if winner:
            await MatchService(ses).end_match(match_id, winner)
        
        await ses.commit()

        await manager.broadcast(
            match_id,
            {
                "type": "update", "by": "user", 
                "board": board, "winner": winner, "seq": seq,
            },
        )

        if winner:
            return {"board": board, "winner": winner, "seq": seq}

        # 2) AI chọn nước
        try:
            from app.models.ai import AIProfile
            ai = await ses.get(AIProfile, m.ai_id)
            new_board_from_ai = await AIService().get_move(board=board, turn="ai", ai=ai)
        
        except Exception as e:
            await manager.broadcast(match_id, {"type": "error", "message": str(e)})
            return {"board": board, "winner": None, "error": "AIService failed"}

        # 3) Lưu state của AI (O)
        try:
            board_after_ai, final_winner, final_seq = await bs.save_board_state(match_id, new_board_from_ai)
        except Exception as e:
            await manager.broadcast(match_id, {"type": "error", "message": f"AI apply failed: {e}"})
            return {"board": board, "winner": None, "error": "AI apply failed"}

    

        if final_winner:
            await MatchService(ses).end_match(match_id, final_winner)

        await ses.commit()

        await manager.broadcast(
            match_id,
            {
                "type": "update",
                "by": "ai",
               
                "board": board_after_ai,
                "winner": final_winner,
                "seq": final_seq,
            },
        )

        return {
            "board": board_after_ai,
            "winner": final_winner,
           
            "seq": final_seq,
        }

