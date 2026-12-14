"""Public drawing requirements. Execute inside the replay sandbox only."""
import json
import sys
import unittest

import drawing

STEP = int(sys.argv[1])
A = ("a", "square", 1, 2, 3)
B = ("b", "circle", -4, 6, 4)
C = ("c", "square", 0, 0, 2)
AB = {frozenset(("a", "b"))}


def wire(rows=(A, B), groups=(("a", "b"),)):
    return json.dumps(dict(version=1, shapes=rows, groups=groups))


class Editor(unittest.TestCase):
    def setUp(self):
        self.d = drawing.Document()
        self.d.add(*A)
        self.d.add(*B)

    def test_1_move(self):
        self.d.select(iter(["b", "b"]))
        self.d.move(2, -4)
        self.assertEqual(self.d.items(), [A, ("b", "circle", -2, 2, 4)])

    def test_1_invalid(self):
        for row in [A, ("", *B[1:]), ("c", "cloud", 1, 2, 3),
                    ("c", "circle", True, 2, 1), ("c", "square", 1, 2, 0),
                    ("c", "circle", 1, 1.5, 2), ("c", "square", 1, 1, True)]:
            self.assertRaises(ValueError, self.d.add, *row)
            self.assertEqual(self.d.items(), [A, B])

    def test_1_atomic_selection(self):
        self.d.select(["b"])
        self.assertRaises(ValueError, self.d.select, iter(["a", "missing"]))
        self.assertEqual(self.d.selection(), {"b"})

    def test_1_isolation(self):
        self.d.select(["a"])
        self.d.items().clear()
        self.d.selection().add("b")
        self.assertEqual(self.d.items(), [A, B])
        self.assertEqual(self.d.selection(), {"a"})
        self.assertEqual(drawing.Document().items(), [])

    def test_1_bad_move(self):
        self.d.select(["a", "b"])
        self.assertRaises(ValueError, self.d.move, 1, False)
        self.assertEqual(self.d.items(), [A, B])

    def test_2_once(self):
        self.d.group(["b", "a"])
        self.d.select(["a", "b"])
        self.d.move(2, 1)
        self.assertEqual([r[2:4] for r in self.d.items()], [(3, 3), (-2, 7)])

    def test_2_membership(self):
        self.d.select(["b"])
        self.d.group(["a", "b"])
        self.d.move(1, 0)
        self.assertEqual(self.d.items()[0][2], 2)
        self.assertEqual(self.d.selection(), {"b"})
        self.d.ungroup("a")
        self.d.move(1, 0)
        self.assertEqual(self.d.items()[0][2], 2)
        self.assertEqual(self.d.groups(), set())

    def test_2_invalid(self):
        for names in [["a"], ["a", "b", "b"], ["a", "z"]]:
            self.assertRaises(ValueError, self.d.group, names)
            self.assertEqual(self.d.groups(), set())

    def test_2_overlap(self):
        self.d.add(*C)
        self.d.group(["a", "b"])
        self.assertRaises(ValueError, self.d.group, ["c", "b"])
        self.assertRaises(ValueError, self.d.ungroup, "c")
        self.assertEqual(self.d.groups(), AB)

    def test_2_snapshot(self):
        self.d.group(["a", "b"])
        self.d.groups().clear()
        self.assertEqual(self.d.groups(), AB)

    def test_3_history(self):
        self.d.group(["a", "b"])
        self.d.select(["a"])
        self.d.move(2, 3)
        after = self.d.items()
        self.assertIs(self.d.undo(), True)
        self.assertEqual(self.d.items(), [A, B])
        self.assertIs(self.d.undo(), True)
        self.assertEqual(self.d.groups(), set())
        self.d.redo()
        self.d.redo()
        self.assertEqual((self.d.groups(), self.d.items()), (AB, after))

    def test_3_branch(self):
        self.d.undo()
        self.d.add(*C)
        self.assertIs(self.d.redo(), False)
        self.assertEqual(self.d.items(), [A, C])

    def test_3_noop(self):
        self.d.undo()
        self.d.move(5, 8)
        self.d.select(["a"])
        self.d.move(0, 0)
        self.assertRaises(ValueError, self.d.add, *A)
        self.assertIs(self.d.redo(), True)
        self.assertEqual(self.d.items(), [A, B])

    def test_3_selection(self):
        self.d.select(["b", "a"])
        self.d.undo()
        self.assertEqual(self.d.selection(), {"a"})
        self.d.redo()
        self.assertEqual(self.d.selection(), {"a"})
        self.d.undo()
        self.d.undo()
        self.assertIs(self.d.undo(), False)

    def test_3_ungroup(self):
        self.d.group(["a", "b"])
        self.d.ungroup("a")
        self.d.undo()
        self.assertEqual(self.d.groups(), AB)
        self.d.redo()
        self.assertEqual(self.d.groups(), set())

    def test_4_wire(self):
        self.d.group(["b", "a"])
        self.d.select(["b"])
        data = json.loads(self.d.dumps())
        self.assertEqual(set(data), {"version", "shapes", "groups"})
        self.assertEqual(data["version"], 1)
        self.assertEqual(data["shapes"], [list(A), list(B)])
        self.assertEqual(list(map(sorted, data["groups"])), [["a", "b"]])

    def test_4_reset(self):
        self.d.undo()
        self.d.select(["a"])
        self.d.loads(wire())
        self.assertEqual((self.d.items(), self.d.groups()), ([A, B], AB))
        self.assertEqual(self.d.selection(), set())
        self.assertIs(self.d.redo(), False)
        self.assertIs(self.d.undo(), False)

    def test_4_atomic(self):
        self.d.add(*C)
        self.d.undo()
        self.d.select(["b"])
        self.assertRaises(ValueError, self.d.loads, wire(groups=[["a", "z"]]))
        self.assertEqual((self.d.items(), self.d.selection()), ([A, B], {"b"}))
        self.assertIs(self.d.redo(), True)
        self.assertEqual(self.d.items(), [A, B, C])

    def test_4_numbers(self):
        for bad in [wire().replace('"version": 1', '"version": true'),
                    wire([("a", "circle", False, 2, 1)], []),
                    wire([("a", "square", 1, 2, -1)], [])]:
            self.assertRaises(ValueError, self.d.loads, bad)

    def test_4_schema(self):
        for bad in ["{", "[]", wire([A, A], []), wire(groups=[["a", "a"]]),
                    wire(groups=[["a"]]), wire(groups=["ab"]),
                    json.dumps(dict(json.loads(wire()), extra=1))]:
            self.assertRaises(ValueError, self.d.loads, bad)
            self.assertEqual(self.d.items(), [A, B])

    def test_5_quotes(self):
        odd = ('a,"b"', "circle", 5, -2, 4)
        self.d.add(*odd)
        self.d.group(["b", odd[0]])
        other = drawing.Document()
        other.loads_csv(self.d.dumps_csv())
        self.assertEqual(other.items(), [A, B, odd])
        self.assertEqual(other.groups(), {frozenset(["b", odd[0]])})

    def test_5_interop(self):
        self.d.loads_csv('a,square,1,2,3,"g,x"\nb,circle,-4,6,4,"g,x"\n')
        self.assertEqual((self.d.items(), self.d.groups()), ([A, B], AB))
        other = drawing.Document()
        other.loads(self.d.dumps())
        self.assertEqual((other.items(), other.groups()), ([A, B], AB))

    def test_5_invalid(self):
        for text in ["c,square,0,0,2,g", "c,square,0,0,2",
                     "c,square,0,0,2,,", "c,square,1.5,0,2,",
                     "c,cloud,0,0,1,", "c,circle,0,0,0,"]:
            self.assertRaises(ValueError, self.d.loads_csv, text)
            self.assertEqual(self.d.items(), [A, B])

    def test_5_atomic(self):
        self.d.select(["a"])
        self.d.undo()
        bad = "c,circle,0,0,2,\nc,square,1,1,3,"
        self.assertRaises(ValueError, self.d.loads_csv, bad)
        self.assertEqual((self.d.items(), self.d.selection()), ([A], {"a"}))
        self.assertIs(self.d.redo(), True)
        self.assertEqual(self.d.items(), [A, B])

    def test_5_empty(self):
        self.d.select(["a"])
        self.d.undo()
        self.d.loads_csv("")
        self.assertEqual((self.d.items(), self.d.selection()), ([], set()))
        self.assertIs(self.d.undo(), False)
        self.assertIs(self.d.redo(), False)

    def test_6_independent(self):
        self.d.select(["b"])
        left, right = drawing.View(self.d), drawing.View(self.d)
        self.assertEqual(left.selection(), set())
        left.select(["a"])
        left.move(1, 0)
        self.assertEqual(right.items()[0][2], 2)
        self.assertEqual(right.selection(), set())
        self.assertEqual(self.d.selection(), {"b"})

    def test_6_group_move(self):
        view = drawing.View(self.d)
        self.d.group(["a", "b"])
        view.select(["b"])
        view.move(3, 0)
        self.assertEqual([r[2] for r in self.d.items()], [4, -1])
        self.d.undo()
        self.assertEqual([r[2] for r in view.items()], [1, -4])
        self.assertEqual(view.selection(), {"b"})

    def test_6_prune(self):
        view = drawing.View(self.d)
        view.select(["b"])
        self.d.undo()
        self.assertEqual(view.selection(), set())
        self.d.redo()
        self.assertEqual(view.selection(), set())

    def test_6_invalid(self):
        view = drawing.View(self.d)
        view.select(["a"])
        self.assertRaises(ValueError, view.select, ["b", "missing"])
        self.assertRaises(ValueError, view.move, True, 2)
        self.assertEqual(view.selection(), {"a"})
        self.assertEqual(self.d.items(), [A, B])

    def test_6_live(self):
        view = drawing.View(self.d)
        view.select(["b"])
        self.d.loads(wire([C], []))
        view.move(1, 0)
        self.assertEqual(view.items(), [C])
        self.assertEqual(view.selection(), set())
        self.d.add(*A)
        self.assertEqual(view.items()[1][3], 2 if STEP == 6 else -2)

    def test_7_projection(self):
        view = drawing.View(self.d)
        view.camera(2, 4, 10)
        self.assertEqual(view.items(), [("a", "square", 6, 6, 6),
                                        ("b", "circle", -4, -2, 8)])
        self.assertEqual(drawing.View(self.d).items()[0][3], -2)
        self.assertEqual(self.d.items(), [A, B])

    def test_7_inverse(self):
        view = drawing.View(self.d)
        view.camera(3, -1, 4)
        view.select(["a"])
        view.move(6, -9)
        self.assertEqual(self.d.items()[0], ("a", "square", 3, 5, 3))
        self.d.undo()
        self.assertEqual(view.items()[0][2:4], (2, -2))

    def test_7_invalid(self):
        view = drawing.View(self.d)
        view.camera(2, 0, 0)
        for args in [(0, 1, 1), (-1, 0, 0), (True, 1, 0), (2, 1.5, 0), (2, 0, False)]:
            self.assertRaises(ValueError, view.camera, *args)
            self.assertEqual(view.items()[0][2:], (2, -4, 6))

    def test_7_fractional_move(self):
        view = drawing.View(self.d)
        view.select(["a"])
        view.camera(2, 7, 9)
        for delta in [(2, 1), (3, 2), (2.0, 2)]:
            self.assertRaises(ValueError, view.move, *delta)
            self.assertEqual(self.d.items(), [A, B])

    def test_7_persistence(self):
        self.d.undo()
        view = drawing.View(self.d)
        view.camera(5, 3, 1)
        view.camera(2, 1, 3)
        self.assertEqual(view.items()[0][2:], (3, -1, 6))
        self.assertEqual(json.loads(self.d.dumps()), json.loads(wire([A], [])))
        self.assertIs(self.d.redo(), True)
        self.assertEqual(self.d.items(), [A, B])

    def test_8_bounds(self):
        self.assertEqual(self.d.bounds("a"), (-0.5, 0.5, 2.5, 3.5))
        self.assertEqual(self.d.bounds("b"), (-6, 4, -2, 8))
        self.assertRaises(ValueError, self.d.bounds, "z")
        view = drawing.View(self.d)
        view.camera(3, -1, 4)
        self.assertEqual(view.bounds("a"), (-2.5, -6.5, 6.5, 2.5))
        self.assertRaises(ValueError, view.bounds, "z")

    def test_8_line(self):
        self.d.add("l", "line", -2, 4, 6)
        self.assertEqual(self.d.bounds("l"), (-5, 4, 1, 4))
        view = drawing.View(self.d)
        view.camera(2, 3, 10)
        self.assertEqual(view.bounds("l"), (-7, 2, 5, 2))

    def test_8_invalid(self):
        for size in [-2, 0, 3, 2.0]:
            self.assertRaises(ValueError, self.d.add, "l", "line", 1, 1, size)
        self.assertRaises(ValueError, self.d.loads, wire([("l", "line", 1, 1, 3)], []))
        self.assertRaises(ValueError, self.d.loads_csv, "l,line,1,1,3,")
        self.assertEqual(self.d.items(), [A, B])

    def test_8_formats(self):
        self.d.loads(wire())
        self.d.add("l", "line", 0, 0, 8)
        other = drawing.Document()
        other.loads_csv(self.d.dumps_csv())
        other.loads(other.dumps())
        self.assertEqual(other.items(), [A, B, ("l", "line", 0, 0, 8)])
        self.assertEqual(other.groups(), AB)

    def test_8_group(self):
        self.d.add("l", "line", 0, 0, 8)
        self.d.group(["a", "l"])
        view = drawing.View(self.d)
        view.camera(2, 0, 0)
        view.select(["a"])
        view.move(4, 6)
        self.assertEqual(self.d.bounds("l"), (-2, -3, 6, -3))
        self.d.undo()
        self.assertEqual(self.d.bounds("l"), (-4, 0, 4, 0))
        self.d.redo()
        self.assertEqual(view.bounds("l"), (-4, 6, 12, 6))


if __name__ == "__main__":
    names = unittest.defaultTestLoader.getTestCaseNames(Editor)
    suite = unittest.TestSuite(Editor(n) for n in names if int(n.split("_")[1]) <= STEP)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful())
