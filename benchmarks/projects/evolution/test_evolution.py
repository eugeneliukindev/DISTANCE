import unittest
from collections import Counter

import replay


class Evolution(unittest.TestCase):
    def test_base(self):
        for task, (base, _, _, first, final) in replay.CASES.items():
            files = replay.sources(base)
            for step, expected in enumerate((first, final), 1):
                result = replay.assess(task, step, files)
                self.assertEqual(result["total"], expected)
                self.assertTrue(result["local"])
                self.assertFalse(result["clean"])

    def test_decision(self):
        current = Counter(sequences=1, final=2, lost=1, edits=2)
        both = Counter({**current, "sequences": 2})
        results = {"current": current, "both": both}
        self.assertTrue(replay.adopt(results))
        for key, value in (("sequences", 1), ("lost", 2), ("edits", 1), ("final", 1)):
            results["both"] = Counter({**both, key: value})
            self.assertFalse(replay.adopt(results))
