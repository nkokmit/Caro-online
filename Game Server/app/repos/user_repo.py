from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User

class UserRepo:
    def __init__(self, ses: AsyncSession): self.ses = ses

    async def get_by_username(self, username: str) -> User | None:
        q = await self.ses.execute(select(User).where(User.username == username))
    
        return q.scalar_one_or_none()

    async def create(self, u: User) -> User:
        self.ses.add(u)
        await self.ses.flush()
        return u
