from pydantic import BaseModel

class UserCreate(BaseModel):
    username: str
    password: str
    display_name: str | None = None

class UserOut(BaseModel):
    id: int
    username: str
    display_name: str | None
