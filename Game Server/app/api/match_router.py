from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.schemas.match import MatchCreate, MatchOut
from app.services.match_service import MatchService

router = APIRouter(prefix="/matches", tags=["matches"])

@router.post("/", response_model=MatchOut)
async def create_match(body: MatchCreate, ses: AsyncSession = Depends(get_session)):
    svc = MatchService(ses)
    try:
        m = await svc.create_match(user_id=1, ai_name=body.ai_name, ai_level=body.ai_level,
                                   size=body.size, first=body.first)
        await ses.commit()
    except ValueError as e:
        raise HTTPException(400, str(e))
    return MatchOut(id=m.id, ai_name=body.ai_name, size=m.board_size,
                    first=m.first.value, status=m.status.value)
