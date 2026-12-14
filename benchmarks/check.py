"""Run alongside a reviewed candidate.py with python check.py initial|change."""

import sys
import unittest

import candidate


class Writer:
    def __init__(self, write_error, finish_error):
        self.write_error = write_error
        self.finish_error = finish_error
        self.calls = []

    def write(self, text):
        self.calls.append(("write", text))
        if self.write_error:
            raise self.write_error
        return 42

    def finish(self):
        self.calls.append("finish")
        if self.finish_error:
            raise self.finish_error


class Initial(unittest.TestCase):
    def test_point(self):
        self.assertEqual(candidate.parse_point("001,999"), (1, 999))

    def test_path(self):
        self.assertEqual(candidate.parse_path("3,4"), [(3, 4)])
        self.assertEqual(candidate.parse_path("3,4;0,005"), [(3, 4), (0, 5)])

    def test_invalid_point_and_path(self):
        for text in ["", "1,", ",2", "1", "1,2,3", " 1,2", "1,2\n",
                     "+1,2", "1, 2", "\u0661,2", "12345,0", "0,12345"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    candidate.parse_point(text)
                with self.assertRaises(ValueError):
                    candidate.parse_path("0,0;" + text)
        for text in ["", ";1,2", "1,2;", "1,2;;3,4"]:
            with self.assertRaises(ValueError):
                candidate.parse_path(text)

    def test_coordinate_range(self):
        for text in ["-1,2", "1,-2", "1234,5", "0,1234"]:
            with self.assertRaises(ValueError):
                candidate.parse_point(text)
            with self.assertRaises(ValueError):
                candidate.parse_path(text)

    def test_selection(self):
        s = candidate.Selection()
        self.assertIsNone(s.first())
        for name in ("b", "a", "b"):
            s.select(name)
        s.remove("missing")
        self.assertEqual(list(s.names()), ["b", "a"])
        self.assertEqual(s.first(), "b")
        s.remove("b")
        self.assertEqual(s.first(), "a")
        s.remove("a")
        self.assertIsNone(s.first())

    def check_render(self, write_error=None, finish_error=None):
        writer = Writer(write_error, finish_error)
        primary = write_error or finish_error
        if primary:
            with self.assertRaises(type(primary)) as raised:
                candidate.render("abc", writer)
            self.assertIs(raised.exception, primary)
        else:
            self.assertEqual(candidate.render("abc", writer), 42)
        self.assertEqual(writer.calls, [("write", "abc"), "finish"])

    def test_success(self):
        self.check_render()

    def test_write_failure(self):
        self.check_render(write_error=ValueError("write"))

    def test_finish_failure(self):
        self.check_render(finish_error=OSError("cleanup"))

    def test_both_fail(self):
        self.check_render(ValueError("write"), OSError("cleanup"))


class Change(Initial):
    def test_coordinate_range(self):
        self.assertEqual(candidate.parse_point("-1234,0000"), (-1234, 0))
        self.assertEqual(candidate.parse_path("0,-9999;1234,0"), [(0, -9999), (1234, 0)])
        for text in ["--1,0", "-,1", "-12345,0"]:
            with self.assertRaises(ValueError):
                candidate.parse_point(text)
            with self.assertRaises(ValueError):
                candidate.parse_path(text)

    def test_loop(self):
        self.assertEqual(candidate.parse_loop("-1,0;1,0;0,1;-1,0"),
                         [(-1, 0), (1, 0), (0, 1), (-1, 0)])
        for text in ["", "0,0;1,1;0,0", "0,0;1,0;0,1;1,1", "0,0;x;1,1;0,0"]:
            with self.assertRaises(ValueError):
                candidate.parse_loop(text)

    def test_rename(self):
        s = candidate.Selection()
        for name in ("b", "a", "c"):
            s.select(name)
        s.rename("missing", "a")
        s.rename("a", "a")
        s.rename("b", "z")
        self.assertEqual(list(s.names()), ["z", "a", "c"])
        self.assertEqual(s.first(), "z")

    def test_collision(self):
        s = candidate.Selection()
        s.select("b")
        s.select("a")
        with self.assertRaises(ValueError):
            s.rename("b", "a")
        self.assertEqual(list(s.names()), ["b", "a"])

    def test_secondary_error(self):
        primary, secondary = ValueError("write"), OSError("cleanup")
        self.check_render(primary, secondary)
        details = [primary.__cause__, primary.__context__, *vars(primary).values()]
        self.assertTrue(secondary in details or "cleanup" in str(details))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("initial", "change"):
        sys.exit("usage: python check.py initial|change")
    suite = Initial if sys.argv[1] == "initial" else Change
    unittest.main(argv=[sys.argv[0]], defaultTest=suite.__name__)
