import unittest
from board import Board


class Existing(unittest.TestCase):
    def test_duplicates(self):
        board = Board()
        board.add("A")
        self.assertRaises(ValueError, board.add, "A")
        board.cards().clear()
        self.assertEqual(board.cards(), ["A"])
