from probe import *
from editor import set_gap
a = restore([("a", 100),("b", 98)], gap=2)
rejects(set_gap, a, 3)
assert a.duration() == 200
b = restore([("b", 98)], gap=3)
c = restore([("a",100)])
rejects(move, c, b, ["a"])
rejects(ingest, b, [("c",100)])
assert b.duration() == 98 and c.duration() == 100
