from shared.models import PlayerEvent
from edge.cheat_detection import CheatDetector


def ev(seq, ts, x=0, y=0, pid="p1", **kw):
    return PlayerEvent(player_id=pid, seq=seq, timestamp=ts, x=x, y=y, **kw)


def test_clean_movement():
    d = CheatDetector()
    d.check(ev(1, 0))
    assert d.check(ev(2, 1, x=5)) == []


def test_speed_hack():
    d = CheatDetector()
    d.check(ev(1, 0))
    assert "speed_hack" in d.check(ev(2, 1, x=30))


def test_teleport():
    d = CheatDetector()
    d.check(ev(1, 0))
    assert "teleport" in d.check(ev(2, 1, x=200))


def test_replay():
    d = CheatDetector()
    d.check(ev(1, 0))
    assert d.check(ev(1, 1)) == ["packet_replay"]


def test_aimbot_reaction():
    d = CheatDetector()
    assert "aimbot" in d.check(ev(1, 0, action="shoot", reaction_ms=20))


def test_aimbot_hit_rate():
    d = CheatDetector()
    r = []
    for i in range(20):
        r = d.check(ev(i + 1, i, action="shoot", hit=True))
    assert "aimbot" in r


def test_macro():
    d = CheatDetector()
    r = []
    for i in range(10):
        r = d.check(ev(i + 1, i * 0.1, action="click"))
    assert "macro_abuse" in r


def test_god_mode():
    d = CheatDetector()
    d.check(ev(1, 0, health=100))
    assert "god_mode" in d.check(ev(2, 1, action="damaged", health=100))