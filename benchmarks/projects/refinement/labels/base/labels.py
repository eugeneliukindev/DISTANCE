class Labels:
    def __init__(self):
        self._titles = {}

    def put(self, key, title):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title")
        self._titles[key] = title.strip()

    def title(self, key):
        return self._titles[key]
