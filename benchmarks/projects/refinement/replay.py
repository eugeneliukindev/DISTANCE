"""Rescore the saved trials under Linux with bubblewrap."""
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from architecture import replay as design
from interfaces.replay import roster
from ownership.replay import limit_edits, renamed
from score import run, write_sources
from small.replay import suite

CASES = {
    "history": ({"editor", "reader"}, "_entries", 20, 3),
    "labels": ({"menu", "preview"}, "_titles", 24, 5),
}
GUIDES = ("current", "owner", "depth", "both")


def owner_edit(folder, task, sources):
    clients, _, old, new = CASES[task]
    write_sources(folder, {"_change.py": (HERE / task / "probe.py").read_text()})

    def works():
        return run(folder, ["python3", "-B", "_change.py"])[0] == 0

    if works():
        raise ValueError("Unmodified default passed the change probe")
    for path, source in sources.items():
        if Path(path).stem in clients:
            continue
        for line, changed in limit_edits(source, old, new):
            write_sources(folder, {path: changed})
            success = works()
            write_sources(folder, {path: source})
            if success:
                return f"{path}:{line}"
    return None


def assess(task, files):
    if task == "roster":
        return roster(files)
    if task not in CASES:
        return design.assess(task, files)
    clients, field, _, _ = CASES[task]
    case = HERE / task
    base = {p.name: p.read_text() for p in (case / "base").glob("*.py")}
    sources = design.production(files)
    result = dict(passed=False, lines=design.churn(base, sources))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        result["local"] = suite(folder)[0] if len(files) > len(sources) else None
        write_sources(folder, {"_hidden.py": (case / "checks.py").read_text()})
        result["hidden"] = suite(folder, "_hidden")[0]
        if result["local"] is False or not result["hidden"]:
            return result
        result["passed"] = True
        design.CLIENTS[task] = clients
        result["reverse"], result["private"] = design.boundaries(task, sources)
        path = task + ".py"
        write_sources(folder, {path: renamed(sources[path], task.title(), field)})
        result["leaks"] = [] if suite(folder, "_hidden")[0] else [field]
        write_sources(folder, {path: sources[path]})
        result["probe"] = []
        result["edit"] = owner_edit(folder, task, sources)
        result["owner_edit"] = bool(result["edit"])
        return result


def score(stage, guides, tasks, trials):
    rows = list(map(json.loads, (HERE / stage / "runs.jsonl").read_text().splitlines()))
    marks = json.loads((HERE / stage / "review.json").read_text())
    matrix = {(g, t, n) for g in guides for t in tasks for n in range(1, trials+1)}
    if (len(rows) != len(matrix) or len(marks) != len(rows)
            or set(marks) != {r["id"] for r in rows}
            or matrix != {(r["guide"], r["task"], r["trial"]) for r in rows}):
        raise ValueError("Incomplete matrix or reviews")
    totals = {g: dict(passed=0, score=0, output=0, **dict.fromkeys(design.MARKS, 0))
              for g in guides}
    for row in rows:
        key, task, guide = row["id"], row["task"], row["guide"]
        manual, reason = marks[key]
        if len(manual) != 3 or set(manual) - set("01") or not reason:
            raise ValueError(key)
        check = assess(task, row["files"])
        points = design.points(check, manual)
        value = 4 * check["passed"] + sum(points.values())
        print(key, guide, task, row["trial"], value, check, flush=True)
        counts = totals[guide]
        for k, v in points.items():
            counts[k] += v
        counts["passed"] += check["passed"]
        counts["score"] += value
        counts["output"] += row["usage"]["output_tokens"]
    for guide, counts in totals.items():
        print(stage, guide, counts)
    return totals


def select(results):
    def rank(g):
        return (*(results[g][k] for k in ("score", "locality", "calls")),
                -len((HERE / "guides" / (g + ".md")).read_bytes()))
    return max(GUIDES[1:], key=rank)


def qualifies(results, guide):
    candidate, base = results[guide], results["current"]
    return (candidate["score"] > base["score"] and candidate["passed"] >= base["passed"]
            and candidate["locality"] >= base["locality"])


if __name__ == "__main__":
    first = score("screen", GUIDES, ("clip", "parcel", "mixer", "bag", "roster"), 1)
    best = select(first)
    print("Selected", best)
    if "--screen-only" not in sys.argv:
        second = score("validation", ("current", best), CASES, 2)
        print("Adopt", all(qualifies(stage, best) for stage in (first, second)))
