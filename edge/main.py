import time
from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException

from edge import config
from edge.cheat_detection import CheatDetector
from edge.reporter import send_report, start_heartbeat
from shared.models import PlayerEvent


@asynccontextmanager
async def lifespan(app):
    start_heartbeat()
    yield


app = FastAPI(title=f"DLAN Edge {config.NODE_ID}", lifespan=lifespan)
detector = CheatDetector()
alerts = []


def check_key(key: str):
    if key != config.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
def health():
    return {"node": config.NODE_ID, "status": "ok"}


@app.post("/event")
def event(e: PlayerEvent, background: BackgroundTasks,
          x_api_key: str = Header(default="")):
    check_key(x_api_key)
    found = detector.check(e)
    if found:
        alert = {
            "node": config.NODE_ID,
            "player": e.player_id,
            "rules": found,
            "time": time.time(),
        }
        alerts.append(alert)
        background.add_task(send_report, alert)
    return {"node": config.NODE_ID, "player": e.player_id, "flags": found}


@app.get("/alerts")
def get_alerts(x_api_key: str = Header(default="")):
    check_key(x_api_key)
    return alerts