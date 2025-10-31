import httpx
from app.core.config import settings
from app.models.ai import AIProfile

class AIService:
    def __init__(self, base: str | None = None):
        self.base = base or settings.AI_SERVER_BASE

    async def get_move(self, *, board: list[list[str]], turn: str,
                       ai: AIProfile) -> tuple[int,int]:
        """
        Gọi AIServer với thông tin model đã chọn.
        """
        payload = {
            "board": board,
            "turn": turn,
            "ai": {
                "name": ai.name,
                "level": ai.level.value,
                "model_tag": ai.model_tag
            },
            # --- THÊM DÒNG NÀY ĐỂ TUÂN THỦ "HỢP ĐỒNG" MỚI ---
            # Trong chế độ chơi với máy, AI luôn là quân 'O'
            "ai_stone": "O"
        }
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(f"{self.base}/suggest", json=payload)
        
        # Dòng này sẽ báo lỗi 422 nếu payload sai -> giúp debug dễ hơn
        r.raise_for_status() 
        
        j = r.json()
        return j["r"], j["c"]