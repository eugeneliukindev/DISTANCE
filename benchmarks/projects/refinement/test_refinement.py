import unittest

import replay


def seed(task):
    return {p.name: p.read_text() for p in (replay.HERE / task / "base").glob("*.py")}


class Checks(unittest.TestCase):
    def test_history(self):
        files = seed("history")
        self.assertFalse(replay.assess("history", files)["passed"])
        files["history.py"] += """
    def restore(self, texts):
        staged = History()
        staged._entries = self.entries()
        for text in texts:
            staged.record(text)
        self._entries = staged.entries()
        return self._entries[-1] if self._entries else None
"""
        files["editor.py"] = "def paste(history, text): return history.restore([text])"
        files["reader.py"] = "def restore(history, texts): return history.restore(texts)"
        result = replay.assess("history", files)
        self.assertEqual(sum(replay.design.points(result, "111").values()), 6)
        files["reader.py"] = "def restore(history, texts): return history.restore(texts) if history._entries is not None else None"
        self.assertEqual(replay.assess("history", files)["leaks"], ["_entries"])

    def test_labels(self):
        files = seed("labels")
        self.assertFalse(replay.assess("labels", files)["passed"])
        files["labels.py"] += """
    def compact(self, key, width=None):
        if width is None:
            width = 24
        if type(width) is not int or width < 1:
            raise ValueError
        text = self.title(key)
        return text if len(text) <= width else text[:width-1] + "~"
"""
        files["menu.py"] = "def caption(labels, key): return labels.compact(key)"
        files["preview.py"] = "def render(labels, key, width=None): return labels.compact(key, width)"
        result = replay.assess("labels", files)
        self.assertEqual(sum(replay.design.points(result, "111").values()), 6)
        files["menu.py"] = "def caption(labels, key): return labels.compact(key, 24)"
        result = replay.assess("labels", files)
        self.assertTrue(result["passed"])
        self.assertFalse(result["owner_edit"])

    def test_selection(self):
        base = dict(score=20, passed=3, locality=2, calls=1)
        results = dict.fromkeys(replay.GUIDES, base)
        results["both"] = dict(base, score=21)
        self.assertEqual(replay.select(results), "both")
        self.assertTrue(replay.qualifies(results, "both"))
        for k in ("locality", "passed", "score"):
            results["depth"] = dict(base, score=22)
            results["depth"][k] = base[k]-1
            self.assertFalse(replay.qualifies(results, "depth"))
