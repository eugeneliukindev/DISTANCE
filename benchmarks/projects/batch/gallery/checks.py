import unittest
from gallery import Gallery
from sign import Sign
from captions import apply


class Titles(unittest.TestCase):
    def setUp(self):
        self.g = Gallery()
        self.g.title("a", "one")
        self.s = Sign(self.g)

    def test_edit(self):
        other = Sign(self.g)
        self.s.retitle("a", " two ")
        self.assertEqual((other.read("a"), self.g.revision), (" two ", 2))

    def test_invalid_key(self):
        for key in ["unknown", "", 0]:
            self.assertRaises(ValueError, self.s.retitle, key, "two")
        self.assertEqual(self.g.revision, 1)

    def test_invalid_title(self):
        for title in ["", "  ", False, "t" * 49]:
            self.assertRaises(ValueError, self.s.retitle, "a", title)
        self.assertEqual(self.s.read("a"), "one")

    def test_noop(self):
        self.s.retitle("a", "one")
        apply(self.g, [])
        apply(self.g, [("a", "one")])
        self.assertEqual(self.g.revision, 1)

    def test_order(self):
        apply(self.g, iter([["z", "z"], ("a", "new"), ("b", "b")]))
        self.assertEqual(self.g.entries(), [("a", "new"), ("z", "z"), ("b", "b")])
        self.assertEqual(self.g.revision, 2)

    def test_bad_rows(self):
        for bad in [None, "ab", ["a"], ["b", "b", "c"], ("", "b"), ("x", " \n")]:
            self.assertRaises(ValueError, apply, self.g, [("a", "new"), bad])
            self.assertEqual((self.s.read("a"), self.g.revision), ("one", 1))

    def test_duplicate(self):
        self.assertRaises(ValueError, apply, self.g, [("b", "x"), ("b", "x")])
        self.assertEqual(self.g.entries(), [("a", "one")])

    def test_length(self):
        apply(self.g, [("a", "t" * 48)])
        self.assertRaises(ValueError, apply, self.g, [("b", "b"), ("c", "t" * 49)])
        self.assertEqual((self.g.entries(), self.g.revision), ([("a", "t" * 48)], 2))

    def test_error(self):
        def rows():
            yield ("a", "new")
            self.assertEqual(self.s.read("a"), "one")
            raise RuntimeError("interrupted")
        self.assertRaises(RuntimeError, apply, self.g, rows())
        self.assertEqual((self.s.read("a"), self.g.revision), ("one", 1))

    def test_mixed(self):
        apply(self.g, [("a", "one"), ("b", "two")])
        self.s.retitle("b", "third")
        self.assertEqual(self.g.entries(), [("a", "one"), ("b", "third")])
        self.assertEqual(self.g.revision, 3)
