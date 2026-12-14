from segment import Segment


def insert(show, key, seconds):
    show.add(Segment(key, seconds))


def move(source, target, keys):
    raise NotImplementedError
