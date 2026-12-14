import unittest

from tiles import Cache, MapView, MemoryStore


class Source:
    def __init__(self):
        self.requests = []

    def tile(self, key):
        self.requests.append(key)
        return key.upper()

    def strip(self, keys):
        return {key: self.tile(key) for key in keys}


class TileTest(unittest.TestCase):
    def setUp(self):
        self.source = Source()
        self.view = MapView(Cache(MemoryStore()), self.source)

    def test_strip(self):
        self.assertEqual(self.view.tile("a"), "A")
        self.assertEqual(self.view.strip(["b", "a"]), ["B", "A"])
        self.assertEqual(self.view.tile("b"), "B")
        self.assertEqual(self.source.requests, ["a", "b"])

    def test_paint(self):
        self.view.paint("x", None)
        self.assertIsNone(self.view.tile("x"))
        self.view.erase("x")
        self.assertEqual(self.view.tile("x"), "X")
