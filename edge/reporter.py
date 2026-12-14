import threading
import time

import httpx

from edge import config

HEADERS = {"x-api-key": config.API_KEY}


def send_report(alert):
    try:
        httpx.post(f"{config.COORDINATOR_URL}/report",
                   json=alert, headers=HEADERS, timeout=2)
    except Exception:
        pass  # coordinator down: the edge keeps working


def _heartbeat_loop():
    while True:
        try:
            httpx.post(f"{config.COORDINATOR_URL}/heartbeat",
                       json={"node": config.NODE_ID},
                       headers=HEADERS, timeout=2)
        except Exception:
            pass
        time.sleep(3)


def start_heartbeat():
    threading.Thread(target=_heartbeat_loop, daemon=True).start()