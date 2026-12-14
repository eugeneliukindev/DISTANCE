from history import History
from reader import restore
from editor import paste
h = History()
restore(h, iter("abcdef"))
assert h.entries() == list("def")
paste(h, "g")
assert h.entries() == list("efg")
h.record("h")
assert h.entries() == list("fgh")
