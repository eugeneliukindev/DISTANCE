from show import Show
from segment import Segment


def dump(show):
    return [(s.key, s.seconds) for s in show.segments()]


def restore(rows):
    show = Show()
    for key, seconds in rows:
        show.add(Segment(key, seconds))
    return show
