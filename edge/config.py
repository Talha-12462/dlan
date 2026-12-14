import os

NODE_ID = os.getenv("NODE_ID", "edge-1")
PEERS = [p for p in os.getenv("PEERS", "").split(",") if p]
COORDINATOR_URL = os.getenv("COORDINATOR_URL", "http://localhost:9000")
API_KEY = os.getenv("API_KEY", "dev-key")

MAX_SPEED = 15.0
TELEPORT_DISTANCE = 50.0
MIN_REACTION_MS = 100
MAX_HIT_RATE = 0.95
AIM_WINDOW = 20
MACRO_WINDOW = 10
MACRO_STDEV = 0.005