"""Rescore saved solutions offline using the project sandbox."""
import ast
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from comparison import replay as previous
from ownership.replay import limit_edits, renamed
from score import run, write_sources
from small.replay import suite

TASKS = ("bag", "cues", "rate", "noop")
GUIDES = ("strict", "local", "skill", "hybrid")
MODULES = {
    "bag": ("bag", ("receiving", "counter")),
    "cues": ("show", ("playlist",)),
    "rate": ("fare", ("tickets",)),
}


def base(task):
    if task in ("bag", "noop"):
        return previous.base(task)
    return {p.name: p.read_text() for p in (HERE / task / "base").glob("*.py")}


def dependencies(task, files):
    owner, callers = MODULES[task]
    imports = set()
    for node in ast.walk(ast.parse(files[owner + ".py"])):
        if isinstance(node, ast.Import):
            imports.update(name.name for name in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.add(node.module)
    bad = sorted(imports.intersection(callers))
    for caller in callers:
        for node in ast.walk(ast.parse(files[caller + ".py"])):
            if (isinstance(node, ast.Attribute) and node.attr.startswith("_")
                    and not (isinstance(node.value, ast.Name) and node.value.id == "self")):
                bad.append(f"{caller}.{node.attr}")
    return bad


def change_rule(task, files, folder):
    name, old, new = ("show.py", 90, 40) if task == "cues" else ("fare.py", 750, 510)
    probe = (HERE / task / "probe.py").read_text()
    write_sources(folder, {"_probe.py": probe})
    def works():
        return run(folder, ["python3", "-B", "_probe.py"])[0] == 0
    if works():
        raise ValueError("Probe accepts unchanged rule")
    for _, source in limit_edits(files[name], old, new):
        write_sources(folder, {name: source})
        if works():
            return True
    return False


def assess(task, files):
    if task == "bag":
        result = previous.evaluate(task, files)
        bad = dependencies(task, files) if result["passed"] else []
        return dict(passed=result["passed"], architecture=result["robust"] and not bad,
                    dependencies=bad, caught=result["caught"], details=result["checks"])
    src = base(task)
    case = HERE / task
    answer = dict(passed=False, architecture=False, caught=False)
    if task == "noop":
        answer["unchanged"] = files == src
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        if not suite(folder)[0]:
            return answer
        starter = next(k for k in src if k.startswith("test_"))
        write_sources(folder, {starter: src[starter], "_hidden.py": (case / "checks.py").read_text()})
        if not suite(folder, starter)[0] or not suite(folder, "_hidden")[0]:
            return answer
        answer["passed"] = True
        if task == "noop":
            return answer
        answer["dependencies"] = dependencies(task, files)
        if task == "cues":
            source = renamed(files["show.py"], "Show", "_cues")
            write_sources(folder, {"show.py": source})
            answer["rename"] = suite(folder, "_hidden")[0]
            write_sources(folder, {"show.py": files["show.py"]})
        answer["rule"] = change_rule(task, files, folder)
        answer["architecture"] = (answer["rule"] and answer.get("rename", True)
                                  and not answer["dependencies"])
        module = MODULES[task][1][0] + ".py"
        write_sources(folder, files)
        write_sources(folder, {module: files[module] + "\n" + (case / "mutation").read_text()})
        answer["caught"] = not suite(folder)[0]
        write_sources(folder, {starter: src[starter]})
        if not suite(folder, starter)[0] or suite(folder, "_hidden")[0]:
            raise RuntimeError("Invalid fault injection")
    return answer


def qualifies(a, b):
    for task in TASKS:
        if a[task]["passed"] < b[task]["passed"] or a[task]["architecture"] < b[task]["architecture"]:
            return False
    if a["noop"]["unchanged"] < b["noop"]["unchanged"]:
        return False
    def gain(metric):
        return sum(a[t][metric] - b[t][metric] for t in TASKS)
    fresh = any(a[t][k] > b[t][k] for t in ("cues", "rate") for k in ("architecture", "caught"))
    return gain("caught") >= 0 and (gain("architecture") > 0 or gain("caught") > 0) and fresh


def public_probe(task, files):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        write_sources(folder, {"_public.py": (HERE / "public.py").read_text()})
        status, out = run(folder, ["python3", "-B", "_public.py", task])
        if status:
            raise RuntimeError(out)
        return out.splitlines()


def summarize(rows):
    results = {}
    seen = set()
    for row in rows:
        guide, task, rep = row["guide"], row["task"], row["rep"]
        key = (guide, task, rep)
        if key in seen:
            raise ValueError(f"Duplicate {key}")
        seen.add(key)
        outcome = assess(task, row["files"])
        if task in ("bag", "cues") and outcome["passed"]:
            outcome["extra_public_probe"] = public_probe(task, row["files"])
        print(guide, task, rep, outcome, flush=True)
        guide_scores = results.setdefault(guide, {})
        score = guide_scores.setdefault(task, {})
        for k in ("passed", "architecture", "caught", "unchanged"):
            score[k] = score.get(k, 0) + int(outcome.get(k, False))
        usage = row["usage"]
        for k, value in (("read", row["read"]), ("commands", row["commands"]),
                         ("output", usage["output_tokens"]),
                         ("uncached", usage["input_tokens"] - usage["cached_input_tokens"])):
            score[k] = score.get(k, 0) + value
    expected = {(g, t, i) for g in GUIDES for t in TASKS for i in (1, 2)}
    expected.update(("explicit", t, 1) for t in ("bag", "cues"))
    if seen != expected:
        raise ValueError(f"Unexpected or missing trials {seen ^ expected}")
    return results


if __name__ == "__main__":
    scores = summarize(map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()))
    for guide, tasks in scores.items():
        first = next(iter(tasks.values()))
        totals = {k: sum(row[k] for row in tasks.values()) for k in first}
        print("TOTAL", guide, totals)
    print("Local qualifies", qualifies(scores["local"], scores["strict"]))
