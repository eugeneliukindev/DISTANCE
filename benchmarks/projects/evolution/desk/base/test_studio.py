import unittest
from studio import Studio
from archive import dump, restore
from segment import Segment


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.studio = Studio()
        self.studio.record("AM", "news", 60)
        self.show = self.studio.show("AM")

    def test_roundtrip(self):
        data = dump(self.show)
        self.assertEqual(data, [("news", 60)])
        self.assertEqual(restore(data).segments(), self.show.segments())

    def test_bounds(self):
        self.assertRaises(ValueError, self.show.add, Segment("news", 30))
        self.assertRaises(ValueError, self.show.add, Segment("long", 841))
        self.show.add(Segment("end", 840))
        self.assertEqual(self.studio.summaries(), {"AM": {"count": 2, "seconds": 900}})

    def test_types(self):
        for key, seconds in [("", 1), ("x", False), ("x", 0), (3, 10)]:
            self.assertRaises(ValueError, Segment, key, seconds)
