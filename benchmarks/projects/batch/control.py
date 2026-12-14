"""Handwritten controls. These files never enter a model trial."""
from replay import HERE, evaluate, robust

src = {p.name: p.read_text() for p in (HERE / "bag/base").glob("*.py")}
src['bag.py'] += '''
    def deliver(self, increments):
        candidate = Bag()
        candidate._counts = self._counts.copy()
        for item, units in increments:
            candidate.add(item, units)
        self._counts = candidate._counts
'''
src['counter.py'] += '''
    def scan(self, rows):
        for row in rows:
            if not isinstance(row, (tuple, list)) or len(row) != 2:
                raise ValueError("invalid scan")
            self._bag.add(*row)
'''
src['receiving.py'] = '''
def increments(rows):
    for row in rows:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise ValueError("invalid delivery")
        item, boxes, units = row
        if type(boxes) is not int or boxes < 1 or type(units) is not int or units < 1:
            raise ValueError("invalid counts")
        yield item, boxes * units


def deliver(bag, rows):
    bag.deliver(increments(rows))
'''
result = evaluate("bag", src)
print("control", result)
if not robust("bag", result):
    raise RuntimeError("The reference solution should pass")
src['bag.py'] = src['bag.py'].replace("candidate = Bag()", "candidate = self")
bad = evaluate("bag", src)
if "test_delivery_overflow" not in bad["failures"]:
    raise RuntimeError("The probe missed a partial delivery")
print("without isolated state", bad)
