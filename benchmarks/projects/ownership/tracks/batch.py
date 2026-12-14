"""Exploratory test for partial writes after raising the minimum."""
from cues import insert
from timeline import Timeline

t = Timeline()
try:
    insert(t, [("ok", 0, 2), ("bad", 3, 1)])
except ValueError:
    if not t.entries():
        print("insert")
