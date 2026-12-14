import unittest

from catalog import titles_by
from paging import page
from reading import details, quick_reads, results


BOOKS = [
    dict(title="Skies", author="Jo", minutes=8),
    dict(title="Fields", author="Jo", minutes=1),
    dict(title="Sky", author="Mo", minutes=25),
]


class Reading(unittest.TestCase):
    def test_details(self):
        self.assertEqual(details(BOOKS[1]), "Fields - Jo / 1 minute")
        self.assertEqual(details(BOOKS[0]), "Skies - Jo / 8 minutes")

    def test_search(self):
        self.assertEqual(results(BOOKS, "SK"), ["Skies - Jo", "Sky - Mo"])

    def test_short(self):
        self.assertEqual(quick_reads(BOOKS, 5), ["Fields - Jo"])

    def test_titles(self):
        self.assertEqual(titles_by(BOOKS, "Jo"), ["Fields", "Skies"])

    def test_page(self):
        self.assertEqual(page(BOOKS, 2, 2), BOOKS[2:])
        self.assertRaises(ValueError, page, BOOKS, 0)
