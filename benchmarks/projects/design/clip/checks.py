import unittest
from clip import Clip
from player import back, skip
from remote import forward


class Jumps(unittest.TestCase):
    def test_movement(self):
        c = Clip(12456)
        c.seek(123)
        for action, expected in [(skip, 10123), (skip, 12456), (back, 2456), (back, 0)]:
            self.assertEqual(action(c), expected)
            self.assertEqual(c.position_ms(), expected)
        self.assertEqual(forward(c, 3), 3000)
        self.assertEqual(forward(c, 30), 12456)
        self.assertEqual(c.position_ms(), 12456)

    def test_validation(self):
        c = Clip(9000)
        c.seek(420)
        for bad in [True, 1.0, -1, 0, "x", None]:
            self.assertRaises(ValueError, forward, c, bad)
        for bad in [True, 0.1, 9001, -1]:
            self.assertRaises(ValueError, c.seek, bad)
        self.assertEqual(c.position_ms(), 420)
