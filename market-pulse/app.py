import json
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, conint
from joblib import load
import numpy as np

app = FastAPI(title="Market Pulse API", version="0.1")

cfg = json.loads(Path("markets.json").read_text())
MARKETS = {m["id"]: m for m in cfg["markets"]}
SEASON = {int(k): float(v) for k,v in cfg["seasonality"].items()}

MODEL = load("model.joblib") if Path("model.joblib").exists() else None

class PredictIn(BaseModel):
    market_id: Literal[tuple(MARKETS.keys())]
    sqft: conint(ge=10, le=5000) = Field(..., description="Stall area in square feet")
    floor: conint(ge=0, le=5) = 0
    corner: conint(ge=0, le=1) = 0
    month: conint(ge=1, le=12)

class PredictOut(BaseModel):
    predicted_rent: int
    currency: str = "INR"
    method: Literal["model","heuristic"]

def heuristic(p: PredictIn) -> float:
    base = float(MARKETS[p.market_id]["base_rate_sqft"])
    floor_mult = {0:1.00, 1:0.92, 2:0.85}.get(p.floor, 0.85)
    corner_mult = 1.08 if p.corner==1 else 1.00
    season_mult = SEASON.get(p.month, 1.0)
    return p.sqft * base * floor_mult * corner_mult * season_mult

@app.get("/health")
def health():
    return {"ok": True, "model_loaded": MODEL is not None}

@app.post("/predict", response_model=PredictOut)
def predict(p: PredictIn):
    try:
        if MODEL:
            X = [[p.market_id, p.sqft, p.floor, p.corner, p.month]]
            y = MODEL.predict(X)[0]
            return {"predicted_rent": int(np.round(y)), "method": "model"}
        else:
            y = heuristic(p)
            return {"predicted_rent": int(np.round(y)), "method": "heuristic"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
