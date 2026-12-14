import unittest
from gallery import Gallery
from sign import Sign


class Signs(unittest.TestCase):
    def test_title(self):
        g = Gallery()
        s = Sign(g)
        g.title("a", "One")
        g.title("a", "One")
        self.assertEqual((s.read("a"), g.revision), ("One", 1))
