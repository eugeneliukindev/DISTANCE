"""Additional checks selected after reading the generated tests."""
import unittest

from tiles import Cache, MemoryStore
from tiles.store import MISSING


class Overlap(unittest.TestCase):
    def setUp(self):
        self.store = MemoryStore()
        self.c = Cache(self.store)

    def test_new_work_after_invalidation(self):
        def outer(k):
            self.c.invalidate_map("a")
            self.assertEqual(self.c.get("a/new", lambda _: "fresh"), "fresh")
            return "old"
        self.assertEqual(self.c.get("a/old", outer), "old")
        self.assertIs(self.store.read("a/old"), MISSING)
        self.assertEqual(self.store.read("a/new"), "fresh")

    def test_same_key_reloaded_after_invalidation(self):
        def outer(k):
            self.c.invalidate_map("a")
            self.c.get(k, lambda _: 10)
            return 5
        self.assertEqual(self.c.get("a/x", outer), 5)
        self.assertEqual(self.store.read("a/x"), 10)
