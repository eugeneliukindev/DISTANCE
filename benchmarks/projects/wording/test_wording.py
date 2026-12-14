import unittest
from collections import Counter

import audit
import evaluate
from generate import BASE, EDITS, ORIGINAL, guide


class Wording(unittest.TestCase):
    def test_isolated_changes(self):
        self.assertEqual(len(EDITS), 12)
        for key in EDITS:
            changed = guide([key])
            self.assertNotEqual(changed, BASE)
            self.assertEqual(changed.replace(EDITS[key], ORIGINAL[key]), BASE)

    def test_rank_and_floor(self):
        base = Counter(score=40, passed=5, locality=2)
        low = Counter(score=18, passed=3, locality=1)
        results = dict.fromkeys(EDITS, low)
        results.update(base=base, names=Counter(score=23, passed=3, locality=1),
                       owner=Counter(score=22, passed=3, locality=2),
                       purpose=Counter(score=25, passed=3, locality=0),
                       direction=Counter(score=23, passed=3, locality=2))
        self.assertEqual(evaluate.candidates(results), ["direction", "names", "owner"])
        results["names"]["passed"] = 2
        self.assertEqual(evaluate.candidates(results), ["direction", "owner"])

    def test_fallback(self):
        results = {k: Counter(score=10, passed=1) for k in EDITS}
        results["base"] = Counter(score=44, passed=5)
        results["verify"]["score"] = 15
        self.assertEqual(evaluate.candidates(results), ["verify"])

    def test_decision(self):
        base = Counter(sequences=1, final=2, lost=1, edits=2, checks=90, both_limits=1)
        finalist = Counter({**base, "sequences": 2})
        self.assertTrue(evaluate.adopt(dict(base=base, finalist=finalist)))
        for key in base:
            value = base[key] + 1 if key == "lost" else base[key] - 1
            changed = Counter({**finalist, key:value})
            self.assertFalse(evaluate.adopt(dict(base=base, finalist=changed)), key)
        self.assertFalse(evaluate.adopt(dict(base=base, finalist=base)))

    def test_nested_discovery_leaves_original_untouched(self):
        files = {"tests/test_x.py": "def test_a(): pass"}
        self.assertIn("tests/__init__.py", evaluate.discoverable(files))
        self.assertNotIn("tests/__init__.py", files)

    def test_shadowed_stub(self):
        stub = "def total(rows): raise NotImplementedError()\n"
        self.assertEqual(list(audit.hidden_stubs(stub)), [])
        self.assertEqual(list(audit.hidden_stubs(stub + "def total(rows): return 1")), [("total", 1)])

    def test_diagnostics(self):
        original = {"test_a.py": "def test_main(): pass", "a.py": "def f(x): return g(x)"}
        after = {**original, "b.py": "def helper(x): return f(x)",
                 "test_b.py": "def test_extra(): pass"}
        self.assertEqual(evaluate.diagnostics(after, original), dict(tests=1, forwards=1))
