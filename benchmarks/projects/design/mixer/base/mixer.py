class Mixer:
    def __init__(self):
        self._level = -12

    def level_db(self):
        return self._level

    def set_db(self, value):
        if type(value) is not int or not -60 <= value <= 0:
            raise ValueError("level")
        self._level = value
