class History:
    def __init__(self):
        self._entries = []

    def record(self, text):
        if not isinstance(text, str) or not text:
            raise ValueError("text")
        if not self._entries or self._entries[-1] != text:
            self._entries.append(text)
            self._entries = self._entries[-20:]

    def entries(self):
        return list(self._entries)
