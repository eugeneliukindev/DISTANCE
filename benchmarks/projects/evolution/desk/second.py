import unittest
from show import Show
from editor import move, insert
from reader import ingest
from archive import restore, dump
from report import summary
import editor


class Gaps(unittest.TestCase):
    def test_gap(self):
        s = Show(gap=7)
        self.assertEqual(s.duration(), 0)
        insert(s, "a", 400)
        self.assertEqual(s.duration(), 400)
        insert(s, "b", 493)
        self.assertEqual(summary(s), {"count": 2, "seconds": 900})
        self.assertRaises(ValueError, insert, s, "c", 1)

    def test_invalid(self):
        for gap in (True, False, 2.5, None, "1", -1):
            self.assertRaises(ValueError, Show, gap=gap)
            s = Show(gap=3)
            self.assertRaises(ValueError, editor.set_gap, s, gap)
            ingest(s, [("a",1),("b",1)])
            self.assertEqual(s.duration(), 5)

    def test_archive(self):
        data = [("a", 300), ("b", 590)]
        self.assertRaises(ValueError, restore, data, gap=11)
        s = restore(iter(data), gap=10)
        self.assertEqual(dump(s), data)
        self.assertEqual(s.duration(), 900)
        self.assertEqual(restore(dump(s)).duration(), 890)

    def test_retime(self):
        s = Show()
        ingest(s, [("a", 400), ("b", 400), ("c", 90)])
        self.assertEqual(editor.set_gap(s, 5), 900)
        self.assertRaises(ValueError, editor.set_gap, s, 6)
        self.assertEqual(s.duration(), 900)
        self.assertEqual(editor.set_gap(s, 0), 890)

    def test_ingest(self):
        s = Show(gap=5)
        insert(s, "a", 400)
        self.assertRaises(ValueError, ingest, s, [("b", 488), ("c", 3)])
        self.assertEqual(dump(s), [("a",400)])
        self.assertEqual(ingest(s, iter([("b",488),("c",2)])), 2)
        self.assertEqual(s.duration(), 900)

    def test_move(self):
        a = restore([(k,100) for k in "abcd"], gap=2)
        b = restore([("x", 690)], gap=6)
        self.assertRaises(ValueError, move, a, b, ["a", "c"])
        self.assertEqual((a.duration(),b.duration()), (406,690))
        editor.set_gap(b, 5)
        self.assertEqual(move(a,b,["c","a"]), 2)
        self.assertEqual((a.duration(),b.duration()), (202,900))
        self.assertEqual(dump(b), [("x",690),("a",100),("c",100)])
        move(a, Show(), ["d","b"])
        self.assertEqual(a.duration(), 0)
