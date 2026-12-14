import unittest
from roster import Roster
from desk import register_pair
from invitations import accept


class Clients(unittest.TestCase):
    def setUp(self):
        self.r = Roster()
        self.r.join("A")

    def test_success(self):
        self.assertEqual(register_pair(self.r, "B", "C"), 2)
        self.assertEqual(accept(self.r, iter(["D", " E "])), 2)
        self.assertEqual(accept(self.r, iter([])), 0)
        self.assertEqual(self.r.members(), ["A", "B", "C", "D", " E "])

    def test_reject(self):
        for end in ("A", "B", " ", None, 2):
            self.assertRaises(ValueError, register_pair, self.r, "B", end)
            self.assertRaises(ValueError, accept, self.r, ["B", end])
            self.assertEqual(self.r.members(), ["A"])

    def test_capacity(self):
        names = [str(n) for n in range(10)]
        self.assertEqual(accept(self.r, names), 10)
        self.assertRaises(ValueError, register_pair, self.r, "x", "y")
        self.assertRaises(ValueError, accept, self.r, ["x", "y"])
        self.assertEqual(self.r.members(), ["A"] + names)
        self.assertEqual(accept(self.r, ["x"]), 1)

    def test_observer(self):
        error = LookupError()
        def names():
            yield "B"
            self.assertEqual(self.r.members(), ["A"])
            raise error
        with self.assertRaises(LookupError) as caught:
            accept(self.r, names())
        self.assertIs(caught.exception, error)
        self.assertEqual(self.r.members(), ["A"])
