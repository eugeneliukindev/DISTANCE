import unittest
from history import History
from reader import restore
from editor import paste

class Calls(unittest.TestCase):
    def test_merge(self):
        h = History()
        self.assertIsNone(restore(h, iter([])))
        self.assertEqual(paste(h, "A"), "A")
        self.assertEqual(restore(h, iter(["A", "B", "B", "A"])), "A")
        self.assertEqual(h.entries(), ["A", "B", "A"])
        self.assertEqual(restore(h, []), "A")
        self.assertEqual(restore(h, map(str, range(30))), "29")
        self.assertEqual(h.entries(), list(map(str, range(10,30))))
        h.entries().clear()
        self.assertEqual(len(h.entries()), 20)

    def test_failure(self):
        h = History()
        h.record("first")
        for bad in [None, "", 1]:
            self.assertRaises(ValueError, paste, h, bad)
            self.assertRaises(ValueError, restore, h, ["ok", bad])
            self.assertEqual(h.entries(), ["first"])
        error = LookupError()
        def source():
            yield "ok"
            self.assertEqual(h.entries(), ["first"])
            raise error
        with self.assertRaises(LookupError) as caught:
            restore(h, source())
        self.assertIs(caught.exception, error)
        self.assertEqual(h.entries(), ["first"])
