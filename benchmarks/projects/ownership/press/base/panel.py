class Panel:
    def __init__(self, queue):
        self._queue = queue

    def total(self):
        return sum(count for name, count in self._queue.jobs())
