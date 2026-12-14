"""One-based pages in the reading list."""

DEFAULT_PAGE_SIZE = 12
MAX_PAGE_SIZE = 100


def page(items, number, size=DEFAULT_PAGE_SIZE):
    if number < 1 or not 1 <= size <= MAX_PAGE_SIZE:
        raise ValueError("invalid page or size")
    start = (number - 1) * size
    return items[start:start + size]
