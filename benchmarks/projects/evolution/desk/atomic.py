from archive import restore, dump
from editor import move

source = restore([(k, 100) for k in "abcd"], gap=2)
target = restore([("x", 690)], gap=6)
before = dump(source), dump(target)
try:
    move(source, target, ["c", "a"])
except ValueError:
    print("unchanged" if (dump(source), dump(target)) == before else "partial write")
else:
    print("accepted over limit")
