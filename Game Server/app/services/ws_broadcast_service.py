from app.ws.ws_manager import WSManager

class WSBroadcastService:
    def __init__(self, manager: WSManager): self.manager = manager
    async def publish_match_update(self, match_id: int, payload: dict):
        await self.manager.broadcast(match_id, payload)
