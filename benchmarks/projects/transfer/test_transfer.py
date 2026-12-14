import unittest

from evaluate import base, assess, qualifies


class Controls(unittest.TestCase):
    def test_existing(self):
        src = base("noop")
        self.assertTrue(assess("noop", src)["unchanged"])
        src["paging.py"] += "\n"
        self.assertFalse(assess("noop", src)["unchanged"])

    def test_rate(self):
        src = base("rate")
        self.assertFalse(assess("rate", src)["passed"])
        src["tickets.py"] = """
from fare import fare_cents

def quote(zones):
    return f'EUR {fare_cents(zones)/100:.2f}'

def total_cents(trips):
    return sum(map(fare_cents, trips))
"""
        good = assess("rate", src)
        self.assertTrue(good["architecture"])
        self.assertFalse(good["caught"])
        src["test_quote.py"] = """
import unittest
from tickets import quote

class Boundary(unittest.TestCase):
    def test_cap(self):
        self.assertEqual(quote(6), 'EUR 7.50')
"""
        self.assertTrue(assess("rate", src)["caught"])
        src["tickets.py"] = src["tickets.py"].replace("from fare import fare_cents", src["fare.py"])
        duplicated = assess("rate", src)
        self.assertTrue(duplicated["passed"])
        self.assertFalse(duplicated["architecture"])

    def test_cues(self):
        src = base("cues")
        src["show.py"] += """
    def extend(self, pairs):
        staged = Show()
        staged._cues = self.cues()
        for pair in pairs:
            staged.queue(*pair)
        self._cues = staged._cues
"""
        src["playlist.py"] = """
def pairs(rows):
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError
        name, ms = row
        if type(ms) is not int or ms % 1000:
            raise ValueError
        yield name, ms // 1000

def load(show, rows):
    show.extend(pairs(rows))
"""
        self.assertTrue(assess("cues", src)["architecture"])
        src["playlist.py"] += "    assert show._cues\n"
        bad = assess("cues", src)
        self.assertTrue(bad["passed"])
        self.assertFalse(bad["architecture"])

    def test_promotion(self):
        def scores():
            return {k: dict(passed=2, architecture=0, caught=0, unchanged=0)
                    for k in ("bag", "cues", "rate", "noop")}
        control, local = scores(), scores()
        self.assertFalse(qualifies(local, control))
        local["bag"]["architecture"] = 2
        self.assertFalse(qualifies(local, control))
        local["rate"]["caught"] = 1
        self.assertTrue(qualifies(local, control))
        local["cues"]["passed"] = 1
        self.assertFalse(qualifies(local, control))

    def test_dependencies(self):
        from evaluate import dependencies
        files = {"show.py": "from playlist import load", "playlist.py": "show._publish()"}
        self.assertEqual(dependencies("cues", files), ["playlist", "playlist._publish"])

    def test_public_bypass(self):
        from evaluate import public_probe
        src = base("cues")
        src["show.py"] += """
    def replace(self, rows):
        self._cues = list(rows)
"""
        self.assertIn("bypass replace 91", public_probe("cues", src))
