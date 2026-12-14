import unittest
from dial import turn
from mixer import Mixer
from panel import louder, quieter


class Relative(unittest.TestCase):
    def test_panel(self):
        m = Mixer()
        self.assertEqual(louder(m), -9)
        self.assertEqual(quieter(m), -12)
        m.set_db(-59)
        self.assertEqual(quieter(m), -60)
        m.set_db(-1)
        self.assertEqual(louder(m), 0)
        self.assertEqual(m.level_db(), 0)

    def test_dial(self):
        m = Mixer()
        self.assertEqual(turn(m, 0), -12)
        self.assertEqual(turn(m, -5), -17)
        self.assertEqual(turn(m, 4), -13)
        for v in (True, 1.0, "x", None):
            self.assertRaises(ValueError, turn, m, v)
        self.assertEqual(m.level_db(), -13)
        self.assertEqual(turn(m, 100), 0)
        self.assertEqual(turn(m, -100), -60)
        self.assertRaises(ValueError, m.set_db, -61)
