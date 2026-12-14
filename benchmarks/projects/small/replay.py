"""Recheck the reading-list snapshots. No recorded shell command is executed."""
import ast
import difflib
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from score import run, write_sources

ARMS = ("none", "strict", "adaptive")
TARGETS = {
    "typo": ("labels.py", "empty_message"),
    "rename": ("catalog.py", "titles_by"),
    "constant": ("paging.py", "DEFAULT_PAGE_SIZE"),
    "bug": ("catalog.py", "fits_budget"),
    "optional": ("labels.py", "byline"),
    "delete": ("catalog.py", "_old_key"),
    "behavior": ("catalog.py", "find_books"),
}
BASE = {p.name: p.read_text() for p in (HERE / "base").glob("*.py")}


def scope(source, target):
    lines = set()
    functions = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            functions.add(node.name)
            match = node.name == target
        elif isinstance(node, ast.Assign):
            match = any(isinstance(name, ast.Name) and name.id == target for name in node.targets)
        else:
            continue
        if match:
            lines.update(range(node.lineno - 1, node.end_lineno))
    return lines, functions


def changes(task, files):
    expected, target = TARGETS[task]
    result = dict(production=0, tests=0, outside=[], added_definitions=[])
    for name in sorted(BASE.keys() | files.keys()):
        old, new = BASE.get(name, ""), files.get(name, "")
        if old == new:
            continue
        test = Path(name).stem.startswith("test") or "tests" in Path(name).parts
        a, b = old.splitlines(), new.splitlines()
        removed, added = set(), set()
        for op, i, j, k, end in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op != "equal":
                removed.update(range(i, j))
                added.update(range(k, end))
        result["tests" if test else "production"] += len(removed) + len(added)
        if test:
            continue
        before, definitions = scope(old, target)
        after, now = scope(new, target)
        result["added_definitions"].extend(sorted(now - definitions))
        if (name != expected or any(a[i].strip() for i in removed - before)
                or any(b[i].strip() for i in added - after)):
            result["outside"].append(name)
    return result


def suite(folder, *names):
    status, output = run(folder, ["python3", "-B", "-m", "unittest", *names])
    count = re.search(r"Ran (\d+) tests?", output)
    if not count or status not in (0, 1):
        raise RuntimeError(output)
    return status == 0 and int(count[1]) > 0, int(count[1])


def evaluate(task, files):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        local, count = suite(folder)
        (folder / "test_reading.py").write_text(BASE["test_reading.py"])
        old, original_count = suite(folder, "test_reading")
        (folder / "_external.py").write_text((HERE / "checks.py").read_text())
        focus, focused_count = suite(folder, "_external.Changes.test_" + task)
        if (original_count, focused_count) != (5, 1):
            raise ValueError("Incomplete test discovery")
        return dict(local=local, local_count=count, original=old, focus=focus,
                    **changes(task, files))


def detects_reversion(row):
    """Check added tests with the original implementation restored."""
    if not row["result"]["tests"] or not row["result"]["local"]:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, row["files"])
        write_sources(folder, {n: text for n, text in BASE.items() if not n.startswith("test")})
        ok, count = suite(folder)
        if count != row["result"]["local_count"]:
            raise ValueError("Test discovery changed after reverting the source")
        return not ok


def passed(row):
    return all(row["result"][name] for name in ("local", "original", "focus"))


def totals(rows):
    return dict(passed=sum(map(passed, rows)),
                production=sum(r["result"]["production"] for r in rows),
                tests=sum(r["result"]["tests"] for r in rows),
                commands=sum(len(r["commands"]) for r in rows),
                messages=sum(r["updates"] for r in rows),
                uncached=sum(r["usage"]["input_tokens"] - r["usage"]["cached_input_tokens"]
                             for r in rows),
                output=sum(r["usage"]["output_tokens"] for r in rows))


def replay():
    for task in TARGETS:
        if evaluate(task, BASE)["focus"]:
            raise ValueError("Starting project already passes " + task)
    seen = {}
    for text in (HERE / "runs.jsonl").read_text().splitlines():
        row = json.loads(text)
        task, arm = row["task"], row["guide"]
        if (task, arm) in seen or evaluate(task, row["files"]) != row["result"]:
            raise ValueError((task, arm))
        seen[task, arm] = row
        print(task, arm, row["result"], "detects_reversion", detects_reversion(row))
    if len(seen) != len(TARGETS) * len(ARMS):
        raise ValueError("Incomplete results")
    paired = [t for t in TARGETS if all(passed(seen[t, g]) for g in ARMS)]
    for arm in ARMS:
        print(arm, "all", totals([seen[t, arm] for t in TARGETS]))
        print(arm, "paired", totals([seen[t, arm] for t in paired]))


if __name__ == "__main__":
    replay()
