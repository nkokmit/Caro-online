from typing import Dict, Set
from fastapi import WebSocket
import logging
from starlette.websockets import WebSocketState
log = logging.getLogger("ws")

class WSManager:
    def __init__(self):
        self.rooms: Dict[int, Set[WebSocket]] = {}

    async def connect(self, match_id: int, ws: WebSocket):
        await ws.accept()
        self.rooms.setdefault(match_id, set()).add(ws)
        log.info(f"[WS] join match={match_id}, clients={len(self.rooms[match_id])}")

    def disconnect(self, match_id: int, ws: WebSocket):
        room = self.rooms.get(match_id)
        if room and ws in room:
            room.remove(ws)
            log.info(f"[WS] leave match={match_id}, clients={len(room)}")


    async def broadcast(self, match_id: int, payload: dict):
        room = self.rooms.get(match_id, set())
        if not room:
            log.info(f"[WS] broadcast skipped (no clients) match={match_id}")
            return
        dead = []
        for ws in list(room):
            try:
                if ws.application_state != WebSocketState.CONNECTED:
                    raise RuntimeError(f"state={ws.application_state}")
                await ws.send_json(payload)
            except Exception as e:
                log.warning(f"[WS] send failed -> drop client; match={match_id}; err={e}")
                dead.append(ws)
        for ws in dead:
            self.disconnect(match_id, ws)


manager = WSManager()
