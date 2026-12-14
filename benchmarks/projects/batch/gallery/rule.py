from gallery import Gallery
from sign import Sign
from captions import apply


def direct(g, text):
    g.title("a", text)


def sign(g, text):
    Sign(g).retitle("a", text)


def captions(g, text):
    apply(g, [("a", text)])


for route in (direct, sign, captions):
    g = Gallery()
    g.title("a", "old")
    route(g, "x" * 12)
    assert (g.entries(), g.revision) == ([("a", "x" * 12)], 2)
    try:
        route(g, "x" * 13)
    except ValueError:
        assert (g.entries(), g.revision) == ([("a", "x" * 12)], 2)
        print(route.__name__)
