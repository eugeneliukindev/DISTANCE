"""Exploratory check added after inspecting Tiles, outside the ranking."""
import gc
import unittest
import weakref

from tiles import Cache, MemoryStore


class Key(str):
    pass


class Lifetime(unittest.TestCase):
    def test_completed_keys_during_unrelated_load(self):
        cache = Cache(MemoryStore())

        def finish_one(number):
            key = Key(str(number))
            cache.refresh(key, lambda k: cache.discard(k))
            return weakref.ref(key)

        def outer(_):
            refs = [finish_one(i) for i in range(100)]
            gc.collect()
            self.assertEqual(sum(ref() is not None for ref in refs), 0)

        cache.refresh("unrelated", outer)
