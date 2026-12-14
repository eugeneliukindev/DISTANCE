class Sign:
    def __init__(self, gallery):
        self._gallery = gallery

    def read(self, key):
        return dict(self._gallery.entries())[key]
