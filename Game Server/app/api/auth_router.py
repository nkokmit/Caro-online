from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.db import get_session
from app.schemas.user import UserCreate
from app.schemas.auth import TokenPair
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=dict)
async def register(body: UserCreate, ses: AsyncSession = Depends(get_session)):
    svc = AuthService(ses)
    try:
        u = await svc.register(body.username, body.password, body.display_name)
        await ses.commit()
        return {"id": u.id, "username": u.username}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login", response_model=TokenPair)
async def login(body: UserCreate, ses: AsyncSession = Depends(get_session)):
    token = await AuthService(ses).login(body.username, body.password)
    return TokenPair(access_token=token)
