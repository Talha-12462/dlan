from typing import Optional
from pydantic import BaseModel


class PlayerEvent(BaseModel):
    player_id: str
    seq: int
    timestamp: float
    x: float
    y: float
    action: str = "move"
    hit: Optional[bool] = None
    reaction_ms: Optional[float] = None
    health: Optional[float] = None
from typing import List


class VerifyRequest(BaseModel):
    history: List[PlayerEvent]
    event: PlayerEvent