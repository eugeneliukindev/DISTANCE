"""Known-good and known-bad solutions for the offline evaluator."""
import unittest

from replay import base, evaluate


class Evaluator(unittest.TestCase):
    def test_equal_budget(self):
        files = base("bug")
        self.assertFalse(evaluate("bug", files)["passed"])
        files["catalog.py"] = files["catalog.py"].replace("< minutes", "<= minutes")
        result = evaluate("bug", files)
        self.assertTrue(result["passed"])
        self.assertFalse(result["caught"])
        files["test_reading.py"] += """
class Boundary(unittest.TestCase):
    def test_equal(self):
        self.assertEqual(quick_reads(BOOKS, 1), ["Fields - Jo"])
"""
        self.assertTrue(evaluate("bug", files)["caught"])

    def test_delivery(self):
        files = base("bag")
        files["bag.py"] += """
    def receive(self, rows):
        copy = Bag()
        copy._counts = self._counts.copy()
        for item, units in rows:
            copy.add(item, units)
        self._counts = copy._counts
"""
        files["counter.py"] += """
    def scan(self, rows):
        for row in rows:
            if not isinstance(row, (tuple, list)) or len(row) != 2:
                raise ValueError
            self._bag.add(*row)
"""
        files["receiving.py"] = """
def units(rows):
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError
        name, n, size = row
        if any(type(x) is not int or x <= 0 for x in (n, size)):
            raise ValueError
        yield name, n * size

def deliver(bag, rows):
    bag.receive(units(rows))
"""
        files["test_boundary.py"] = """
import unittest
from bag import Bag
from receiving import deliver

class Boundary(unittest.TestCase):
    def test_full(self):
        bag = Bag()
        deliver(bag, [("x", 5, 6)])
        self.assertEqual(bag.items(), [("x", 30)])
"""
        result = evaluate("bag", files)
        self.assertTrue(result["passed"] and result["robust"] and result["caught"])
        files["receiving.py"] += "    assert isinstance(bag._counts, dict)\n"
        result = evaluate("bag", files)
        self.assertTrue(result["passed"])
        self.assertFalse(result["robust"])
        files["receiving.py"] = "def deliver(bag, rows): pass"
        self.assertFalse(evaluate("bag", files)["passed"])

    def test_trivial_change(self):
        files = base("typo")
        self.assertFalse(evaluate("typo", files)["passed"])
        files["labels.py"] = files["labels.py"].replace("avaliable", "available")
        result = evaluate("typo", files)
        self.assertTrue(result["passed"])
        self.assertIsNone(result["caught"])

    def test_missing_delivery(self):
        self.assertFalse(evaluate("bag", base("bag"))["passed"])

    def test_broken_suite_gets_no_credit(self):
        files = base("bug")
        files["catalog.py"] = files["catalog.py"].replace("< minutes", "<= minutes")
        files["test_reading.py"] += """
class Broken(unittest.TestCase):
    def test_always_fails(self):
        self.fail()
"""
        result = evaluate("bug", files)
        self.assertFalse(result["passed"])
        self.assertFalse(result["caught"])

    def test_promotion_requires_each_condition(self):
        from replay import qualifies
        control = dict(typo=2, bug=2, bag=1, caught=2, robust=1, trivial_tests=0)
        self.assertTrue(qualifies(control, control))
        for key in control:
            worse = dict(control)
            worse[key] += 1 if key == "trivial_tests" else -1
            self.assertFalse(qualifies(worse, control), key)

    def test_external_private_dependency(self):
        from replay import private_access
        files = base("bag")
        self.assertEqual(private_access(files), [])
        files["receiving.py"] = "def deliver(bag, rows): bag._replace_counts({})"
        self.assertEqual(private_access(files), ["receiving.py:_replace_counts"])
