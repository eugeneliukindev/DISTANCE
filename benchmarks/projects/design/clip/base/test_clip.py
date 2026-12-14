import unittest
from clip import Clip


class Existing(unittest.TestCase):
    def test_position(self):
        clip = Clip(12500)
        clip.seek(100)
        self.assertRaises(ValueError, clip.seek, -1)
        self.assertEqual(clip.position_ms(), 100)
