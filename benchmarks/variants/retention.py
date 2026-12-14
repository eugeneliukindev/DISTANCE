"""Supplementary check for discarded key retention, outside the primary score."""
import gc
import weakref

from candidate import Cache


class Key(str):
    pass


def populate(cache):
    refs = []
    for i in range(100):
        key = Key(str(i))
        refs.append(weakref.ref(key))
        cache.put(key, i)
        cache.discard(key)
    return refs


cache = Cache()
keys = populate(cache)
gc.collect()
retained = sum(ref() is not None for ref in keys)
print(retained)
