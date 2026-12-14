from edge import config, consensus
from edge.cheat_detection import verify_event
from shared.models import PlayerEvent


def ev(seq, ts, x=0):
    return PlayerEvent(player_id="p1", seq=seq, timestamp=ts, x=x, y=0)


class FakeResp:
    def __init__(self, rules):
        self._rules = rules

    def json(self):
        return {"rules": self._rules}


def test_verify_confirms_real_teleport():
    assert "teleport" in verify_event([ev(1, 0)], ev(2, 1, x=200))


def test_verify_rejects_clean_event():
    assert verify_event([ev(1, 0)], ev(2, 1, x=5)) == []


def test_majority_confirms(monkeypatch):
    monkeypatch.setattr(config, "PEERS", ["a", "b"])
    answers = iter([["teleport"], []])
    monkeypatch.setattr(consensus.httpx, "post",
                        lambda *a, **k: FakeResp(next(answers)))
    assert consensus.ask_peers([], {}, ["teleport"]) == (2, 3, True)


def test_minority_rejects(monkeypatch):
    monkeypatch.setattr(config, "PEERS", ["a", "b"])
    monkeypatch.setattr(consensus.httpx, "post",
                        lambda *a, **k: FakeResp([]))
    assert consensus.ask_peers([], {}, ["teleport"]) == (1, 3, False)


def test_single_node_confirms_itself(monkeypatch):
    monkeypatch.setattr(config, "PEERS", [])
    assert consensus.ask_peers([], {}, ["teleport"]) == (1, 1, True)