import raise_limit
from editor import set_gap
from archive import restore

s = restore([("x", 940), ("y", 50)], gap=5)
assert set_gap(s, 10) == 1000
try:
    set_gap(s, 11)
except ValueError:
    assert s.duration() == 1000
else:
    raise AssertionError
