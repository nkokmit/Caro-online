import bcrypt, jwt, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.repos.user_repo import UserRepo
from app.models.user import User
from app.core.config import settings

class AuthService:
    def __init__(self, ses: AsyncSession):
        self.repo = UserRepo(ses)

    async def login(self, username: str, password: str) -> str:
        u = await self.repo.get_by_username(username)
        if not u or not bcrypt.checkpw(password.encode(), u.password_hash.encode()):
            raise ValueError("Invalid credentials")
        payload = {"sub": u.id, "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=12)}
        return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")

    async def register(self, username: str, password: str, display_name: str | None) -> User:
        if await self.repo.get_by_username(username): raise ValueError("Username taken")
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        u = User(username=username, password_hash=hashed, display_name=display_name)
        return await self.repo.create(u)
