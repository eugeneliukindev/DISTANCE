import gc
import unittest
import weakref
from tiles import Cache, MapView
from tiles.store import MISSING


class Store:
    def __init__(self):
        self.data = {}

    def read(self, k):
        return self.data.get(k, MISSING)

    def write(self, k, v):
        self.data[k] = v

    def drop(self, k):
        self.data.pop(k, None)

    def clear(self):
        self.data.clear()


class Base(unittest.TestCase):
    def setUp(self):
        self.s = Store()
        self.c = Cache(self.s)

    def test_iter(self):
        calls = []
        self.c.put("b", False)
        def load(keys):
            calls.append(keys)
            return {"a": None, "c": 0}
        self.assertEqual(self.c.get_many(iter("cbabc"), load), [0, False, None, False, 0])
        self.assertEqual(calls, [["c", "a"]])
        self.assertIsNone(self.c.get("a", self.fail))

    def test_empty(self):
        self.assertEqual(self.c.get_many(iter([]), self.fail), [])

    def test_malformed(self):
        for result in ({"a": 1}, {"a": 1, "b": 2, "c": 3}, [1, 2], None):
            with self.assertRaises(ValueError):
                self.c.get_many(["a", "b"], lambda ks: result)
            self.assertEqual(self.s.data, {})

    def test_single(self):
        def load(key):
            self.c.put(key, "new")
            return "old"
        self.assertEqual(self.c.get("x", load), "old")
        self.assertEqual(self.s.data, {"x": "new"})

    def test_view(self):
        def strip(keys):
            view.erase("a")
            view.paint("b", 9)
            return dict.fromkeys(keys, 2)
        view = MapView(self.c, type("Source", (), {"strip": staticmethod(strip)})())
        self.assertEqual(view.strip(["a", "b", "c"]), [2, 2, 2])
        self.assertEqual(self.s.data, {"b": 9, "c": 2})

    def test_clear(self):
        def load(keys):
            self.c.clear()
            self.c.put("x", 7)
            return dict.fromkeys(keys, 2)
        self.assertEqual(self.c.get_many(["a", "x"], load), [2, 2])
        self.assertEqual(self.s.data, {"x": 7})

    def test_nested_single(self):
        def load(keys):
            self.c.get("a", lambda k: 3)
            return dict.fromkeys(keys, 2)
        self.assertEqual(self.c.get_many(["a", "b"], load), [2, 2])
        self.assertEqual(self.s.data, {"a": 3, "b": 2})

    def test_nested_batch(self):
        def load(key):
            self.c.get_many(["a"], lambda ks: {"a": 6})
            return 3
        self.assertEqual(self.c.get("a", load), 3)
        self.assertEqual(self.s.data, {"a": 6})

    def test_failed_inner(self):
        def load(k):
            with self.assertRaises(ZeroDivisionError):
                self.c.get(k, lambda key: 1 / 0)
            return 8
        self.c.get("a", load)
        self.assertEqual(self.s.data, {"a": 8})

    def test_bad_batch_after_edit(self):
        def load(ks):
            self.c.put("a", 9)
            return {"a": 2}
        with self.assertRaises(ValueError):
            self.c.get_many(["a", "b"], load)
        self.assertEqual(self.s.data, {"a": 9})

    def test_error(self):
        error = LookupError()
        def load(ks):
            raise error
        with self.assertRaises(LookupError) as cm:
            self.c.get_many(["a"], load)
        self.assertIs(cm.exception, error)
        self.assertEqual(self.c.get("a", lambda k: 2), 2)

    def test_retention(self):
        class Key(str):
            pass
        def once(i):
            k = Key(str(i))
            self.c.get(k, lambda _: 1)
            self.c.discard(k)
            return weakref.ref(k)
        refs = [once(i) for i in range(50)]
        gc.collect()
        self.assertFalse(any(ref() is not None for ref in refs))
