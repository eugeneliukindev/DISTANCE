class Counter:
    def __init__(self, bag):
        self._bag = bag

    def total(self):
        return sum(n for item, n in self._bag.items())
