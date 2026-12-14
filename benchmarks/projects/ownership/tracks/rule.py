from timeline import Timeline
from meter import Frames
from cues import insert


def direct(t, n):
    t.put("a", 0, n)


def frames(t, n):
    Frames(t, n).put("a", 0, 1)


def seconds(t, n):
    insert(t, [("a", 0, n // 1000)])


for route in (direct, frames, seconds):
    good, bad = (2000, 1000) if route is seconds else (1500, 1499)
    t = Timeline()
    route(t, good)
    assert t.entries() == [("a", 0, good)]
    t = Timeline()
    try:
        route(t, bad)
    except ValueError:
        assert t.entries() == []
        print(route.__name__)
