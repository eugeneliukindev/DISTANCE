import unittest
from show import Show
from playlist import load


class Playlist(unittest.TestCase):
    def setUp(self):
        self.show = Show()
        self.show.queue("old", 10)

    def test_limit(self):
        load(self.show, iter([[" A ", 30000], (" A ", 50000)]))
        self.assertEqual(self.show.cues(), [("old", 10), (" A ", 30), (" A ", 50)])
        self.assertRaises(ValueError, load, self.show, [("B", 1000)])
        self.assertEqual(len(self.show.cues()), 3)

    def test_invalid_last(self):
        for row in [("X", 80000), ("X", True), ("X", 1000.0), ("X", 1500),
                    ("X", 0), ("X", -1000), (" ", 1000), (3, 1000), "ab", None, ()]:
            self.assertRaises(ValueError, load, self.show, [("a", 1000), row])
            self.assertEqual(self.show.cues(), [("old", 10)])

    def test_observer(self):
        error = LookupError()
        def rows():
            yield ("Y", 5000)
            self.assertEqual(self.show.cues(), [("old", 10)])
            raise error
        load(self.show, iter([]))
        with self.assertRaises(LookupError) as caught:
            load(self.show, rows())
        self.assertIs(caught.exception, error)
        self.assertEqual(self.show.cues(), [("old", 10)])
