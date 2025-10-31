from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.repos.ai_repo import AIRepo
from app.schemas.ai import AIOut

router = APIRouter(prefix="/ai", tags=["ai"])

@router.get("/", response_model=list[AIOut])
async def list_ai(ses: AsyncSession = Depends(get_session)):
    repo = AIRepo(ses)
    items = await repo.list_all()
    return [AIOut(id=a.id, name=a.name, level=a.level.value, description=a.description, model_tag=a.model_tag) for a in items]
