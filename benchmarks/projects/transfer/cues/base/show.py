class Show:
    def __init__(self):
        self._cues = []

    def queue(self, label, seconds):
        if not isinstance(label, str) or not label.strip():
            raise ValueError("label")
        if type(seconds) is not int or seconds < 1:
            raise ValueError("duration")
        if sum(t for _, t in self._cues) + seconds > 90:
            raise ValueError("show too long")
        self._cues.append((label, seconds))

    def cues(self):
        return list(self._cues)
