import httpx
from app.core.config import settings
from app.models.ai import AIProfile

class AIService:
    def __init__(self, base: str | None = None):
        self.base = base or settings.AI_SERVER_BASE

    async def get_move(self, *, board: list[list[str]], turn: str,
                       ai: AIProfile) -> list[list[str]]: # Sửa kiểu trả về
        """
        Gọi AIServer.
        AIServer sẽ tự áp dụng nước đi và trả về bàn cờ mới.
        """
        payload = {
            "board": board,
            "turn": turn,
            "ai": {
                "name": ai.name,
                "level": ai.level.value,
                "model_tag": ai.model_tag
            },
            "ai_stone": "O"
        }
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{self.base}/suggest", json=payload)
        
        r.raise_for_status()
        j = r.json()
        
        # Chỉ trả về bàn cờ
        return j["board"]

