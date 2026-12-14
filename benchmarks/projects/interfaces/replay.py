"""Rescore the interface comparison without making model calls."""
import ast
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from architecture import replay as prior
from ownership.replay import limit_edits, renamed
from score import run, write_sources
from small.replay import suite

GUIDES = ("architecture", "intent")
TASKS = (*prior.CLIENTS, "roster")
CASE = HERE / "roster"


def roster_boundaries(sources):
    reverse, private = set(), set()
    for path, source in sources.items():
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                reverse.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                reverse.add(node.module)
                if node.module == "roster":
                    private.update(a.name for a in node.names if a.name.startswith("_"))
            elif (isinstance(node, ast.Attribute) and path != "roster.py"
                  and node.attr.startswith("_") and not node.attr.endswith("__")
                  and not (isinstance(node.value, ast.Name) and node.value.id == "self")):
                private.add(path + ":" + node.attr)
    return sorted(reverse & {"desk", "invitations"}), sorted(private)


def capacity_edit(folder, sources):
    write_sources(folder, {"_change.py": (CASE / "probe.py").read_text()})

    def works():
        return run(folder, ["python3", "-B", "_change.py"])[0] == 0

    if works():
        raise ValueError("Unchanged capacity passed")
    for path, source in sources.items():
        if path in ("desk.py", "invitations.py"):
            continue
        for line, changed in limit_edits(source, 12, 3):
            write_sources(folder, {path: changed})
            success = works()
            write_sources(folder, {path: source})
            if success:
                return f"{path}:{line}"
    return None


def roster(files):
    sources = prior.production(files)
    original = {p.name: p.read_text() for p in (CASE / "base").glob("*.py")}
    outcome = dict(passed=False, lines=prior.churn(prior.production(original), sources))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        outcome["local"] = suite(folder)[0]
        write_sources(folder, {"test_roster.py": original["test_roster.py"],
                               "_hidden.py": (CASE / "checks.py").read_text()})
        outcome["original"] = suite(folder, "test_roster")[0]
        outcome["hidden"] = suite(folder, "_hidden")[0]
        if not all(outcome[k] for k in ("local", "original", "hidden")):
            return outcome
        outcome["passed"] = True
        outcome["reverse"], outcome["private"] = roster_boundaries(sources)
        source = sources["roster.py"]
        write_sources(folder, {"roster.py": renamed(source, "Roster", "_names")})
        ok = suite(folder, "test_roster", "_hidden")[0]
        write_sources(folder, {"roster.py": source})
        outcome["leaks"] = [] if ok else ["_names"]
        outcome["probe"] = []
        outcome["edit"] = capacity_edit(folder, sources)
        outcome["owner_edit"] = bool(outcome["edit"])
    return outcome


def target(counts):
    return sum(counts[k] for k in ("names", "calls", "encapsulation"))


def qualifies(candidate, control):
    return (candidate["passed"] >= control["passed"]
            and candidate["roster"] >= control["roster"]
            and target(candidate) > target(control)
            and candidate["score"] > control["score"])


def replay():
    rows = list(map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()))
    marks = json.loads((HERE / "review.json").read_text())
    matrix = {(g, t, n) for g in GUIDES for t in TASKS for n in (1, 2)}
    if (len(rows) != len(matrix) or len(marks) != len(rows)
            or set(marks) != {r["id"] for r in rows}
            or matrix != {(r["guide"], r["task"], r["trial"]) for r in rows}):
        raise ValueError("Incomplete matrix or reviews")
    totals = {g: dict(passed=0, roster=0, score=0, lines=0, output=0, uncached=0,
                      **dict.fromkeys(prior.MARKS, 0)) for g in GUIDES}
    for row in rows:
        key, task, guide = row["id"], row["task"], row["guide"]
        manual, reason = marks[key]
        if len(manual) != 3 or set(manual) - set("01") or not reason:
            raise ValueError(key)
        check = roster(row["files"]) if task == "roster" else prior.assess(task, row["files"])
        points = prior.points(check, manual)
        score = 4 * check["passed"] + sum(points.values())
        print(key, guide, task, row["trial"], score, check, flush=True)
        counts = totals[guide]
        for k, v in points.items():
            counts[k] += v
        counts["passed"] += check["passed"]
        counts["roster"] += task == "roster" and check["passed"]
        counts["score"] += score
        counts["lines"] += check["lines"]
        usage = row["usage"]
        counts["output"] += usage["output_tokens"]
        counts["uncached"] += usage["input_tokens"] - usage["cached_input_tokens"]
    for guide, counts in totals.items():
        print("TOTAL", guide, counts)
    print("Intent qualifies", qualifies(totals["intent"], totals["architecture"]))


if __name__ == "__main__":
    replay()
