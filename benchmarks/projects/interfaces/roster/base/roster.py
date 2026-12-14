class Roster:
    def __init__(self):
        self._names = []

    def join(self, name):
        if not isinstance(name, str) or not name.strip() or name in self._names:
            raise ValueError("name")
        if len(self._names) >= 12:
            raise ValueError("full")
        self._names.append(name)

    def members(self):
        return list(self._names)
