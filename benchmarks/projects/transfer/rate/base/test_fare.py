import unittest
from fare import fare_cents


class Existing(unittest.TestCase):
    def test_one(self):
        self.assertEqual(fare_cents(1), 125)
