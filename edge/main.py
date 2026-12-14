from fastapi import FastAPI, Header, HTTPException
from edge import config
from shared.models import PlayerEvent

app = FastAPI(title=f"DLAN Edge {config.NODE_ID}")


def check_key(key: str):
    if key != config.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
def health():
    return {"node": config.NODE_ID, "status": "ok"}


@app.post("/event")
def event(e: PlayerEvent, x_api_key: str = Header(default="")):
    check_key(x_api_key)
    return {"node": config.NODE_ID, "player": e.player_id, "seq": e.seq}