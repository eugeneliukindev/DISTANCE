import unittest

from candidate import History


def add(n):
    return lambda ps: ps.append([n, n])


class TestHistory(unittest.TestCase):
    def test_limit(self):
        for limit in (-1, 0.1, True, None):
            with self.assertRaises(ValueError):
                History([], limit)

    def test_validation(self):
        for points in (None, (), [(1, 2)], [[1, True]], [[1, 2, 3]], [None]):
            with self.assertRaises(ValueError):
                History(points, 1)

    def test_references(self):
        p = [1, 1]
        h = History([p, p], 1)
        p.clear()
        h.edit(lambda ps: ps[0].__setitem__(0, 2))
        self.assertEqual(h.snapshot(), [[2, 1], [1, 1]])

    def test_snapshots(self):
        h = History([[0, 1]], 1)
        old = h.snapshot()
        old[0].clear()
        held = []
        def change(ps):
            ps[0][0] = 4
            held.append(ps)
            self.assertEqual(h.snapshot(), [[0, 1]])
        self.assertTrue(h.edit(change))
        held[0][0].clear()
        self.assertEqual(h.snapshot(), [[4, 1]])
        self.assertTrue(h.undo())
        self.assertEqual(h.snapshot(), [[0, 1]])
        self.assertTrue(h.redo())
        self.assertEqual(h.snapshot(), [[4, 1]])

    def test_nested(self):
        h = History([], 0)
        def change(ps):
            for op in (h.undo, h.redo, lambda: h.edit(add(9))):
                with self.assertRaises(RuntimeError):
                    op()
            ps.append([1, 1])
        self.assertTrue(h.edit(change))
        self.assertFalse(h.undo())
        self.assertEqual(h.snapshot(), [[1, 1]])

    def test_rollback(self):
        h = History([], 2)
        h.edit(add(1))
        h.edit(add(2))
        h.undo()
        error = LookupError()
        def fail(ps):
            ps.clear()
            raise error
        with self.assertRaises(LookupError) as caught:
            h.edit(fail)
        self.assertIs(caught.exception, error)
        with self.assertRaises(ValueError):
            h.edit(lambda ps: ps.append([1, False]))
        self.assertEqual(h.snapshot(), [[1, 1]])
        self.assertTrue(h.redo())
        self.assertTrue(h.undo())
        self.assertTrue(h.undo())
        self.assertEqual(h.snapshot(), [])

    def test_noop(self):
        h = History([], 1)
        h.edit(add(1))
        h.undo()
        self.assertFalse(h.edit(lambda ps: [1, 2]))
        self.assertTrue(h.redo())

    def test_bool_equal(self):
        h = History([[1, 0]], 2)
        with self.assertRaises(ValueError):
            h.edit(lambda ps: ps[0].__setitem__(0, True))
        self.assertFalse(h.undo())

    def test_truncate(self):
        h = History([], 2)
        for i in range(4):
            h.edit(add(i))
        for _ in range(2):
            self.assertTrue(h.undo())
        self.assertFalse(h.undo())
        self.assertEqual(h.snapshot(), [[0, 0], [1, 1]])
        self.assertTrue(h.redo())
        self.assertTrue(h.edit(add(7)))
        self.assertFalse(h.redo())
        self.assertTrue(h.undo())
        self.assertTrue(h.undo())
        self.assertFalse(h.undo())


if __name__ == "__main__":
    unittest.main()
