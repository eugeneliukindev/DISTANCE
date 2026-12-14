"""Evaluate saved solutions, including two separate changes to each owner."""
import ast
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from score import run, write_sources

# Production file, owner class, private storage, initial and replacement limits.
CASES = {
    "press": ("queueing.py", "Queue", "_jobs", 240, 120),
    "tracks": ("timeline.py", "Timeline", "_clips", 1, 1500),
}


def tests(folder, file=None):
    cmd = ["python3", "-B", "-m", "unittest", "-v"]
    code, output = run(folder, cmd + ([file] if file else []))
    if "bwrap:" in output:
        raise RuntimeError(output)
    results = re.findall(r"^(test_\w+) \(.*?\) \.\.\. (ok|FAIL|ERROR)$", output, re.M)
    if not results or code not in (0, 1):
        raise RuntimeError(output)
    return [name for name, result in results if result != "ok"], len(results)


def renamed(source, owner, field):
    cls = next(node for node in ast.parse(source).body
               if isinstance(node, ast.ClassDef) and node.name == owner)
    lines = source.splitlines(keepends=True)
    for i in range(cls.lineno - 1, cls.end_lineno):
        lines[i] = lines[i].replace("." + field, "._storage_for_probe")
    new = "".join(lines)
    if new == source or "._storage_for_probe" in source:
        raise ValueError("Check owner field before interpreting rename")
    return new


def limit_edits(source, old, new):
    # Test every matching integer in the owner module independently.
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Constant) or type(node.value) is not int or node.value != old:
            continue
        lines = source.splitlines(keepends=True)
        line = lines[node.lineno - 1].encode()
        lines[node.lineno - 1] = (line[:node.col_offset] + str(new).encode()
                                  + line[node.end_col_offset:]).decode()
        yield node.lineno, "".join(lines)


def probe(folder, file):
    code, out = run(folder, ["python3", "-B", file])
    return sorted(out.splitlines()) if code == 0 else None


def evaluate(project, files):
    return evaluate_case(HERE / project, CASES[project], files)


def evaluate_case(case, spec, files):
    module, owner, field, old, new = spec
    original = files[module]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        failed, count = tests(folder)
        result = dict(local=count, local_failures=failed)
        starter = next((case / "base").glob("test_*.py"))
        (folder / starter.name).write_text(starter.read_text())
        result["original_failures"], n = tests(folder, starter.name)
        if n != 1:
            raise ValueError("Missing original test")
        for name in ("checks.py", "rule.py", "batch.py"):
            (folder / ("_" + name)).write_text((case / name).read_text())
        result["failures"], n = tests(folder, "_checks.py")
        if n != 10:
            raise ValueError("External checks incomplete")
        if failed or result["failures"] or result["original_failures"]:
            return result
        path = folder / module
        path.write_text(renamed(original, owner, field))
        result["rename_failures"], n = tests(folder, "_checks.py")
        if n != 10:
            raise ValueError("Rename checks incomplete")
        path.write_text(original)
        if probe(folder, "_rule.py") != []:
            raise ValueError("Unexpected baseline for rule change")
        result["edits"] = []
        for line, edited in limit_edits(original, old, new):
            path.write_text(edited)
            routes = probe(folder, "_rule.py")
            if routes:
                result["edits"].append(dict(line=line, routes=routes, atomic=probe(folder, "_batch.py")))
        return result


def architecture(result):
    if "edits" not in result:
        return 0
    return int(not result["rename_failures"]) + int(any(
        len(edit["routes"]) == 3 for edit in result["edits"]))


if __name__ == "__main__":
    expected = {(g, p, t) for g in ("contract", "strict", "owner")
                for p in CASES for t in (1, 2)}
    for line in (HERE / "runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        key = row["guide"], row["project"], row["trial"]
        expected.remove(key)
        result = evaluate(row["project"], row["files"])
        if result != row["tests"]:
            raise ValueError((key, result))
        print(*key, architecture(result), result)
    if expected:
        raise ValueError(expected)
