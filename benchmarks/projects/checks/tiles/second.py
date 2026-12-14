import unittest
from first import Store
from tiles import Cache, MapView, MemoryStore


class Extension(unittest.TestCase):
    def setUp(self):
        self.s = Store()
        self.calls = []
        def drop(prefix):
            self.calls.append(prefix)
            for k in list(self.s.data):
                if k.startswith(prefix):
                    self.s.drop(k)
        self.s.drop_prefix = drop
        self.c = Cache(self.s)

    def test_memory(self):
        c = Cache(MemoryStore())
        for k in ("a", "a/1", "a/b/2", "ab/1", "b/a/1"):
            c.put(k, k)
        c.invalidate_map("a")
        for k in ("a", "ab/1", "b/a/1"):
            self.assertEqual(c.get(k, self.fail), k)
        for k in ("a/1", "a/b/2"):
            self.assertEqual(c.get(k, lambda _: 42), 42)

    def test_delegate(self):
        MapView(self.c, None).invalidate_map("city")
        self.assertEqual(self.calls, ["city/"])

    def test_validation(self):
        self.c.put("a/b", 7)
        for name in (None, "", 42, "a/b", "/"):
            with self.assertRaises(ValueError):
                self.c.invalidate_map(name)
        self.assertEqual(self.calls, [])
        self.assertEqual(self.s.data, {"a/b": 7})

    def test_nested(self):
        def load(k):
            def batch(keys):
                self.c.invalidate_map("a")
                return dict.fromkeys(keys, 9)
            self.c.get_many(["a/b", "ab/b", "a"], batch)
            return 3
        self.assertEqual(self.c.get("a/z", load), 3)
        self.assertEqual(self.s.data, {"ab/b": 9, "a": 9})

    def test_failure_during_batch(self):
        error = OSError()
        def broken(prefix):
            self.calls.append(prefix)
            raise error
        self.s.drop_prefix = broken
        def load(keys):
            with self.assertRaises(OSError) as caught:
                self.c.invalidate_map("a")
            self.assertIs(caught.exception, error)
            return dict.fromkeys(keys, 4)
        self.assertEqual(self.c.get_many(["a/1", "b/2"], load), [4, 4])
        self.assertEqual(self.s.data, {"b/2": 4})
        self.assertEqual(self.calls, ["a/"])

    def test_fresh_load(self):
        self.c.invalidate_map("x")
        self.c.get("x/1", lambda k: 3)
        self.assertEqual(self.s.data, {"x/1": 3})
