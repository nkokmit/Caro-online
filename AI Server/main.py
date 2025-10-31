# uvicorn main:app --host 0.0.0.0 --port 8001

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import numpy as np
from app.schemas import SuggestRequest, SuggestResponse
from app.models.loader import get_model
from app.deps import settings
from app.inference import (
    board_from_strings, make_channels, # <- XÓA `infer_current_player` Ở ĐÂY
    mask_occupied, pick_move, predict_policy, BOARD_N, BOARD_SIZE
)

app = FastAPI(title="Caro AI Server")

def resolve_model_path(level: str) -> str:
    if level == "easy": return settings.MODEL_PATH_EASY
    if level == "medium": return settings.MODEL_PATH_MEDIUM
    if level == "hard": return settings.MODEL_PATH_HARD
    raise ValueError("Unknown level")

@app.get("/health")
def health():
    return {"ok": True, "board_n": BOARD_N}

@app.post("/suggest", response_model=SuggestResponse)
def suggest(req: SuggestRequest):
    b_int = board_from_strings(req.board)
    
    current = 1 if req.ai_stone == "X" else -1

    ch = make_channels(b_int, current)[None, ...]
    model_path = resolve_model_path(req.ai.level)
    if not os.path.exists(model_path):
        raise HTTPException(status_code=500, detail=f"Model path not found: {model_path}")
    model = get_model(model_path)
    policy = predict_policy(model, ch)
    policy = mask_occupied(policy, b_int)
    argmax_idx = int(np.argmax(policy))
    idx = pick_move(policy, req.ai.level)
    r, c = divmod(idx, BOARD_N)

    return SuggestResponse(
        r=r, c=c,
        policy_argmax=argmax_idx,
        picked_from=[],
        meta={
            "level": req.ai.level,
            "model_path": model_path,
            "ai_name": req.ai.name,
            "model_tag": req.ai.model_tag,
            "current_player": int(current)
        }
    )