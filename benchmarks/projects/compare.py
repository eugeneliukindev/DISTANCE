"""Replay the follow-up comparison with the same sandbox as score.py."""
import difflib
import json
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

from mutations import BOARD, TILES
from score import ROOT, run, score, write_sources

EXT = ROOT / "extensions"


def starting_files(project):
    guide = {"tiles": "none", "board": "strict"}[project]
    for line in (ROOT / "runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        if (row["project"], row["guide"], row["step"]) == (project, guide, 2):
            return row["files"]
    raise ValueError(f"No seed for {project}")


def production_churn(before, after):
    changes = 0
    for name in before.keys() | after.keys():
        if "test" in name:
            continue
        diff = difflib.unified_diff(before.get(name, "").splitlines(),
                                    after.get(name, "").splitlines(), n=0)
        changes += sum(line.startswith(("+", "-")) for line in list(diff)[2:])
    return changes


def detected_faults(folder, python):
    entry = folder / ("tiles/__init__.py" if python else "index.js")
    original = entry.read_text()
    suite = ["python3", "-B", "-m", "unittest"] if python else ["node", "--test"]
    detected = []
    for fault, patch in (TILES if python else BOARD).items():
        entry.write_text(original + "\n" + patch + "\n")
        code, output = run(folder, suite)
        failure = r"FAILED \(" if python else r"fail [1-9]"
        if code == 1 and re.search(failure, output):
            detected.append(fault)
        elif code:
            raise RuntimeError(output)
    entry.write_text(original)
    return detected


def check_extension(project, files):
    previous = score(project, 2, files)
    seed = starting_files(project)
    python = project == "tiles"
    original = "test_tiles.py" if python else "board.test.js"
    extra = "extension.py" if python else "extension.js"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        detected = detected_faults(folder, python) if previous["own_suite"] else None
        (folder / original).write_text(seed[original])
        shutil.copy(EXT / extra, folder)
        if python:
            suite = ["python3", "-B", "-m", "unittest", "-v"]
            pattern = r"^(test_\w+) \(.*?\) \.\.\. (ok|FAIL|ERROR)$"
        else:
            suite = ["node", "--test", "--test-reporter=tap"]
            pattern = r"^(not ok|ok) \d+ - (.+)$"

        def failures(name, count):
            code, output = run(folder, suite + [name])
            results = re.findall(pattern, output, re.M)
            failed = [a if python else b for a, b in results if (b if python else a) != "ok"]
            if len(results) != count or code != int(bool(failed)):
                raise RuntimeError(output)
            return failed

        regression = failures(original, 7 if python else 10)
        extensions = failures(extra, 16)
        if python:
            shutil.copy(EXT / "lifetime.py", folder)
            lifetime = not failures("lifetime.py", 1)

    return {
        "seed_failures": regression,
        "prior_failures": previous["failures"],
        "prior_probe_passes": previous["extra_passes"],
        "new_failures": extensions,
        "own_suite": previous["own_suite"],
        "churn": production_churn(seed, files),
        "detected_faults": detected,
        "lifetime_probe": lifetime if python else None,
    }


def summarize(rows):
    totals = Counter()
    for row in rows:
        result = row["score"]
        new = len(result["new_failures"])
        regressions = (len(result["seed_failures"]) + len(result["prior_failures"])
                       + 2 - result["prior_probe_passes"])
        totals["clean"] += new + regressions == 0
        totals["new_passes"] += 16 - new
        totals["regressions"] += regressions
        totals["churn"] += result["churn"]
        totals["own_suite"] += result["own_suite"]
        totals["faults_detected"] += len(result["detected_faults"] or [])
        totals.update(row["usage"])
    totals["uncached"] = totals["input_tokens"] - totals["cached_input_tokens"]
    return dict(totals)


def replay():
    comparisons = {}
    calibration = {}
    lines = (EXT / "runs.jsonl").read_text().splitlines()
    if len(lines) != 16:
        raise ValueError("Expected 12 comparison runs and 4 calibration steps")
    for line in lines:
        row = json.loads(line)
        project, guide = row["project"], row["guide"]
        if row["stage"] == "calibration":
            result = score(project, row["step"], row["files"])
            calibration[project, row["step"]] = row
        elif row["stage"] == "comparison":
            result = check_extension(project, row["files"])
            comparisons[guide, project, row["trial"]] = row
        else:
            raise ValueError(row["stage"])
        print(row["stage"], project, guide, row["trial"], row["step"], result)
        if result != row["score"]:
            raise RuntimeError("Result differs from recorded score")

    guides = ("contract", "paired", "strict")
    cases = [(p, n) for p in ("tiles", "board") for n in (1, 2)]
    if set(calibration) != set(cases) or set(comparisons) != {
        (g, p, n) for g in guides for p, n in cases
    }:
        raise ValueError("Missing or unexpected runs")
    for guide in guides:
        print(guide, summarize(comparisons[guide, p, n] for p, n in cases))


if __name__ == "__main__":
    replay()
