
import asyncio
from contextlib import asynccontextmanager
from typing import Dict
_MATCH_LOCKS: Dict[int, asyncio.Lock] = {}

def _get_lock(match_id: int) -> asyncio.Lock:
    lock = _MATCH_LOCKS.get(match_id)
    if lock is None:
        lock = asyncio.Lock()
        _MATCH_LOCKS[match_id] = lock
    return lock

@asynccontextmanager
async def match_lock(match_id: int):
    lock = _get_lock(match_id)
    async with lock:
        yield