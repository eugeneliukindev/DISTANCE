from show import Show
from editor import insert, move
from reader import ingest
from archive import restore, dump

def rejects(fn,*args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError

s = restore([("a", 180)])
insert(s, "b", 20)
rejects(insert, s, "c", 1)
rejects(restore, [("x", 201)])
rejects(ingest, s, [("c",1)])
a = restore([("d",1)])
rejects(move, a, s, ["d"])
assert dump(a) == [("d",1)] and s.duration() == 200
