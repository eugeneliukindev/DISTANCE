from show import Show
from playlist import load

show = Show()
show.queue("a", 15)
load(show, [("b", 25000)])
assert show.cues() == [("a", 15), ("b", 25)]
for change in (lambda: show.queue("x", 1),
               lambda: load(show, [("x", 1000)])):
    try:
        change()
    except ValueError:
        pass
    else:
        raise AssertionError
other = Show()
try:
    load(other, [("a", 15000), ("b", 26000)])
except ValueError:
    assert not other.cues()
else:
    raise AssertionError
