from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "GameServer"
    # dùng file game.db ở thư mục gốc project Game Server
    DATABASE_URL: str = "sqlite+aiosqlite:///./game.db"
    SECRET_KEY: str = "change-me"
    AI_SERVER_BASE: str = "http://localhost:8001"
    BOARD_SIZE: int = 15

    class Config:
        env_file = ".env"   # có thể override bằng file .env

settings = Settings()
