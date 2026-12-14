import unittest
from show import Show


class Existing(unittest.TestCase):
    def test_snapshot(self):
        show = Show()
        show.queue("intro", 8)
        show.cues().clear()
        self.assertEqual(show.cues(), [("intro", 8)])
