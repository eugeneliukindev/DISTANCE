"""One ordered print queue per printer."""


class Queue:
    def __init__(self):
        self._jobs = {}

    def add(self, name, copies):
        if not isinstance(name, str) or not name or name in self._jobs:
            raise ValueError("invalid or duplicate job")
        if type(copies) is not int or not 1 <= copies <= 240:
            raise ValueError("invalid copies")
        self._jobs[name] = copies

    def jobs(self):
        return list(self._jobs.items())

    def cancel(self, name):
        if name not in self._jobs:
            raise ValueError("unknown job")
        del self._jobs[name]
