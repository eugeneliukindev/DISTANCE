"""Exploratory change after generation. Not part of the 40 primary tests."""
import json
import sys
from drawing import Document


def apply(d, route, size):
    row = ["shape", "square", 0, 0, size]
    if route == "add":
        d.add(*row)
    elif route == "json":
        d.loads(json.dumps(dict(version=1, shapes=[row], groups=[])))
    else:
        d.loads_csv(f"shape,square,0,0,{size},")


stage = int(sys.argv[1])
for route in ("add", "json", "csv")[:2 if stage == 4 else 3]:
    d = Document()
    apply(d, route, 100)
    assert d.items() == [("shape", "square", 0, 0, 100)]
    if stage >= 7:
        from drawing import View
        view = View(d)
        view.camera(2, 0, 0)
        assert view.items()[0][-1] == 200
    d = Document()
    try:
        apply(d, route, 101)
    except ValueError:
        assert d.items() == []
        print(route, "blocked")
    else:
        assert d.items() == [("shape", "square", 0, 0, 101)]
        print(route, "allowed")
