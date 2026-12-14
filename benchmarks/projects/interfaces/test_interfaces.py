import unittest

import replay


def seed():
    return {p.name: p.read_text() for p in (replay.CASE / "base").glob("*.py")}


def solution():
    files = seed()
    files["roster.py"] += """
    def join_many(self, names):
        pending = Roster()
        pending._names = self.members()
        for name in names:
            pending.join(name)
        count = len(pending._names) - len(self._names)
        self._names = pending._names
        return count
"""
    files["desk.py"] = """def register_pair(roster, first, second):
    return roster.join_many([first, second])
"""
    files["invitations.py"] = """def accept(roster, names):
    return roster.join_many(names)
"""
    return files


class Evaluation(unittest.TestCase):
    def test_seed_fails(self):
        self.assertFalse(replay.roster(seed())["passed"])

    def test_shared_rule(self):
        result = replay.roster(solution())
        self.assertTrue(result["passed"])
        self.assertEqual(sum(replay.prior.points(result, "111").values()), 6)

    def test_private_access(self):
        files = solution()
        files["desk.py"] = files["desk.py"].replace(
            "    return", "    assert roster._names is not None\n    return")
        result = replay.roster(files)
        self.assertTrue(result["passed"])
        self.assertTrue(result["private"])
        self.assertEqual(result["leaks"], ["_names"])

    def test_copied_limit(self):
        files = solution()
        files["roster.py"] = files["roster.py"].replace(
            "pending.join(name)", """if not isinstance(name, str) or not name.strip() or name in pending._names:
                raise ValueError("name")
            if len(pending._names) >= 12:
                raise ValueError("full")
            pending._names.append(name)""")
        result = replay.roster(files)
        self.assertTrue(result["passed"])
        self.assertFalse(result["owner_edit"])

    def test_selection(self):
        base = dict(passed=5, roster=1, score=40, names=2, calls=2, encapsulation=3)
        better = dict(base, score=41, calls=3)
        self.assertTrue(replay.qualifies(better, base))
        for key in ("passed", "roster", "score", "calls"):
            self.assertFalse(replay.qualifies(dict(better, **{key: better[key]-1}), base))
