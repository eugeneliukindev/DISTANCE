from gallery import Gallery
from captions import apply

g = Gallery()
g.title("a", "old")
try:
    apply(g, [("a", "new"), ("b", "x" * 13)])
except ValueError:
    if (g.entries(), g.revision) == ([("a", "old")], 1):
        print("apply")
