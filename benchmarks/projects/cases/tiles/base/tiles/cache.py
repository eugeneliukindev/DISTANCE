from .store import MISSING


class Cache:
    def __init__(self, store):
        self._store = store

    def get(self, key, load):
        value = self._store.read(key)
        if value is MISSING:
            value = load(key)
            self._store.write(key, value)
        return value

    def get_many(self, keys, load_many):
        found = {}
        missing = []
        for key in keys:
            value = self._store.read(key)
            if value is MISSING:
                missing.append(key)
            else:
                found[key] = value

        if missing:
            loaded = load_many(missing)
            for key, value in loaded.items():
                self._store.write(key, value)
                found[key] = value
        return [found[key] for key in keys]

    def put(self, key, value):
        self._store.write(key, value)

    def discard(self, key):
        self._store.drop(key)

    def clear(self):
        self._store.clear()
