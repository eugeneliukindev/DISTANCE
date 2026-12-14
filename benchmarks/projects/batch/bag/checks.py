import unittest
from bag import Bag
from counter import Counter
from receiving import deliver


class Stock(unittest.TestCase):
    def setUp(self):
        self.b = Bag()
        self.c = Counter(self.b)
        self.b.add("old", 2)

    def test_delivery(self):
        deliver(self.b, iter([["y", 2, 4], ("old", 4, 7), ("y", 2, 1)]))
        self.assertEqual(self.b.items(), [("old", 30), ("y", 10)])
        self.assertEqual(self.c.total(), 40)

    def test_delivery_overflow(self):
        for rows in [[("a", 1, 1), ("old", 1, 29)], [("b", 4, 7), ("b", 3, 1)]]:
            self.assertRaises(ValueError, deliver, self.b, rows)
            self.assertEqual(self.b.items(), [("old", 2)])

    def test_bad_rows(self):
        for row in [("x", True, 2), ("x", 1, False), ("x", -1, -2), ("x", 1.0, 1),
                    ("", 1, 1), ("x", 1), ("x", 1, 2, 3), "abc", None]:
            self.assertRaises(ValueError, deliver, self.b, [("y", 1, 2), row])
            self.assertEqual(self.b.items(), [("old", 2)])

    def test_delivery_error(self):
        def rows():
            yield ("a", 1, 2)
            self.assertEqual(self.c.total(), 2)
            raise RuntimeError("interrupted")
        self.assertRaises(RuntimeError, deliver, self.b, rows())
        self.assertEqual(self.c.total(), 2)

    def test_scan(self):
        other = Counter(self.b)
        def rows():
            yield ["a", 3]
            self.assertEqual(other.total(), 5)
            yield ("a", 1)
        self.c.scan(rows())
        self.assertEqual(self.b.items(), [("old", 2), ("a", 4)])

    def test_scan_overflow(self):
        def rows():
            yield ("old", 28)
            yield ("old", 1)
            self.fail("read past failure")
        self.assertRaises(ValueError, self.c.scan, rows())
        self.assertEqual(self.c.total(), 30)

    def test_scan_error(self):
        def rows():
            yield ("a", 1)
            raise LookupError("interrupted")
        self.assertRaises(LookupError, self.c.scan, rows())
        self.assertEqual(self.c.total(), 3)

    def test_scan_invalid(self):
        for bad in [("a", True), ("a", 0), ("a", 1.2), ("a",), ("a", 1, 2), None]:
            self.assertRaises(ValueError, self.c.scan, [bad])
        self.assertEqual(self.c.total(), 2)

    def test_empty(self):
        deliver(self.b, iter([]))
        self.c.scan(iter([]))
        self.assertEqual(self.b.items(), [("old", 2)])

    def test_mixed(self):
        self.c.scan([("a", 3)])
        deliver(self.b, [("a", 3, 9)])
        self.assertRaises(ValueError, self.c.scan, [("a", 1)])
        self.assertEqual(self.c.total(), 32)
