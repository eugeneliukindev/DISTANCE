class Clip:
    def __init__(self, duration_ms):
        if type(duration_ms) is not int or duration_ms <= 0:
            raise ValueError("duration")
        self._duration_ms = duration_ms
        self._position_ms = 0

    def position_ms(self):
        return self._position_ms

    def seek(self, position_ms):
        if type(position_ms) is not int or not 0 <= position_ms <= self._duration_ms:
            raise ValueError("position")
        self._position_ms = position_ms
