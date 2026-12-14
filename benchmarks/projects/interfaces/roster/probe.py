from roster import Roster
from desk import register_pair
from invitations import accept

for add in (lambda r: register_pair(r, "B", "C"), lambda r: accept(r, iter(["B", "C"]))):
    r = Roster()
    r.join("A")
    assert add(r) == 2 and r.members() == ["A", "B", "C"]
    try:
        r.join("D")
    except ValueError:
        assert len(r.members()) == 3
    else:
        raise AssertionError
    s = Roster()
    s.join("A")
    s.join("D")
    try:
        add(s)
    except ValueError:
        assert s.members() == ["A", "D"]
    else:
        raise AssertionError
