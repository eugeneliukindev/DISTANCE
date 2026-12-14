"""Public store contract. Other implementations live in downstream projects."""

MISSING = object()


class MemoryStore:
    def __init__(self):
        self._data = {}

    def read(self, key):
        return self._data.get(key, MISSING)

    def write(self, key, value):
        self._data[key] = value

    def drop(self, key):
        self._data.pop(key, None)

    def clear(self):
        self._data.clear()
