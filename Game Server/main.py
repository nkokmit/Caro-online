# uvicorn main:app --host 0.0.0.0 --port 8000

import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from app.core.db import Base, engine, AsyncSessionLocal
from app.api import auth_router, ai_router, match_router, board_router
from app.ws import ws_router
from app.core.seed import ensure_seed

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with AsyncSessionLocal() as session:
        async with session.begin():
            await ensure_seed(session)
    yield
    await engine.dispose()

app = FastAPI(title="GameServer", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],               # hoặc ["*"] khi dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router.router)
app.include_router(ai_router.router)
app.include_router(match_router.router)
app.include_router(board_router.router)
app.include_router(ws_router.router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
