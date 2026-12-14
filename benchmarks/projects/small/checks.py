"""One external test per request. Each runs on an independent snapshot."""
import ast
import unittest
from pathlib import Path

import catalog
import labels
import paging
import reading


def books(*titles):
    return [dict(title=t, author='A', minutes=minutes)
            for minutes, t in enumerate(titles, 1)]


class Changes(unittest.TestCase):
    def test_typo(self):
        self.assertEqual(labels.empty_message(), "No books available.")
        self.assertEqual(reading.results([], "x"), ["No books available."])

    def test_rename(self):
        tree = ast.parse(Path("catalog.py").read_text())
        fn = next(n for n in tree.body if getattr(n, "name", "") == "titles_by")
        names = {node.id for node in ast.walk(fn) if isinstance(node, ast.Name)}
        self.assertIn("matching_titles", names)
        self.assertNotIn("selected", names)
        self.assertEqual(catalog.titles_by(books("b", "a", "a"), "A"), ["a", "a", "b"])

    def test_constant(self):
        data = list(range(120))
        self.assertEqual(paging.DEFAULT_PAGE_SIZE, 20)
        self.assertEqual(paging.page(data, 2), data[20:40])
        self.assertEqual(paging.page(data, 1, 100), data[:100])
        self.assertRaises(ValueError, paging.page, data, 1, 101)
        self.assertEqual(len(reading.results(books(*map(str, data)), "")), 20)

    def test_bug(self):
        data = books("a", "b", "c")
        self.assertTrue(catalog.fits_budget(data[1], 2))
        self.assertFalse(catalog.fits_budget(data[2], 2))
        self.assertEqual(reading.quick_reads(data, 2), ["a - A", "b - A"])

    def test_optional(self):
        self.assertEqual(labels.byline("x", "y"), "x - y")
        self.assertEqual(labels.byline("x", "y", separator=""), "xy")
        self.assertEqual(labels.byline("x", "y", " / "), "x / y")

    def test_delete(self):
        tree = ast.parse(Path("catalog.py").read_text())
        self.assertFalse(any(getattr(n, "name", "") == "_old_key" for n in tree.body))
        self.assertFalse(hasattr(catalog, "_old_key"))
        self.assertEqual(reading.results(books("a b", "ab"), "a b"), ["a b - A"])

    def test_behavior(self):
        data = books("A b", "A  B", "Stra\u00dfe")
        self.assertEqual(catalog.find_books(data, "  a  b\t"), data[1:2])
        self.assertEqual(catalog.find_books(data, " \n "), data)
        self.assertEqual(reading.results(data, "  STRASSE  "), ["Stra\u00dfe - A"])
