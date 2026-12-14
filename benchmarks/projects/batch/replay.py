"""Recheck the Strict comparison with the same sandbox and owner mutations."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from ownership.replay import CASES, evaluate_case

SPECS = {
    **CASES,
    "bag": ("bag.py", "Bag", "_counts", 30, 17),
    "gallery": ("gallery.py", "Gallery", "_titles", 48, 12),
}
FIRST = ("press", "tracks", "bag")
ROUTES = {"press": ["append_csv", "append_json"], "tracks": ["insert"],
          "bag": ["delivery", "scan"], "gallery": ["apply"]}


def case_dir(project):
    return HERE.parent / "ownership" / project if project in CASES else HERE / project


def evaluate(project, files):
    try:
        return evaluate_case(case_dir(project), SPECS[project], files)
    except RuntimeError as error:
        # A submission can omit a required module entirely.
        if "Failed to import test module: _checks" not in str(error):
            raise
        return {"unavailable": "External tests could not import the submitted API"}


def robust(project, tests):
    return "edits" in tests and not tests["rename_failures"] and any(
        len(edit["routes"]) == 3 and edit["atomic"] == ROUTES[project]
        for edit in tests["edits"]
    )


def scores(rows, guide, projects):
    result = {}
    for project in projects:
        trials = [rows[guide, project, n]["tests"] for n in (1, 2)]
        full = sum("edits" in t for t in trials)
        passed = sum(robust(project, t) for t in trials)
        result[project] = (full, passed)
    return result


def compare(rows, incumbent, challenger, projects, holdout):
    old = scores(rows, incumbent, projects)
    new = scores(rows, challenger, projects)
    print(incumbent, old, challenger, new)
    keep_behavior = all(new[p][0] >= old[p][0] for p in projects)
    improve = sum(new[p][1] - old[p][1] for p in FIRST) > 0
    holdout_win = new[holdout][1] > old[holdout][1]
    if holdout == "gallery":
        holdout_win &= new[holdout][1] == 2
    if keep_behavior and improve and holdout_win:
        return challenger
    return incumbent


def replay():
    rows = {}
    for line in (HERE / "runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = row["guide"], row["project"], row["trial"]
        if key in rows or row["project"] not in SPECS:
            raise ValueError(key)
        actual = evaluate(row["project"], row["files"])
        if actual != row["tests"]:
            raise ValueError((key, actual))
        rows[key] = row
        print(*key, robust(row["project"], actual), actual)
    if len(rows) != 22:
        raise ValueError("Expected 22 trials")
    incumbent = compare(rows, "strict", "staged", FIRST, "bag")
    print("Selected", compare(rows, incumbent, "shared", SPECS, "gallery"))


if __name__ == "__main__":
    replay()
