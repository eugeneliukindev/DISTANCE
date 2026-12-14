import unittest
from board import Board
from keyboard import first
from menu import move_down, move_up


class Moves(unittest.TestCase):
    def test_order(self):
        b = Board()
        for value in "ABCD":
            b.add(value)
        self.assertIs(move_up(b, "C"), True)
        self.assertEqual(b.cards(), list("ACBD"))
        self.assertIs(move_down(b, "C"), True)
        self.assertEqual(b.cards(), list("ABCD"))
        self.assertIs(first(b, "D"), True)
        self.assertEqual(b.cards(), list("DABC"))
        self.assertIs(first(b, "D"), False)
        self.assertIs(move_up(b, "D"), False)
        self.assertIs(move_down(b, "C"), False)
        self.assertEqual(b.cards(), list("DABC"))

    def test_missing(self):
        b = Board()
        for op in first, move_up, move_down:
            self.assertRaises(ValueError, op, b, "a")
        b.add("a")
        for op in first, move_up, move_down:
            self.assertIs(op(b, "a"), False)
            self.assertRaises(ValueError, op, b, "b")
            self.assertEqual(b.cards(), ["a"])
