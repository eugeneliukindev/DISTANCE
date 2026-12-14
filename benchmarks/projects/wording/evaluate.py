"""Rescore recorded edits and sequential changes. No model calls."""
import ast
from collections import Counter
import json
import sys

from generate import EDITS, HERE, guide

sys.path.insert(0, str(HERE.parent))
from architecture import replay as design
from evolution import replay as evolution
from score import write_sources

TASKS = ("mixer", "bag", "parcel")


def load(name, matrix):
    rows = list(map(json.loads, (HERE / name).read_text().splitlines()))
    index = {(r["guide"], r["task"], r["trial"], r["step"]): r for r in rows}
    if set(matrix) != set(index) or len(index) != len(rows):
        raise ValueError(f"Incomplete or duplicate runs in {name}")
    return index


def candidates(totals):
    def rank(name):
        c = totals[name]
        return c["score"], c["locality"], c["composition"], -c["lines"]

    def qualifies(name):
        c, base = totals[name], totals["base"]
        return (2*c["score"] > base["score"] and c["passed"] >= 2
                and all(2*c[k] >= base[k] for k in ("passed", "locality")))

    ordered = sorted(EDITS, key=rank, reverse=True)
    return [k for k in ordered if qualifies(k)][:3] or ordered[:1]


def diagnostics(files, original):
    def tests(snapshot):
        return {(name, node.name) for name, text in snapshot.items()
                if name not in design.production(snapshot)
                for node in ast.walk(ast.parse(text))
                if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")}

    def forwarders(snapshot):
        pairs = set()
        for name, source in design.production(snapshot).items():
            for node in ast.walk(ast.parse(source)):
                if not isinstance(node, ast.FunctionDef) or len(node.body) != 1:
                    continue
                stmt = node.body[0]
                if not isinstance(stmt, (ast.Return, ast.Expr)):
                    continue
                call = stmt.value
                if not isinstance(call, ast.Call) or call.keywords or not call.args:
                    continue
                args = [a.arg for a in node.args.args if a.arg != "self"]
                if all(isinstance(a, ast.Name) for a in call.args) and args == [a.id for a in call.args]:
                    pairs.add((name, node.name))
        return pairs

    return dict(tests=len(tests(files) - tests(original)),
                forwards=len(forwarders(files) - forwarders(original)))


def discoverable(files):
    # unittest skips nested tests without a package marker in this environment.
    if any(p.startswith("tests/test") for p in files) and "tests/__init__.py" not in files:
        return {**files, "tests/__init__.py": ""}
    return files


def screen():
    keys = [(g, t, n, 1) for g in ("base", *EDITS) for t in TASKS
            for n in ((1, 2) if g == "base" else (1,))]
    rows = load("screen.jsonl", keys)
    reviews = json.loads((HERE / "review.json").read_text())
    if set(reviews) != {r["id"] for r in rows.values()} or len(reviews) != len(rows):
        raise ValueError("Missing or repeated review")
    totals = {g: Counter() for g in ("base", *EDITS)}
    for key in keys:
        g, task, trial, _ = key
        r = rows[key]
        marks, reason = reviews[r["id"]]
        if len(marks) != 3 or set(marks) - set("01") or not reason:
            raise ValueError(r["id"])
        result = design.assess(task, discoverable(r["files"]))
        points = design.points(result, marks)
        score = 4 * result["passed"] + sum(points.values())
        original = evolution.sources(design.DIRECTORIES[task] / "base")
        extra = diagnostics(r["files"], original)
        totals[g].update(points)
        totals[g].update(extra)
        totals[g].update(score=score, passed=result["passed"], lines=result["lines"],
                         unchanged=not result["lines"], tokens=r["usage"]["output_tokens"])
        print(r["id"], g, task, trial, score, result, extra, flush=True)
    for name, counts in totals.items():
        print("SCREEN", name, dict(counts))
    best = candidates(totals)
    print("Finalist", *best)
    return best


def adopt(totals):
    base, finalist = totals["base"], totals["finalist"]
    return (evolution.adopt({"current": base, "both": finalist})
            and finalist["checks"] >= base["checks"]
            and finalist["both_limits"] >= base["both_limits"])


def validate():
    import tempfile
    from pathlib import Path

    keys = [(g, t, n, s) for g in ("base", "finalist") for t in evolution.CASES
            for n in (1, 2) for s in (1, 2)]
    rows = load("validation.jsonl", keys)
    totals = {g: Counter() for g in ("base", "finalist")}
    for key in keys:
        g, task, trial, step = key
        r = rows[key]
        files = r["files"]
        outcome = evolution.assess(task, step, files)
        counts = totals[g]
        if step == 1:
            previous = evolution.sources(evolution.CASES[task][0])
        else:
            counts.update(sequences=first["clean"] and outcome["clean"], final=outcome["clean"],
                          lost=len(set(first["passed"]) - set(outcome["passed"])))
            if task == "desk":
                with tempfile.TemporaryDirectory() as tmp:
                    folder = Path(tmp)
                    write_sources(folder, files)
                    low = evolution.check_limit(folder, files, step)
                    high = evolution.check_limit(folder, files, step, higher=True)
                outcome["limits"] = (low, high)
                counts.update(both_limits=bool(low and low == high))
        lines = design.churn(design.production(previous), design.production(files))
        counts.update(checks=len(outcome["passed"]), clean=outcome["clean"],
                      edits=bool(outcome.get("edit")), lines=lines, unchanged=not lines,
                      tokens=r["usage"]["output_tokens"])
        print(*key, len(outcome["passed"]), {k:v for k,v in outcome.items() if k != "passed"})
        if step == 1:
            first, previous = outcome, files
    for g, counts in totals.items():
        print("VALIDATION", g, dict(counts))
    print("Adopt", adopt(totals))


if __name__ == "__main__":
    best = screen()
    if "--screen-only" not in sys.argv:
        if guide(best) != (HERE / "finalist.md").read_text():
            raise ValueError("Finalist differs from the selected wording")
        validate()
