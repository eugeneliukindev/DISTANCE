"""Recheck API exercises offline. Subjective marks come from review.json."""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from transfer import evaluate
from ownership.replay import renamed, limit_edits
from score import run, write_sources
from small.replay import suite

FIELDS = {"mixer": ("_level",), "board": ("_cards",), "clip": ("_duration_ms", "_position_ms")}
GUIDES = ("local", "design")
MARKS = ("names", "calls", "abstraction", "encapsulation")


def step_changes(folder, source):
    write_sources(folder, {"_step.py": (HERE / "mixer/probe.py").read_text(),
                           "mixer.py": source})
    check = ["python3", "-B", "_step.py"]
    if run(folder, check)[0] == 0:
        raise ValueError("Unchanged step already passed")
    for _, edited in limit_edits(source, 3, 5):
        write_sources(folder, {"mixer.py": edited})
        if run(folder, check)[0] == 0:
            return True
    return False


def exercise(task, files):
    if task not in FIELDS:
        result = evaluate.assess(task, files)
        extra = evaluate.public_probe(task, files) if result["passed"] else []
        robust = result["architecture"] and not extra
        return dict(passed=result["passed"], robust=robust, extra=extra, detail=result)
    case = HERE / task
    owner = task + ".py"
    starter = "test_" + task + ".py"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        local = suite(folder)[0]
        write_sources(folder, {starter: (case / "base" / starter).read_text(),
                               "_hidden.py": (case / "checks.py").read_text()})
        original = suite(folder, starter)[0]
        checks = suite(folder, "_hidden")[0]
        failed = []
        if checks and original and local:
            for field in FIELDS[task]:
                if field not in files[owner]:
                    raise RuntimeError("Inspect changed field before probing")
                edited = renamed(files[owner], task.title(), field)
                write_sources(folder, {owner: edited})
                if not suite(folder, starter, "_hidden")[0]:
                    failed.append(field)
        passed = local and original and checks
        step = step_changes(folder, files[owner]) if passed and task == "mixer" else None
        return dict(passed=passed, local=local, original=original,
                    hidden=checks, leaked=failed, step=step)


def summarize(rows, reviews):
    totals = {guide: dict(passed=0, robust=0, api=0, **dict.fromkeys(MARKS, 0),
                          output=0, uncached=0) for guide in {row["guide"] for row in rows}}
    seen = set()
    for row in rows:
        key, task, guide = row["id"], row["task"], row["guide"]
        check = exercise(task, row["files"])
        print(key, task, check, flush=True)
        counters = totals[guide]
        counters["passed"] += check["passed"]
        counters["robust"] += check.get("robust", False)
        if task in FIELDS:
            seen.add(key)
            marks, note = reviews[key]
            if len(marks) != 4 or set(marks) - set("01") or not note:
                raise ValueError(key)
            if marks[2] == "1" and check["step"] is False:
                raise ValueError("Step change failed " + key)
            if marks[3] == "1" and check["leaked"]:
                raise ValueError("Rename failed " + key)
            if check["passed"]:
                for metric, bit in zip(MARKS, marks):
                    counters[metric] += int(bit)
                    counters["api"] += int(bit)
        usage = row["usage"]
        counters["output"] += usage["output_tokens"]
        counters["uncached"] += usage["input_tokens"] - usage["cached_input_tokens"]
    if seen != set(reviews):
        raise ValueError("Review mismatch")
    return totals


def qualifies(candidate, control):
    return candidate["api"] > control["api"] and all(
        candidate[k] >= control[k] for k in ("names", "encapsulation", "passed", "robust")
    )


def load_trials(source, expected):
    rows = list(map(json.loads, (HERE / source).read_text().splitlines()))
    if (len({r["id"] for r in rows}) != len(rows) or len(rows) != len(expected)
            or {(r["guide"], r["task"], r["trial"]) for r in rows} != expected):
        raise ValueError("Incomplete matrix")
    return rows


def add(first, second):
    return {key: value + second[key] for key, value in first.items()}


def groups(rows, reviews):
    results = []
    for mixer in (False, True):
        group = [r for r in rows if (r["task"] == "mixer") == mixer]
        labels = {r["id"] for r in group if r["task"] in FIELDS}
        results.append(summarize(group, {k: reviews[k] for k in labels}))
    return results


if __name__ == "__main__":
    tasks = ("board", "clip", "bag", "cues")
    first = {(g, t, n) for g in GUIDES for t in tasks for n in (1, 2)}
    rows = load_trials("runs.jsonl", first)
    totals = summarize(rows, json.loads((HERE / "review.json").read_text()))
    print("First", totals)
    print("Design qualifies", qualifies(totals["design"], totals["local"]))
    for guide, stem in (("calls", "more"), ("core", "core")):
        trials = {(guide, t, n) for t in (*tasks, "mixer") for n in (1, 2)}
        if guide == "calls":
            trials.update(("local", "mixer", n) for n in (1, 2))
        rows = load_trials(stem + ".jsonl", trials)
        reviews = json.loads((HERE / (stem + "-review.json")).read_text())
        repeat, mixer = groups(rows, reviews)
        if guide == "calls":
            baseline = mixer["local"]
            control = add(totals["local"], baseline)
            print("Local mixer", baseline)
            print("Local combined", control)
        trial = add(repeat[guide], mixer[guide])
        print(guide, "mixer", mixer[guide])
        print(guide, "combined", trial)
        print(guide, "qualifies", qualifies(trial, control)
              and repeat[guide]["passed"] >= totals["local"]["passed"]
              and mixer[guide]["passed"] == 2
              and mixer[guide]["api"] >= baseline["api"])
