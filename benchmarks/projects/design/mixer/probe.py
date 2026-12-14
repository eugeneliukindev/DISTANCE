from panel import louder, quieter
from dial import turn
from mixer import Mixer

m = Mixer()
assert louder(m) == -7
assert turn(m, -2) == -9
assert quieter(m) == -14
assert m.level_db() == -14
