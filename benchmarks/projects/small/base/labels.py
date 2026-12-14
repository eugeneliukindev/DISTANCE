"""User-facing labels in the reading list."""


def empty_message():
    return "No books avaliable."


def byline(title, author):
    return f"{title} - {author}"


def duration_label(minutes):
    unit = "minute" if minutes == 1 else "minutes"
    return f"{minutes} {unit}"
