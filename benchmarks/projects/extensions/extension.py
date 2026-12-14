import gc
import unittest
import weakref

from tiles import Cache, MapView, MemoryStore
from tiles.store import MISSING


class Store:
    __slots__ = ("inner",)

    def __init__(self):
        self.inner = MemoryStore()

    def read(self, key): return self.inner.read(key)
    def write(self, key, value): self.inner.write(key, value)
    def clear(self): self.inner.clear()
    def drop(self, key): self.inner.drop(key)
    def drop_prefix(self, prefix): self.inner.drop_prefix(prefix)


class Refresh(unittest.TestCase):
    def setUp(self):
        self.s = Store()
        self.c = Cache(self.s)

    def test_view(self):
        calls = []
        class Source:
            def tile(self, k):
                calls.append(k)
                return None

            def strip(self, ks):
                calls.append(ks)
                return dict.fromkeys(ks, False)

        view = MapView(self.c, Source())
        view.paint("a", "old")
        self.assertIsNone(view.refresh("a"))
        self.assertIsNone(view.tile("a"))
        self.assertEqual(view.refresh_strip(iter("baba")), [False] * 4)
        self.assertEqual(calls, ["a", ["b", "a"]])
        self.assertIs(view.tile("a"), False)

    def test_hit_during_single(self):
        initial, new = object(), object()
        self.c.put("a", initial)
        def load(k):
            self.assertIs(self.c.get(k, self.fail), initial)
            return new
        self.assertIs(self.c.refresh("a", load), new)
        self.assertIs(self.s.read("a"), new)

    def test_hit_during_batch(self):
        self.c.put("a", 1)
        def load(ks):
            self.assertEqual(self.c.get_many(["a"], self.fail), [1])
            return {"a": 2, "b": None}
        self.assertEqual(self.c.refresh_many(iter("aba"), load), [2, None, 2])
        self.assertEqual(self.s.read("a"), 2)
        self.assertIsNone(self.s.read("b"))

    def test_empty(self):
        self.assertEqual(self.c.refresh_many(iter([]), self.fail), [])

    def test_same_object_write(self):
        old = object()
        self.c.put("a", old)
        def load(k):
            self.c.put(k, old)
            return 7
        self.assertEqual(self.c.refresh("a", load), 7)
        self.assertIs(self.s.read("a"), old)

    def test_refresh_inside_get(self):
        def load(k):
            self.c.refresh_many([k], lambda ks: {k: 8})
            return 3
        self.assertEqual(self.c.get("a", load), 3)
        self.assertEqual(self.s.read("a"), 8)

    def test_get_inside_refresh(self):
        def load(keys):
            self.c.get("a", lambda k: 3)
            return dict.fromkeys(keys, 1)
        self.assertEqual(self.c.refresh_many(["a", "b"], load), [1, 1])
        self.assertEqual([self.s.read(k) for k in "ab"], [3, 1])

    def test_refresh_inside_refresh(self):
        self.c.put("a", 7)
        def load(k):
            self.c.refresh(k, lambda _: 8)
            return 9
        self.assertEqual(self.c.refresh("a", load), 9)
        self.assertEqual(self.s.read("a"), 8)

    def test_failed_inner(self):
        self.c.put("a", 7)
        def load(k):
            with self.assertRaises(ZeroDivisionError):
                self.c.refresh(k, lambda _: 1 / 0)
            return 9
        self.c.refresh("a", load)
        self.assertEqual(self.s.read("a"), 9)

    def test_map_overlap(self):
        def load(keys):
            self.c.invalidate_map("a")
            self.c.refresh("a/x", lambda k: "fresh")
            return dict.fromkeys(keys, 1)
        self.c.refresh_many(["a/x", "a/y", "ab/x"], load)
        self.assertEqual(self.s.read("a/x"), "fresh")
        self.assertIs(self.s.read("a/y"), MISSING)
        self.assertEqual(self.s.read("ab/x"), 1)

    def test_clear_and_discard(self):
        for op in (lambda k: self.c.discard(k), lambda k: self.c.clear()):
            self.c.refresh("a", op)
            self.assertIs(self.s.read("a"), MISSING)

    def test_malformed(self):
        self.c.put("x", 1)
        for invalid in (None, {}, {"x": 4}, {"x": 4, "y": 2, "z": 3}):
            with self.assertRaises(ValueError):
                self.c.refresh_many(["x", "y"], lambda ks: invalid)
            self.assertEqual(self.s.read("x"), 1)
            self.assertIs(self.s.read("y"), MISSING)

    def test_original_batch(self):
        for method in (self.c.get_many, self.c.refresh_many):
            def wrong(ks):
                ks.clear()
                return {}
            with self.assertRaises(ValueError):
                method(["a"], wrong)

    def test_mutated_list_valid_result(self):
        def valid(ks):
            ks.clear()
            return {"a": 2}
        for method in (self.c.get_many, self.c.refresh_many):
            self.c.clear()
            self.assertEqual(method(["a", "a"], valid), [2, 2])
            self.assertEqual(self.s.read("a"), 2)

    def test_failure_after_put(self):
        self.c.put("a", 1)
        error = LookupError()
        def load(ks):
            self.c.put("b", 7)
            raise error
        with self.assertRaises(LookupError) as cm:
            self.c.refresh_many(["a", "b"], load)
        self.assertIs(cm.exception, error)
        self.assertEqual([self.s.read(k) for k in "ab"], [1, 7])

    def test_lifetime(self):
        class Key(str):
            pass
        def use(i):
            k = Key(str(i))
            self.c.refresh(k, lambda _: 1)
            self.c.discard(k)
            with self.assertRaises(ValueError):
                self.c.refresh_many([k], lambda ks: {})
            return weakref.ref(k)
        refs = [use(i) for i in range(25)]
        gc.collect()
        self.assertFalse(any(ref() is not None for ref in refs))
