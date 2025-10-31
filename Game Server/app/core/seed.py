# app/core/seed.py
import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.ai import AIProfile, AIDifficulty

async def ensure_seed(session: AsyncSession):
    # Users
    async def upsert_user(username: str, password: str, display: str):
        q = select(User).where(User.username == username)
        if (await session.execute(q)).scalar_one_or_none() is None:
            pwd = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
            session.add(User(username=username, password_hash=pwd, display_name=display))

    await upsert_user("demo", "demo123", "Demo User")
    await upsert_user("alice", "alice123", "Alice")
    await upsert_user("bob", "bob123", "Bob")

    # AI Profiles
    async def upsert_ai(name: str, level: AIDifficulty, desc: str, tag: str | None = None):
        q = select(AIProfile).where(AIProfile.name == name, AIProfile.level == level)
        if (await session.execute(q)).scalar_one_or_none() is None:
            session.add(AIProfile(name=name, level=level, description=desc, model_tag=tag))

    for lv, tag in [(AIDifficulty.easy, "ckpt-easy"),
                    (AIDifficulty.medium, "ckpt-medium"),
                    (AIDifficulty.hard, "ckpt-hard")]:
        await upsert_ai("AlphaCaro", lv, f"AlphaCaro {lv.value}", tag)
