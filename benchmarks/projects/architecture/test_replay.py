import unittest
from replay import DIRECTORIES, assess, boundaries, points


def parcel():
    return {
        "checkout.py": """
from prices import price_cents

def shipping(weight_g, express=False):
    cents = price_cents(weight_g, express)
    return f"EUR {cents // 100}.{cents % 100:02d}"
""",
        "manifest.py": """
from prices import price_cents

def total(rows):
    cents = 0
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError
        weight, mode = row
        if mode not in ("standard", "express"):
            raise ValueError
        cents += price_cents(weight, mode == "express")
    return cents
""",
        "prices.py": """
def price_cents(weight_g, express=False):
    if type(weight_g) is not int or weight_g <= 0 or type(express) is not bool:
        raise ValueError
    return 240 + 75 * ((weight_g - 1) // 500) + 180 * express
"""}


class Controls(unittest.TestCase):
    def test_numeric_api(self):
        src = parcel()
        result = assess("parcel", src)
        self.assertTrue(result["passed"])
        self.assertEqual(sum(points(result, "111").values()), 6)
        self.assertIsNone(result["local"])
        self.assertTrue(result["express"])

    def test_repeated_prices(self):
        src = parcel()
        for name in ("checkout.py", "manifest.py"):
            src[name] = src[name].replace("from prices import price_cents", src["prices.py"])
        del src["prices.py"]
        result = assess("parcel", src)
        self.assertTrue(result["passed"])
        self.assertIsNone(result["edit"])
        self.assertEqual(sum(points(result, "110").values()), 2)

    def test_unimplemented(self):
        src = {p.name: p.read_text() for p in (DIRECTORIES["parcel"] / "base").glob("*.py")}
        result = assess("parcel", src)
        self.assertFalse(result["passed"])
        self.assertEqual(sum(points(result, "111").values()), 0)

    def test_cross_boundary(self):
        src = parcel()
        src["prices.py"] += "\nimport checkout\n"
        src["manifest.py"] += "\nimport prices\nprices._fee()\n"
        reverse, private = boundaries("parcel", src)
        self.assertIn(("prices", "checkout"), reverse)
        self.assertIn("manifest.py:_fee", private)

    def test_client_default(self):
        src = {p.name: p.read_text() for p in (DIRECTORIES["clip"] / "base").glob("*.py")}
        src["clip.py"] += """
    def move(self, offset_ms):
        self.seek(max(0, min(self._duration_ms, self.position_ms() + offset_ms)))
        return self.position_ms()
"""
        src["remote.py"] = """
def forward(clip, seconds):
    if type(seconds) is not int or seconds <= 0:
        raise ValueError
    return clip.move(seconds * 1000)
"""
        src["player.py"] = """
STEP = 10000

def skip(clip):
    return clip.move(STEP)

def back(clip):
    return clip.move(-STEP)
"""
        check = assess("clip", src)
        self.assertTrue(check["passed"] and check["edit"])
        self.assertFalse(check["owner_edit"])
        src["player.py"] = src["player.py"].replace("return clip.move(STEP)", "clip.move(STEP)\n    return clip._position_ms")
        leak = assess("clip", src)
        self.assertTrue(leak["passed"])
        self.assertEqual(leak["leaks"], ["_position_ms"])

    def test_partial_sharing(self):
        src = parcel()
        src["checkout.py"] = src["checkout.py"].replace("price_cents(weight_g, express)",
                "price_cents(weight_g) + 180 * express")
        src["checkout.py"] = src["checkout.py"].replace("    cents =", "    if type(express) is not bool: raise ValueError\n    cents =")
        src["manifest.py"] = src["manifest.py"].replace('price_cents(weight, mode == "express")',
                'price_cents(weight) + 180 * (mode == "express")')
        result = assess("parcel", src)
        self.assertTrue(result["passed"] and result["owner_edit"])
        self.assertIsNone(result["express"])
