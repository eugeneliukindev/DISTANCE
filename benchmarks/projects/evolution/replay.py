"""Replay saved Python changes without model calls."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROJECTS = HERE.parent
sys.path.insert(0, str(PROJECTS))
from architecture.replay import production, churn
from ownership.replay import limit_edits, renamed
from score import run, write_sources

GUIDES = ("current", "both", "matt")
CASES = {
    "tiles": (PROJECTS / "cases/tiles/base", PROJECTS / "checks/tiles", "test_tiles", 14, 20),
    "desk": (HERE / "desk/base", HERE / "desk", "test_studio", 10, 16),
}


def sources(base):
    return {str(p.relative_to(base)): p.read_text() for p in base.rglob("*.py")}


def tests(folder, *names):
    status, log = run(folder, ["python3", "-B", "-m", "unittest", "-v", *names])
    if status not in (0, 1) or "Ran " not in log:
        raise RuntimeError(log)
    return status, log


def check_limit(folder, files, step, higher=False):
    script = "gap_probe.py" if step == 2 else "probe.py"
    base = "probe.py"
    if higher:
        base = "raise_limit.py"
        script = "raise_gap.py" if step == 2 else base
    write_sources(folder, {n: (HERE / "desk" / n).read_text() for n in {base, script}})

    def works():
        return run(folder, ["python3", "-B", script])[0] == 0

    if works():
        raise ValueError("The changed limit already passes")
    for path, source in production(files).items():
        if path in {"archive.py", "editor.py", "reader.py", "report.py", "studio.py"}:
            continue
        for line, changed in limit_edits(source, 900, 1000 if higher else 200):
            write_sources(folder, {path: changed})
            success = works()
            write_sources(folder, {path: source})
            if success:
                return f"{path}:{line}"
    return None


def assess(task, step, files):
    base, checks, starter, first, final = CASES[task]
    names = [starter, "first"] + (["second"] if step == 2 else [])
    expected = first if step == 1 else final
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        code, log = tests(folder)
        local = code == 0 and "Ran 0 tests" not in log
        write_sources(folder, {starter+".py": (base / (starter+".py")).read_text()})
        write_sources(folder, {n+".py": (checks / (n+".py")).read_text() for n in names[1:]})
        status, log = tests(folder, *names)
        # Subtest failures leave the parent line without an outcome.
        names_run = re.findall(r"^test_\w+ \(([a-zA-Z0-9_.]*)", log, re.M)
        if len(names_run) != expected or len(set(names_run)) != expected:
            raise RuntimeError(log)
        passed = sorted(re.findall(r"^test_\w+ \(([a-zA-Z0-9_.]*).*?\) \.\.\. ok$", log, re.M))
        if status != int(len(passed) < expected):
            raise RuntimeError(log)
        out = dict(clean=local and status == 0, local=local, passed=passed, total=expected,
                   failed=sorted(set(names_run) - set(passed)))
        if task == "tiles" and step == 2:
            write_sources(folder, {"probe.py": (checks / "probe.py").read_text()})
            out["extra"] = tests(folder, "probe")[1].count(" ... ok")
        if task == "desk" and status == 0:
            source = files["show.py"]
            write_sources(folder, {"show.py": renamed(source, "Show", "_segments")})
            out["rename"] = tests(folder, *names)[0] == 0
            write_sources(folder, {"show.py": source})
            out["edit"] = check_limit(folder, files, step)
        return out


def rank(c):
    return c["sequences"], c["final"], c["checks"]


def adopt(results):
    new, old = results["both"], results["current"]
    return (new["sequences"] > old["sequences"] and new["final"] >= old["final"]
            and new["lost"] <= old["lost"] and new["edits"] >= old["edits"])


def replay():
    rows = list(map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()))
    index = {(r["guide"], r["task"], r["trial"], r["step"]): r for r in rows}
    keys = [(g, t, n, s) for g in GUIDES for t in CASES for n in (1, 2) for s in (1, 2)]
    if len(keys) != len(rows) or set(index) != set(keys):
        raise ValueError("Incomplete or duplicate trials")
    results = {g: Counter() for g in GUIDES}
    for key in keys:
        guide, task, trial, step = key
        row = index[key]
        files = row["files"]
        if step == 1:
            previous = sources(CASES[task][0])
        outcome = assess(task, step, files)
        lines = churn(production(previous), production(files))
        lost = sorted(set(before["passed"]) - set(outcome["passed"])) if step == 2 else []
        counts = results[guide]
        counts.update(checks=len(outcome["passed"]), lines=lines, output=row["usage"]["output_tokens"],
                      unchanged=not lines, lost=len(lost), edits=bool(outcome.get("edit")),
                      renamed=bool(outcome.get("rename")), extra=outcome.get("extra", 0),
                      local=outcome["local"], clean=outcome["clean"])
        if step == 2:
            counts.update(final=outcome["clean"], sequences=before["clean"] and outcome["clean"])
        print(*key, len(outcome["passed"]), "lines", lines, "lost", lost,
              {k:v for k,v in outcome.items() if k != "passed"}, flush=True)
        previous, before = files, outcome
    for guide in sorted(results, key=lambda g: rank(results[g]), reverse=True):
        print("TOTAL", guide, dict(results[guide]))
    print("Adopt", adopt(results))


if __name__ == "__main__":
    replay()
