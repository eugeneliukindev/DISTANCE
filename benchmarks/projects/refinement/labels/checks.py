from labels import Labels
from menu import caption
from preview import render
import unittest

class Calls(unittest.TestCase):
    def test_width(self):
        labels = Labels()
        for n in (1, 23, 24, 25, 50):
            title = "x" * (n-1) + "y"
            labels.put("a", " " + title)
            expected = title if n <= 24 else title[:23] + "~"
            self.assertEqual(caption(labels, "a"), expected)
            self.assertEqual(render(labels, "a"), expected)
            for w in (1, 2, 24, 33, 60):
                self.assertEqual(render(labels, "a", w), title if n <= w else title[:w-1] + "~")
            self.assertEqual(labels.title("a"), title)

    def test_errors(self):
        labels = Labels()
        labels.put("a","A")
        for bad in (0,-1,True,False,1.2,"2"):
            self.assertRaises(ValueError, render, labels, "a", bad)
        self.assertRaises(KeyError, caption, labels, "unknown")
        self.assertRaises(KeyError, render, labels, "unknown")
