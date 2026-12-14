from catalog import find_books, fits_budget
from labels import byline, duration_label, empty_message
from paging import page


def results(books, query, number=1):
    rows = page(find_books(books, query), number)
    return [byline(b["title"], b["author"]) for b in rows] or [empty_message()]


def quick_reads(books, minutes):
    return [byline(b["title"], b["author"]) for b in books if fits_budget(b, minutes)]


def details(book):
    return byline(book["title"], book["author"]) + " / " + duration_label(book["minutes"])
