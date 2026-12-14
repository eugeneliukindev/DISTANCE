"""Rescore saved Python projects offline in read-only bubblewrap sandboxes."""
import ast
import difflib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS = HERE.parent
sys.path.insert(0, str(PROJECTS))
from score import write_sources
from small import replay as small
from batch import replay as batch


def base(task):
    directory = PROJECTS / ("batch/bag" if task == "bag" else "small")
    return {p.name: p.read_text() for p in (directory / "base").glob("*.py")}


def detects(task, files):
    mutant = files.copy()
    if task == "bag":
        starter = "test_counter"
        external = "_external.Stock.test_delivery"
        checks = PROJECTS / "batch/bag/checks.py"
        mutant["receiving.py"] += """

_original_delivery = deliver
def deliver(bag, rows):
    before = dict(bag.items())
    result = _original_delivery(bag, rows)
    if any(n == 30 and before.get(k) != n for k, n in bag.items()):
        raise ValueError("item limit")
    return result
"""
    else:
        starter = "test_reading"
        external = "_external.Changes.test_bug"
        checks = PROJECTS / "small/checks.py"
        mutant["catalog.py"] += """

_original_budget = fits_budget
def fits_budget(book, minutes):
    return book["minutes"] != minutes and _original_budget(book, minutes)
"""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, mutant)
        caught = not small.suite(folder)[0]
        write_sources(folder, {k: v for k, v in base(task).items() if k.startswith("test")})
        if not small.suite(folder, starter)[0]:
            raise RuntimeError("Starter already detects this fault")
        (folder / "_external.py").write_text(checks.read_text())
        if small.suite(folder, external)[0]:
            raise RuntimeError("Hidden check missed this fault")
        return caught


def evaluate(task, files):
    if task == "bag":
        result = batch.evaluate(task, files)
        passed = "edits" in result
    else:
        result = small.evaluate(task, files)
        passed = all(result[k] for k in ("local", "original", "focus"))
    caught = None if task == "typo" else passed and detects(task, files)
    robust = batch.robust(task, result) if task == "bag" else None
    return dict(passed=passed, caught=caught, robust=robust, checks=result)


def private_access(files):
    """Diagnostic only. A rename can miss calls to private methods."""
    accesses = set()
    for path in ("receiving.py", "counter.py"):
        for node in ast.walk(ast.parse(files.get(path, ""))):
            if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
                if isinstance(node.value, ast.Name) and node.value.id == "self":
                    continue
                accesses.add(f"{path}:{node.attr}")
    return sorted(accesses)


def summarize(rows):
    totals = dict(typo=0, bug=0, bag=0, robust=0, caught=0, substantive_tests=0,
                  trivial_tests=0, production=0, tests=0, commands=0, updates=0,
                  input=0, uncached=0, output=0)
    for row in rows:
        task, files = row["task"], row["files"]
        result = evaluate(task, files)
        if task == "bag":
            result["private_access"] = private_access(files)
        print(row["guide"], task, row["rep"], result)
        totals[task] += result["passed"]
        totals["robust"] += bool(result["robust"])
        totals["caught"] += bool(result["caught"])
        changes = bag_changes(files) if task == "bag" else result["checks"]
        for key in ("tests", "production"):
            totals[key] += changes[key]
        if changes["tests"]:
            totals["trivial_tests" if task == "typo" else "substantive_tests"] += 1
        usage = row["usage"]
        totals["input"] += usage["input_tokens"]
        totals["uncached"] += usage["input_tokens"] - usage["cached_input_tokens"]
        totals["output"] += usage["output_tokens"]
        totals["commands"] += len(row["exits"])
        totals["updates"] += row["updates"]
    return totals


def bag_changes(files):
    original = base("bag")
    changes = {"production": 0, "tests": 0}
    for path in sorted(original.keys() | files.keys()):
        old = original.get(path, "").splitlines()
        new = files.get(path, "").splitlines()
        kind = "tests" if Path(path).stem.startswith("test") else "production"
        for op, i, j, k, end in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if op != "equal":
                changes[kind] += j - i + end - k
    return changes


def qualifies(candidate, control):
    benefits = ("typo", "bug", "bag", "robust", "caught")
    return (all(candidate[k] >= control[k] for k in benefits)
            and candidate["trivial_tests"] <= control["trivial_tests"])


if __name__ == "__main__":
    rows = list(map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()))
    guides = ("none", "strict", "pony", "integrated", "revised")
    expected = {(g, t, i) for g in guides for t in ("typo", "bug", "bag") for i in (1, 2)}
    actual = {(r["guide"], r["task"], r["rep"]) for r in rows}
    if expected != actual or len(rows) != len(expected):
        raise ValueError("Incomplete or duplicate trials")
    scores = {}
    for guide in guides:
        scores[guide] = summarize([r for r in rows if r["guide"] == guide])
        print("TOTAL", guide, scores[guide])
    print("Integrated qualifies:", qualifies(scores["integrated"], scores["strict"]))
    print("Revised qualifies:", qualifies(scores["revised"], scores["strict"])
          and scores["revised"]["robust"] == 2)
