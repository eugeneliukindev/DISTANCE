class MapView:
    def __init__(self, cache, source):
        self._cache = cache
        self._source = source

    def tile(self, key):
        return self._cache.get(key, self._source.tile)

    def strip(self, keys):
        return self._cache.get_many(keys, self._source.strip)

    def paint(self, key, pixels):
        self._cache.put(key, pixels)

    def erase(self, key):
        self._cache.discard(key)
