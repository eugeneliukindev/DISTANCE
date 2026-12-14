from mixer import Mixer
import unittest


class Existing(unittest.TestCase):
    def test_set(self):
        mixer = Mixer()
        self.assertRaises(ValueError, mixer.set_db, 1)
        self.assertEqual(mixer.level_db(), -12)
