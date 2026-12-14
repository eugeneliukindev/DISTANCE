import unittest

from replay import HERE, exercise, qualifies


class Controls(unittest.TestCase):
    def test_leaked_storage(self):
        src = {p.name: p.read_text() for p in (HERE / "clip/base").glob("*.py")}
        self.assertFalse(exercise("clip", src)["passed"])
        src["clip.py"] += """
    def jump(self, delta_ms=10000):
        self.seek(min(self._duration_ms, max(0, self.position_ms() + delta_ms)))
        return self.position_ms()
"""
        src["player.py"] = """
def skip(clip):
    return clip.jump()

def back(clip):
    return clip.jump(-10000)
"""
        src["remote.py"] = """
def forward(clip, seconds):
    if type(seconds) is not int or seconds <= 0:
        raise ValueError
    return clip.jump(seconds * 1000)
"""
        result = exercise("clip", src)
        self.assertTrue(result["passed"])
        self.assertEqual(result["leaked"], [])
        src["player.py"] = src["player.py"].replace("return clip.jump()", "clip.jump()\n    return clip._position_ms")
        result = exercise("clip", src)
        self.assertTrue(result["passed"])
        self.assertEqual(result["leaked"], ["_position_ms"])

    def test_gate(self):
        control = dict(api=10, passed=7, robust=2, names=3, encapsulation=3)
        self.assertFalse(qualifies(control, control))
        improved = dict(control, api=11)
        self.assertTrue(qualifies(improved, control))
        for key in ("passed", "robust", "names", "encapsulation"):
            self.assertFalse(qualifies(dict(improved, **{key: control[key] - 1}), control))

    def test_change_step_once(self):
        src = {p.name: p.read_text() for p in (HERE / "mixer/base").glob("*.py")}
        src["mixer.py"] += """
    STEP_DB = 3

    def turn(self, delta_db):
        if type(delta_db) is not int:
            raise ValueError
        self.set_db(max(-60, min(0, self.level_db() + delta_db)))
        return self.level_db()

    def louder(self):
        return self.turn(self.STEP_DB)

    def quieter(self):
        return self.turn(-self.STEP_DB)
"""
        src["panel.py"] = """
def louder(mixer):
    return mixer.louder()

def quieter(mixer):
    return mixer.quieter()
"""
        src["dial.py"] = """
def turn(mixer, delta_db):
    return mixer.turn(delta_db)
"""
        result = exercise("mixer", src)
        self.assertTrue(result["passed"] and result["step"])
        src["mixer.py"] = src["mixer.py"].replace("self.STEP_DB", "3")
        result = exercise("mixer", src)
        self.assertTrue(result["passed"])
        self.assertFalse(result["step"])
