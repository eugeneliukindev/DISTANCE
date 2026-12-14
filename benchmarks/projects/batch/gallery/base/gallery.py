"""Ordered exhibit catalog. Revision counts visible changes."""


class Gallery:
    def __init__(self):
        self._titles = {}
        self.revision = 0

    def title(self, key, text):
        if not isinstance(key, str) or not key:
            raise ValueError("invalid key")
        if not isinstance(text, str) or not text.strip() or len(text) > 48:
            raise ValueError("invalid title")
        if self._titles.get(key) != text:
            self._titles[key] = text
            self.revision += 1

    def entries(self):
        return list(self._titles.items())
