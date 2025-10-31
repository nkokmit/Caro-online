# app/ws/ws_router.py
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from app.ws.ws_manager import manager

router = APIRouter(prefix="/ws", tags=["ws"])

@router.websocket("/match")
async def ws_match(websocket: WebSocket, match_id: int = Query(...)):
    await manager.connect(match_id, websocket)
    try:
        while True:
            # đọc text (ping từ client). Nếu 60s không có gì thì lặp tiếp
            try:
                await asyncio.wait_for(websocket.receive_text(), timeout=60)
            except asyncio.TimeoutError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(match_id, websocket)
    except Exception:
        manager.disconnect(match_id, websocket)
