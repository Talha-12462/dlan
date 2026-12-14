import os
import time
from collections import Counter
from typing import List

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

API_KEY = os.getenv("API_KEY", "dev-key")
HEARTBEAT_TIMEOUT = 10  # seconds before a node counts as down

app = FastAPI(title="DLAN Coordinator")
reports = []
heartbeats = {}
leaderboard = Counter()


class CheatReport(BaseModel):
    node: str
    player: str
    rules: List[str]
    time: float


class Heartbeat(BaseModel):
    node: str


def check_key(key: str):
    if key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
def health():
    return {"service": "coordinator", "status": "ok"}


@app.post("/report")
def report(r: CheatReport, x_api_key: str = Header(default="")):
    check_key(x_api_key)
    reports.append(r.model_dump())
    leaderboard[r.player] += 1
    return {"status": "logged"}


@app.post("/heartbeat")
def heartbeat(h: Heartbeat, x_api_key: str = Header(default="")):
    check_key(x_api_key)
    heartbeats[h.node] = time.time()
    return {"status": "ok"}


@app.get("/nodes")
def nodes():
    now = time.time()
    return [
        {
            "node": n,
            "alive": now - t < HEARTBEAT_TIMEOUT,
            "seconds_since_heartbeat": round(now - t, 1),
        }
        for n, t in heartbeats.items()
    ]


@app.get("/leaderboard")
def get_leaderboard():
    return [{"player": p, "cheats": c} for p, c in leaderboard.most_common(10)]


@app.get("/reports")
def get_reports():
    return reports