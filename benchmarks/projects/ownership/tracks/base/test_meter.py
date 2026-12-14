import unittest
from timeline import Timeline
from meter import Meter


class Playback(unittest.TestCase):
    def test_edges(self):
        t = Timeline()
        m = Meter(t)
        t.put("a", 2, 4)
        self.assertEqual(m.caption(2), "a")
        self.assertEqual(m.caption(6), "")
