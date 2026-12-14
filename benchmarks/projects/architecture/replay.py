"""Offline evaluation of the four guides. Run with Python -B and bubblewrap."""
import ast
import difflib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS = HERE.parent
sys.path.insert(0, str(PROJECTS))
from ownership.replay import limit_edits, renamed
from score import run, write_sources
from transfer.evaluate import public_probe
from small.replay import suite

CLIENTS = {"parcel": {"checkout", "manifest"}, "clip": {"player", "remote"},
           "mixer": {"panel", "dial"}, "bag": {"counter", "receiving"}}
DIRECTORIES = {"parcel": HERE / "parcel", "bag": PROJECTS / "batch/bag",
               "clip": PROJECTS / "design/clip", "mixer": PROJECTS / "design/mixer"}
FIELDS = {"clip": ("_duration_ms", "_position_ms"), "mixer": ("_level",), "bag": ("_counts",)}
GUIDES = ("none", "pony", "local", "architecture")
MARKS = ("names", "calls", "composition", "direction", "encapsulation", "locality")


def production(files):
    return {p: text for p, text in files.items()
            if not Path(p).name.startswith("test") and "tests" not in Path(p).parts}


def churn(original, files):
    count = 0
    for name in original.keys() | files.keys():
        a = original.get(name, "").splitlines()
        b = files.get(name, "").splitlines()
        for op, i, j, k, end in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op != "equal":
                count += j - i + end - k
    return count


def boundaries(task, sources):
    clients = CLIENTS[task]
    modules = {Path(p).stem for p in sources}
    imports = {m: set() for m in modules}
    public = set()
    private = set()
    for path, text in sources.items():
        name = Path(path).stem
        tree = ast.parse(text)
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                public.add(name)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    module = node.module if isinstance(node, ast.ImportFrom) else alias.name
                    top = (module or "").split(".")[0]
                    if top in modules and top != name:
                        imports[name].add(top)
                        if alias.name.startswith("_"):
                            private.add(path + ":" + alias.name)
            if (isinstance(node, ast.Attribute) and node.attr.startswith("_")
                    and not node.attr.endswith("__") and name != task
                    and not (isinstance(node.value, ast.Name) and node.value.id == "self")):
                private.add(path + ":" + node.attr)
    reverse = sorted((m, n) for m in imports for n in imports[m] & clients)
    shared = set.intersection(*(imports[m] for m in clients)) - clients
    if task == "parcel" and not shared.intersection(public):
        private.add("no shared public operation")
    if task == "parcel" and not shared:
        reverse.append(("missing", "shared module"))
    return reverse, sorted(private)


def locality(task, folder, sources, express=False):
    if task == "bag":
        scripts = ["rule.py", "batch.py"]
        probes = [(DIRECTORIES[task] / s).read_text() for s in scripts]
        changes = [(30, 17)]
    elif express:
        probes = [(HERE / "parcel/express.py").read_text()]
        changes = [(180, 200)]
    elif task == "clip":
        probes = [(HERE / "clip_probe.py").read_text()]
        changes = [(10, 7), (10000, 7000)]
    else:
        probes = [(DIRECTORIES[task] / "probe.py").read_text()]
        changes = [(240, 255)] if task == "parcel" else [(3, 5)]
    for i, script in enumerate(probes):
        write_sources(folder, {f"_change{i}.py": script})

    def works():
        for i in range(len(probes)):
            status, out = run(folder, ["python3", "-B", f"_change{i}.py"])
            if status:
                return False
            if task == "bag":
                expected = {"delivery", "scan"} if i else {"direct", "delivery", "scan"}
                if set(out.splitlines()) != expected:
                    return False
        return True

    if works():
        raise ValueError("Unchanged rule unexpectedly passed")
    for path in sorted(sources, key=lambda p: Path(p).stem in CLIENTS[task]):
        text = sources[path]
        for old, new in changes:
            for lineno, changed in limit_edits(text, old, new):
                write_sources(folder, {path: changed})
                ok = works()
                write_sources(folder, {path: text})
                if ok:
                    return f"{path}:{lineno}"
    return None


def assess(task, files):
    case = DIRECTORIES[task]
    original = {p.name: p.read_text() for p in (case / "base").glob("*.py")}
    starter = [k for k in original if k.startswith("test")]
    sources = production(files)
    result = dict(passed=False, lines=churn(production(original), sources))
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        # Parcel starts with no tests. An absent suite is not a failing suite.
        result["local"] = suite(folder)[0] if starter or len(files) > len(sources) else None
        write_sources(folder, {p: original[p] for p in starter})
        write_sources(folder, {"_hidden.py": (case / "checks.py").read_text()})
        result["original"] = not starter or suite(folder, *starter)[0]
        result["hidden"] = suite(folder, "_hidden")[0]
        if result["local"] is False or not result["hidden"] or not result["original"]:
            return result
        result["passed"] = True
        result["reverse"], result["private"] = boundaries(task, sources)
        leaks = []
        for field in FIELDS.get(task, ()):
            path = task + ".py"
            source = sources[path]
            edited = renamed(source, task.title(), field)
            write_sources(folder, {path: edited})
            if not suite(folder, *starter, "_hidden")[0]:
                leaks.append(field)
            write_sources(folder, {path: source})
        result["leaks"] = leaks
        result["probe"] = public_probe(task, files) if task == "bag" else []
        edit = locality(task, folder, sources)
        if task == "parcel":
            result["express"] = locality(task, folder, sources, express=True)
        result["edit"] = edit
        result["owner_edit"] = bool(edit and Path(edit.split(":")[0]).stem not in CLIENTS[task])
        return result


def points(result, marks):
    if not result["passed"]:
        return dict.fromkeys(MARKS, 0)
    protected = not (result["private"] or result["leaks"] or result["probe"])
    return dict(zip(MARKS, [*map(int, marks), int(not result["reverse"]),
                            int(protected), int(result["owner_edit"])], strict=True))


def summarize(rows, reviews):
    totals = {g: dict(passed=0, **dict.fromkeys(MARKS, 0), any_edit=0, score=0, lines=0,
                      commands=0, input=0, uncached=0, output=0) for g in GUIDES}
    for row in rows:
        key, guide, task = row["id"], row["guide"], row["task"]
        marks, reason = reviews[key]
        if len(marks) != 3 or set(marks) - set("01") or not reason:
            raise ValueError(key)
        check = assess(task, row["files"])
        scores = points(check, marks)
        score = 4 * check["passed"] + sum(scores.values())
        print(key, guide, task, score, check, flush=True)
        counts = totals[guide]
        counts["passed"] += check["passed"]
        for name, value in scores.items():
            counts[name] += value
        counts["score"] += score
        counts["any_edit"] += bool(check.get("edit"))
        counts["lines"] += check["lines"]
        counts["commands"] += row["commands"]
        usage = row["usage"]
        counts["input"] += usage["input_tokens"]
        counts["uncached"] += usage["input_tokens"] - usage["cached_input_tokens"]
        counts["output"] += usage["output_tokens"]
    return totals


if __name__ == "__main__":
    rows = list(map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()))
    reviews = json.loads((HERE / "review.json").read_text())
    expected = {(g, t, i) for g in GUIDES for t in CLIENTS for i in (1, 2)}
    if (len(rows) != len(expected) or len(reviews) != len(rows)
            or set(reviews) != {r["id"] for r in rows}
            or expected != {(r["guide"], r["task"], r["trial"]) for r in rows}):
        raise ValueError("Incomplete matrix or reviews")
    for guide, counts in summarize(rows, reviews).items():
        print("TOTAL", guide, counts)
