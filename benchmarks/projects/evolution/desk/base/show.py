from segment import Segment


class Show:
    def __init__(self):
        self._segments = []

    def add(self, segment):
        if not isinstance(segment, Segment):
            raise ValueError("segment")
        if any(s.key == segment.key for s in self._segments):
            raise ValueError("duplicate")
        if self.duration() + segment.seconds > 900:
            raise ValueError("too long")
        self._segments.append(segment)

    def segments(self):
        return tuple(self._segments)

    def duration(self):
        return sum(item.seconds for item in self._segments)
