import json
import unittest

from jobs_io import append_csv, append_json
from panel import Panel
from queueing import Queue


class Printing(unittest.TestCase):
    def setUp(self):
        self.q = Queue()
        self.q.add("old", 2)
        self.p = Panel(self.q)

    def test_json(self):
        append_json(self.q, '[{"job":"z","count":240},{"job":"a","count":1}]')
        self.assertEqual(self.q.jobs(), [("old", 2), ("z", 240), ("a", 1)])
        self.assertEqual(self.p.total(), 243)

    def test_csv(self):
        append_csv(self.q, '"a,b",3\n"b""c",4\n')
        self.assertEqual(self.q.jobs(), [("old", 2), ("a,b", 3), ('b"c', 4)])

    def test_empty(self):
        append_csv(self.q, "")
        append_json(self.q, "[]")
        self.p.repeat(iter([]), "-copy")
        self.assertEqual(self.q.jobs(), [("old", 2)])

    def test_json_invalid(self):
        for text in ["{", "{}", "null", '[{"job":"x","count":1,"id":3}]',
                     '[{"job":"x"}]', '[["x",1]]']:
            self.assertRaises(ValueError, append_json, self.q, text)
            self.assertEqual(self.q.jobs(), [("old", 2)])

    def test_json_atomic(self):
        for name, count in [("bad", True), ("bad", 1.0), ("bad", 241),
                            ("old", 2), ("new", 1), ("", 1)]:
            text = json.dumps([dict(job="new", count=3), dict(job=name, count=count)])
            self.assertRaises(ValueError, append_json, self.q, text)
            self.assertEqual(self.q.jobs(), [("old", 2)])

    def test_csv_atomic(self):
        for bad in ["old,2", "new,4", ",1", "x,0", "x,241", "x,1.0", "x,5,7", "a"]:
            self.assertRaises(ValueError, append_csv, self.q, "new,1\n" + bad)
            self.assertEqual(self.q.jobs(), [("old", 2)])

    def test_repeat(self):
        other = Panel(self.q)
        self.q.add("b", 7)
        self.p.repeat(iter(["b", "old", "b"]), "+")
        self.assertEqual(self.q.jobs()[-2:], [("b+", 7), ("old+", 2)])
        self.assertEqual(other.total(), 18)

    def test_repeat_atomic(self):
        self.q.add("b", 2)
        self.q.add("b+", 7)
        initial = self.q.jobs()
        for names, suffix in [(["old", "b"], "+"), (["old", "x"], "!"),
                              (["old"], ""), (["old"], 4)]:
            self.assertRaises(ValueError, self.p.repeat, names, suffix)
            self.assertEqual(self.q.jobs(), initial)

    def test_iterator(self):
        def names():
            yield "old"
            raise RuntimeError("interrupted")
        self.assertRaises(RuntimeError, self.p.repeat, names(), "+")
        self.assertEqual(self.q.jobs(), [("old", 2)])

    def test_live(self):
        append_csv(self.q, "x,240")
        self.q.cancel("old")
        self.p.repeat(["x"], "+")
        self.assertEqual(self.p.total(), 480)
        self.assertRaises(ValueError, self.q.add, "x+", 1)
        self.assertEqual(self.q.jobs(), [("x", 240), ("x+", 240)])
