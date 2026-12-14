"""Counts by item in first-seen order."""


class Bag:
    def __init__(self):
        self._counts = {}

    def add(self, item, units):
        if not isinstance(item, str) or not item:
            raise ValueError("invalid item")
        if type(units) is not int or units < 1:
            raise ValueError("invalid units")
        count = self._counts.get(item, 0) + units
        if count > 30:
            raise ValueError("item limit")
        self._counts[item] = count

    def items(self):
        return list(self._counts.items())
