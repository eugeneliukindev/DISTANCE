import unittest
from tickets import quote, total_cents


class Tickets(unittest.TestCase):
    def test_cap(self):
        self.assertEqual([quote(n) for n in (1, 4, 6, 7, 999)],
                         ["EUR 1.25", "EUR 5.00", "EUR 7.50", "EUR 7.50", "EUR 7.50"])
        self.assertEqual(total_cents(iter([1, 6, 7])), 1625)
        self.assertEqual(total_cents(iter([])), 0)

    def test_invalid(self):
        for value in (0, -1, True, 2.0, None, "1"):
            self.assertRaises(ValueError, quote, value)
            self.assertRaises(ValueError, total_cents, [1, value])

    def test_stop(self):
        def rows():
            yield 0
            self.fail("read past failure")
        self.assertRaises(ValueError, total_cents, rows())
        error = LookupError()
        def broken():
            yield 1
            raise error
        with self.assertRaises(LookupError) as caught:
            total_cents(broken())
        self.assertIs(caught.exception, error)
