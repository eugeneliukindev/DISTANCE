from show import Show
from editor import insert
from report import summary


class Studio:
    def __init__(self):
        self._shows = {}

    def show(self, name):
        return self._shows.setdefault(name, Show())

    def record(self, name, key, seconds):
        insert(self.show(name), key, seconds)

    def summaries(self):
        return {name: summary(show) for name, show in self._shows.items()}
