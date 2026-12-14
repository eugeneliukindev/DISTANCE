"""Time is in integer milliseconds. The right edge is exclusive."""


class Timeline:
    def __init__(self):
        self._clips = []

    def put(self, label, start_ms, duration_ms):
        if not isinstance(label, str) or not label:
            raise ValueError("invalid label")
        if type(start_ms) is not int or start_ms < 0:
            raise ValueError("invalid start")
        if type(duration_ms) is not int or duration_ms < 1:
            raise ValueError("invalid duration")
        end_ms = start_ms + duration_ms
        if any(start_ms < end and start < end_ms for start, end, _ in self._clips):
            raise ValueError("overlap")
        self._clips.append((start_ms, end_ms, label))
        self._clips.sort()

    def entries(self):
        return [(label, start, end - start) for start, end, label in self._clips]

    def at(self, time_ms):
        for start, end, label in self._clips:
            if start <= time_ms < end:
                return label
        return None
