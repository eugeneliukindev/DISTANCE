"""Reading-list filters. A book is a mapping with title, author and minutes."""


def titles_by(books, author):
    selected = [book["title"] for book in books if book["author"] == author]
    return sorted(selected)


def fits_budget(book, minutes):
    return book["minutes"] < minutes


def _old_key(book):
    return book["title"].lower().replace(" ", "")


def find_books(books, query):
    needle = query.casefold()
    return [book for book in books if needle in book["title"].casefold()]
