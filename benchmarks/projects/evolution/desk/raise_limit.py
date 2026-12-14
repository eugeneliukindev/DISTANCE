from archive import restore
from editor import insert, move
from reader import ingest

s = restore([("a", 990)])
insert(s, "b", 10)
assert s.duration() == 1000
try:
    insert(s, "c", 1)
except ValueError:
    pass
else:
    raise AssertionError
target = restore([("a", 920)])
ingest(target, [("b", 50)])
move(restore([("c", 30)]), target, ["c"])
assert target.duration() == 1000
