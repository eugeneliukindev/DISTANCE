class Meter:
    def __init__(self, timeline):
        self._timeline = timeline

    def caption(self, time_ms):
        return self._timeline.at(time_ms) or ""
