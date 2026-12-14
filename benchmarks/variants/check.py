"""Run with candidate.py in an isolated directory and pass Cache, Writer or Format."""
import json
import unittest

import candidate as c


class Cache(unittest.TestCase):
    def setUp(self):
        self.cache = c.Cache()

    def fetch(self, load):
        return self.cache.fetch("a", load)

    def test_falsey_hits(self):
        for v in (None, 0, False, []):
            self.cache.put("a", v)
            self.assertIs(self.fetch(self.fail), v)

    def test_put(self):
        self.assertIsNone(self.fetch(lambda: self.cache.put("a", "new")))
        self.assertEqual(self.fetch(self.fail), "new")

    def test_discard_absent(self):
        self.fetch(lambda: self.cache.discard("a"))
        self.assertEqual(self.fetch(lambda: 4), 4)

    def test_clear(self):
        self.cache.put("b", 7)
        self.fetch(self.cache.clear)
        self.assertEqual(self.fetch(lambda: 4), 4)
        self.assertEqual(self.cache.fetch("b", lambda: 5), 5)

    def test_other_keys(self):
        def load():
            self.cache.put("b", 7)
            self.cache.discard("c")
            return 42
        self.fetch(load)
        self.assertEqual(self.fetch(self.fail), 42)

    def test_nested_load(self):
        def load():
            self.assertIsNone(self.fetch(lambda: None))
            return 1
        self.assertEqual(self.fetch(load), 1)
        self.assertIsNone(self.fetch(self.fail))

    def test_failed_inner(self):
        def load():
            with self.assertRaises(ZeroDivisionError):
                self.fetch(lambda: 1 / 0)
            return 8
        self.fetch(load)
        self.assertEqual(self.fetch(self.fail), 8)

    def test_failed_outer(self):
        def load():
            self.cache.put("a", 9)
            raise LookupError
        with self.assertRaises(LookupError):
            self.fetch(load)
        self.assertEqual(self.fetch(self.fail), 9)

    def test_aba(self):
        def load():
            self.cache.put("a", 0)
            self.cache.discard("a")
            return 1
        self.assertEqual(self.fetch(load), 1)
        self.assertEqual(self.fetch(lambda: 2), 2)


class Cancel(BaseException):
    pass


class Writer(unittest.TestCase):
    def run_case(self, fn, rows, expected, *errors):
        events = []
        failures = {name: Cancel(name) for name in errors}

        def record(name):
            events.append(name)
            if name in failures:
                raise failures[name]

        class Output:
            def write(self, value): record(("write", value))
            def abort(self): record("abort")
            def close(self): record("close")
            def commit(self): record("commit")

        class Sink:
            def open(self):
                record("open")
                return Output()

        def encode(row):
            record("encode")
            return row * 2

        if failures:
            with self.assertRaises(Cancel) as error:
                fn(rows, Sink(), encode)
            primary, *secondary = failures.values()
            self.assertIs(error.exception, primary)
            if secondary:
                self.assertEqual(primary.secondary, tuple(secondary))
        else:
            self.assertEqual(fn(rows, Sink(), encode), expected.count("encode"))
        self.assertEqual(events, ["open", *expected])

    def test_empty(self):
        self.run_case(c.export, [], ["commit", "close"])

    def test_preview(self):
        rows = iter([0, 3, 5])
        self.run_case(c.preview, rows, ["encode", ("write", 0), "encode", ("write", 6), "commit", "close"])
        self.assertEqual(next(rows), 5)

    def test_full(self):
        self.run_case(c.export, iter([2, 1, 0]), ["encode", ("write", 4), "encode", ("write", 2),
                                                 "encode", ("write", 0), "commit", "close"])

    def test_open(self):
        self.run_case(c.preview, [], [], "open")

    def test_commit_and_cleanup(self):
        self.run_case(c.export, [], ["commit", "abort", "close"], "commit", "abort", "close")

    def test_cancel(self):
        self.run_case(c.preview, [2], ["encode", "abort", "close"], "encode", "close")

    def test_write(self):
        self.run_case(c.export, [1], ["encode", ("write", 2), "abort", "close"], ("write", 2), "abort")

    def test_close(self):
        self.run_case(c.preview, [], ["commit", "close"], "close")


class Format(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(c.read_csv(" 001 , 255 ,0"), [1, 255, 0])
        self.assertEqual(c.read_json("[0,255,1]"), [0, 255, 1])
        self.assertEqual(c.largest_json("[2,19,3]"), 19)
        self.assertEqual(c.largest_csv("2,19,3"), 19)

    def test_csv_syntax(self):
        for s in ("", "1,", "+2", "1_2", "1\n", "\t1", "1 2", "\u0661"):
            with self.assertRaises(c.InvalidSamples):
                c.read_csv(s)

    def test_json_syntax(self):
        for s in ("[", "{}", "[]", "true", "[true]", '["1"]', "[1.0]", "null", "[[1]]"):
            with self.assertRaises(c.InvalidSamples):
                c.read_json(s)

    def test_range(self):
        for s in ("256", "-1"):
            for fn in (c.read_csv, c.largest_csv):
                with self.assertRaises(c.InvalidSamples):
                    fn(s)
            for fn in (c.read_json, c.largest_json):
                with self.assertRaises(c.InvalidSamples):
                    fn("[" + s + "]")

    def test_invalid_custom(self):
        self.assertTrue(issubclass(c.InvalidSamples, ValueError))
        for data in ([], [False], [1.0], ["1"], [256], [-1], [None]):
            with self.assertRaises(c.InvalidSamples):
                c.read("s", lambda text: iter(data))

    def test_custom(self):
        data = [1, 0, 255]
        self.assertIsNot(c.read("s", lambda text: data), data)
        self.assertEqual(c.read("abc", lambda text: (ord(ch) for ch in text)), [97, 98, 99])

    def test_long_valid_csv(self):
        self.assertEqual(c.read_csv("0" * 5000 + "1"), [1])

    def test_decoder_failures(self):
        for error in (ValueError(), OSError(), json.JSONDecodeError("x", "", 0)):
            def broken(text):
                raise error
            def stream(text):
                yield 1
                raise error
            for fn in (broken, stream):
                with self.assertRaises(type(error)) as caught:
                    c.read("x", fn)
                self.assertIs(caught.exception, error)


if __name__ == "__main__":
    unittest.main()
