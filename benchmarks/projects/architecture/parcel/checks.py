import unittest
from checkout import shipping
from manifest import total


class Prices(unittest.TestCase):
    def test_examples(self):
        for grams, cents in [(1, 240), (500, 240), (501, 315), (1000, 315), (1001, 390)]:
            for express in (True, False):
                expected = cents + 180 * express
                self.assertEqual(shipping(grams, express), f"EUR {expected // 100}.{expected % 100:02d}")
        self.assertEqual(shipping(500), "EUR 2.40")

    def test_manifest(self):
        rows = [("standard", 1), ("express", 501), ("standard", 1001)]
        self.assertEqual(total(iter([[n, s] for s, n in rows])), 1125)
        self.assertEqual(total([(500, "standard"), (1000, "express")]), 735)
        self.assertEqual(total(iter(())), 0)

    def test_invalid(self):
        for bad in (0, -1, True, 500.0, None, "1"):
            self.assertRaises(ValueError, shipping, bad)
            self.assertRaises(ValueError, total, [(bad, "standard")])
        for bad in (0, 1, None, "express"):
            self.assertRaises(ValueError, shipping, 1, bad)
        for row in (None, (), (1,), ("1", "express"), [1, True], (1, "other"),
                    (1, "standard", 2), "ab", (1, [])):
            self.assertRaises(ValueError, total, [row])

    def test_stop(self):
        def rows():
            yield (0, "standard")
            self.fail("continued after error")
        self.assertRaises(ValueError, total, rows())
        failure = LookupError()
        def bad():
            yield (1, "express")
            raise failure
        with self.assertRaises(LookupError) as caught:
            total(bad())
        self.assertIs(caught.exception, failure)
