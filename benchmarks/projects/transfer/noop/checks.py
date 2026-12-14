import unittest
from paging import page


class Pages(unittest.TestCase):
    def test_existing(self):
        items = list(range(120))
        self.assertEqual(page(items, 1), items[:12])
        self.assertEqual(page(items, 1, 100), items[:100])
        self.assertRaises(ValueError, page, items, 1, 101)
