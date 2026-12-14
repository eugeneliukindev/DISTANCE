import unittest
from bag import Bag
from counter import Counter


class Inventory(unittest.TestCase):
    def test_increments(self):
        bag = Bag()
        display = Counter(bag)
        bag.add("x", 28)
        bag.add("x", 2)
        self.assertRaises(ValueError, bag.add, "x", 1)
        self.assertEqual(display.total(), 30)
