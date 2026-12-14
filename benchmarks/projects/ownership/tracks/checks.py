import unittest

from cues import insert
from meter import Frames, Meter
from timeline import Timeline


class Playback(unittest.TestCase):
    def setUp(self):
        self.t = Timeline()
        self.m = Meter(self.t)
        self.f = Frames(self.t, 25)

    def test_frame_edges(self):
        self.f.put("a", 2, 4)
        self.assertEqual(self.t.entries(), [("a", 50, 100)])
        self.assertEqual([self.f.caption(i) for i in [1, 2, 5, 6]], ["", "a", "a", ""])
        self.assertEqual(self.m.caption(149), "a")

    def test_bad_frame(self):
        for bad in [0, -2, 1.0, False]:
            self.assertRaises(ValueError, Frames, self.t, bad)
        for bad in [False, 1.5, -1]:
            self.assertRaises(ValueError, self.f.caption, bad)
            self.assertRaises(ValueError, self.f.put, "a", bad, 1)
        for bad in [True, 1.0, 0]:
            self.assertRaises(ValueError, self.f.put, "a", 1, bad)
        self.assertEqual(self.t.entries(), [])

    def test_unsorted(self):
        insert(self.t, iter([["a", 2, 3], ("a", 0, 2)]))
        self.assertEqual(self.t.entries(), [("a", 0, 2000), ("a", 2000, 3000)])
        self.assertEqual(self.f.caption(199), "a")
        self.assertEqual(self.f.caption(200), "")

    def test_overlap(self):
        self.t.put("x", 999, 2)
        self.assertRaises(ValueError, insert, self.t, [("z", 2, 1), ("b", 1, 1)])
        self.assertEqual(self.t.entries(), [("x", 999, 2)])

    def test_internal(self):
        self.assertRaises(ValueError, insert, self.t, [("a", 2, 1), ("b", 0, 4)])
        self.assertEqual(self.t.entries(), [])

    def test_invalid_rows(self):
        for row in [("a", 0), ("a", 0, 1, 2), ("", 0, 1), ("x", False, 2),
                    ("a", 0, True), ("a", 2, 0), ("a", 1.0, 2), ("a", -1, 2), None]:
            self.assertRaises(ValueError, insert, self.t, [("a", 10, 1), row])
            self.assertEqual(self.t.entries(), [])

    def test_iterator(self):
        def broken():
            yield "a", 0, 2
            raise RuntimeError("interrupted")
        self.assertRaises(RuntimeError, insert, self.t, broken())
        self.assertEqual(self.t.entries(), [])

    def test_cross_clients(self):
        other = Frames(self.t, 10)
        insert(self.t, [("a", 0, 1)])
        self.f.put("b", 40, 4)
        self.assertEqual(other.caption(99), "a")
        self.assertEqual(other.caption(100), "b")
        self.assertEqual(self.m.caption(1100), "")

    def test_frame_conflict(self):
        self.t.put("a", 24, 2)
        self.assertRaises(ValueError, self.f.put, "b", 1, 1)
        self.assertRaises(ValueError, self.f.put, "", 4, 1)
        self.assertEqual(self.t.entries(), [("a", 24, 2)])

    def test_touch(self):
        self.t.put("a", 999, 1)
        insert(self.t, [])
        insert(self.t, [("b", 1, 1)])
        self.assertEqual(self.m.caption(999), "a")
        self.assertEqual(self.m.caption(1000), "b")
        self.assertEqual(self.m.caption(2000), "")
