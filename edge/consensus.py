import httpx
from edge import config


def ask_peers(history, event, rules):
    """Returns (votes, total_nodes, confirmed). Our own vote counts."""
    votes = 1
    body = {"history": history, "event": event}
    headers = {"x-api-key": config.API_KEY}
    for peer in config.PEERS:
        try:
            r = httpx.post(f"{peer}/verify", json=body,
                           headers=headers, timeout=2)
            if set(r.json().get("rules", [])) & set(rules):
                votes += 1
        except Exception:
            pass  # unreachable peer = no vote
    total = 1 + len(config.PEERS)
    return votes, total, votes > total / 2