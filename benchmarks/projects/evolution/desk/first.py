import unittest
from studio import Studio
from editor import move
from reader import ingest
from archive import dump, restore
from report import summary


class Edits(unittest.TestCase):
    def setUp(self):
        self.studio = Studio()
        for key in "abcd":
            self.studio.record("A", key, 100)
        self.a = self.studio.show("A")
        self.b = self.studio.show("B")
        self.before = dump(self.a)

    def test_import(self):
        self.assertEqual(ingest(self.a, iter([["e", 499], ("f", 1)])), 2)
        self.assertEqual(self.studio.summaries()["A"], {"count": 6, "seconds": 900})
        self.assertEqual(dump(self.a), self.before + [("e", 499), ("f", 1)])

    def test_import_bad_rows(self):
        for row in [None, "ab", (1, 2), ("a", 3), ("e", 2), ("f", True),
                    ("f",), ("f", 1, 2), (" ", 10), ("f", 0), ("f", 500)]:
            with self.subTest(row=row):
                self.assertRaises(ValueError, ingest, self.a, [("e", 1), row])
                self.assertEqual(dump(self.a), self.before)

    def test_move(self):
        self.studio.record("B", "x", 700)
        self.assertEqual(move(self.a, self.b, iter("db")), 2)
        self.assertEqual(dump(self.a), self.before[::2])
        self.assertEqual(dump(self.b), [("x",700)] + self.before[1::2])
        self.assertEqual(self.studio.summaries()["B"], {"count": 3, "seconds": 900})
        self.assertEqual(dump(restore(dump(self.b))), dump(self.b))

    def test_empty(self):
        self.assertEqual(move(self.a, self.b, iter([])), 0)
        self.assertEqual(ingest(self.a, []), 0)
        self.assertEqual(dump(self.a), self.before)

    def test_invalid_moves(self):
        for keys in [["a","z"], ["a","a"], [None], [1], [[]], [""]]:
            self.assertRaises(ValueError, move, self.a, self.b, keys)
            self.assertEqual(dump(self.a), self.before)
            self.assertFalse(dump(self.b))
        self.assertRaises(ValueError, move, self.a, self.a, ["b"])
        self.assertEqual(dump(self.a), self.before)

    def test_target_failure(self):
        for row in [("c", 1), ("x", 701)]:
            target = restore([row])
            self.assertRaises(ValueError, move, self.a, target, ["b","c"])
            self.assertEqual(dump(self.a), self.before)
            self.assertEqual(dump(target), [row])

    def test_iterator(self):
        failure = LookupError()
        def source(value):
            yield value
            self.assertEqual(dump(self.a), self.before)
            self.assertFalse(dump(self.b))
            raise failure
        for fn, args in [(move, (self.a, self.b, source("a"))),
                         (ingest, (self.a, source(("e", 1))))]:
            with self.assertRaises(LookupError) as caught:
                fn(*args)
            self.assertIs(caught.exception, failure)
            self.assertEqual(dump(self.a), self.before)
            self.assertFalse(dump(self.b))
