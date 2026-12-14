import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import BackgroundTasks, FastAPI, Header, HTTPException

from edge import config
from edge.cheat_detection import CheatDetector, verify_event
from edge.consensus import ask_peers
from edge.reporter import send_report, start_heartbeat
from shared.models import PlayerEvent, VerifyRequest


@asynccontextmanager
async def lifespan(app):
    start_heartbeat()
    yield


app = FastAPI(title=f"DLAN Edge {config.NODE_ID}", lifespan=lifespan)
detector = CheatDetector()
alerts = []
history = defaultdict(lambda: deque(maxlen=30))


def check_key(key: str):
    if key != config.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


def confirm_and_report(alert, past, event):
    votes, total, ok = ask_peers(past, event, alert["rules"])
    alert["votes"] = f"{votes}/{total}"
    alert["status"] = "confirmed" if ok else "rejected"
    if ok:
        send_report({k: alert[k] for k in ("node", "player", "rules", "time")})


@app.get("/health")
def health():
    return {"node": config.NODE_ID, "status": "ok"}


@app.post("/event")
def event(e: PlayerEvent, background: BackgroundTasks,
          x_api_key: str = Header(default="")):
    check_key(x_api_key)
    past = list(history[e.player_id])
    found = detector.check(e)
    if "packet_replay" not in found:
        history[e.player_id].append(e.model_dump())
    if found:
        alert = {
            "node": config.NODE_ID,
            "player": e.player_id,
            "rules": found,
            "time": time.time(),
            "status": "pending",
            "votes": None,
        }
        alerts.append(alert)
        background.add_task(confirm_and_report, alert, past, e.model_dump())
    return {"node": config.NODE_ID, "player": e.player_id, "flags": found}


@app.post("/verify")
def verify(req: VerifyRequest, x_api_key: str = Header(default="")):
    check_key(x_api_key)
    return {"node": config.NODE_ID,
            "rules": verify_event(req.history, req.event)}


@app.get("/alerts")
def get_alerts(x_api_key: str = Header(default="")):
    check_key(x_api_key)
    return alerts