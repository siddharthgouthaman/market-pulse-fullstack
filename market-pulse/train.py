import json, random
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from joblib import dump

# seeds for reproducibility
random.seed(42); np.random.seed(42)

cfg = json.loads(Path("markets.json").read_text())
markets = cfg["markets"]
seasonality = {int(k): float(v) for k, v in cfg["seasonality"].items()}
market_ids = [m["id"] for m in markets]
base_rate = {m["id"]: m["base_rate_sqft"] for m in markets}

def synth_row():
    market = random.choice(market_ids)
    sqft   = random.randint(30, 350)        # slightly wider range
    floor  = random.choice([0, 1, 2])       # 0=ground, 1=first, 2=second+
    corner = random.choice([0, 1])          # 1=corner premium
    month  = random.randint(1, 12)

    floor_mult  = {0: 1.00, 1: 0.92, 2: 0.85}[floor]
    corner_mult = 1.08 if corner else 1.00
    season_mult = seasonality[month]
    noise = np.random.normal(0, 0.07)

    rent = sqft * base_rate[market] * floor_mult * corner_mult * season_mult * (1 + noise)
    rent = max(500.0, rent)
    return dict(market_id=market, sqft=sqft, floor=floor, corner=corner, month=month, rent=round(rent,2))

# Generate synthetic dataset (adjust N as you like)
N = 4000
rows = [synth_row() for _ in range(N)]
df = pd.DataFrame(rows)
df.to_csv("synthetic_rents.csv", index=False)

X = df[["market_id","sqft","floor","corner","month"]]
y = df["rent"]

pre = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore"), ["market_id"]),
    ("num", "passthrough", ["sqft","floor","corner","month"])
])

model = Pipeline([("pre", pre), ("lr", LinearRegression())])
model.fit(X, y)
dump(model, "model.joblib")
print("OK: model.joblib saved; R2 on train =", round(model.score(X,y), 4), "on N=", N)
