import math
import statistics
from collections import deque
from edge import config


class PlayerState:
    def __init__(self):
        self.last_seq = -1
        self.x = self.y = self.ts = None
        self.health = None
        self.shots = deque(maxlen=config.AIM_WINDOW)
        self.clicks = deque(maxlen=config.MACRO_WINDOW)


class CheatDetector:
    def __init__(self):
        self.players = {}

    def check(self, e):
        s = self.players.setdefault(e.player_id, PlayerState())
        found = []

        # Packet replay: old or repeated sequence number
        if e.seq <= s.last_seq:
            return ["packet_replay"]

        # Teleport and speed hack
        if s.x is not None:
            dist = math.hypot(e.x - s.x, e.y - s.y)
            dt = e.timestamp - s.ts
            if dist > config.TELEPORT_DISTANCE:
                found.append("teleport")
            elif dt > 0 and dist / dt > config.MAX_SPEED:
                found.append("speed_hack")

        # Aimbot: inhuman reaction time or hit rate
        if e.action == "shoot":
            if e.reaction_ms is not None and e.reaction_ms < config.MIN_REACTION_MS:
                found.append("aimbot")
            elif e.hit is not None:
                s.shots.append(1 if e.hit else 0)
                if (len(s.shots) == s.shots.maxlen
                        and sum(s.shots) / len(s.shots) > config.MAX_HIT_RATE):
                    found.append("aimbot")

        # Macro abuse: robotic click timing
        if e.action == "click":
            s.clicks.append(e.timestamp)
            if len(s.clicks) == s.clicks.maxlen:
                c = list(s.clicks)
                gaps = [b - a for a, b in zip(c, c[1:])]
                if statistics.pstdev(gaps) < config.MACRO_STDEV:
                    found.append("macro_abuse")

        # God mode: took damage but health did not drop
        if e.action == "damaged" and e.health is not None:
            if s.health is not None and e.health >= s.health:
                found.append("god_mode")
        if e.health is not None:
            s.health = e.health

        s.last_seq, s.x, s.y, s.ts = e.seq, e.x, e.y, e.timestamp
        return found

    
    
def verify_event(history, event):
        """Independent check: replay the player's recent history on a
        fresh detector, then test the flagged event."""
        d = CheatDetector()
        for past in history:
            d.check(past)
        return d.check(event)