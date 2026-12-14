"""Recompute the editor tables from saved Python source, with no model access."""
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


def production(files):
    return {name: src for name, src in files.items()
            if "tests" not in Path(name).parts and not Path(name).stem.startswith("test")}


def functions(files):
    definitions = {}
    for path, source in files.items():
        tree = ast.parse(source)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                definitions[path + ":" + node.name] = ast.dump(node)
            elif isinstance(node, ast.ClassDef):
                for member in node.body:
                    if isinstance(member, ast.FunctionDef):
                        definitions[path + ":" + node.name + "." + member.name] = ast.dump(member)
    return definitions


def difference(old, new):
    return sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k))


def measure(previous, files):
    before, after = production(previous), production(files)
    paths = difference(before, after)
    plus = minus = 0
    for name in paths:
        diff = difflib.unified_diff(before.get(name, "").splitlines(),
                                    after.get(name, "").splitlines(), n=0)
        for line in list(diff)[2:]:
            plus += line.startswith("+")
            minus += line.startswith("-")
    funcs = functions(after)
    changed = difference(functions(before), funcs)
    imports = set()
    bool_calls = 0
    for source in after.values():
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                imports.add(ast.unparse(node))
            if isinstance(node, ast.Call) and any(
                isinstance(arg, ast.Constant) and type(arg.value) is bool for arg in node.args
            ):
                bool_calls += 1
    public = sum(not key.split(":")[-1].split(".")[-1].startswith("_") for key in funcs)
    return dict(paths=paths, added=plus, removed=minus, changed=changed,
                public=public, internal=len(funcs) - public,
                imports=sorted(imports), positional_bool=bool_calls)


def exercise(step, files):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        code, output = run(folder, ["python3", "-B", "-m", "unittest"])
        count = re.search(r"Ran (\d+) tests?", output)
        if not count:
            raise RuntimeError(output)
        local = int(count[1])
        (folder / "_external.py").write_text((HERE / "checks.py").read_text())
        status, report = run(folder, ["python3", "-B", "_external.py", str(step)])
        results = re.findall(r"^(test_\w+) \(.*?\) \.\.\. (ok|FAIL|ERROR)$", report, re.M)
        failures = [name for name, outcome in results if outcome != "ok"]
        if len(results) != 5 * step or status != int(bool(failures)):
            raise RuntimeError(report)
        return dict(local_count=local, local_ok=code == 0 and local > 0, failures=failures)


def replay():
    last = {}
    for line in (HERE / "runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        guide, step, files = row["guide"], row["step"], row["files"]
        prior, previous = last.get(guide, (0, {}))
        if step != prior + 1 or step > 8:
            raise ValueError("Unexpected step")
        metrics = measure(previous, files)
        result = exercise(step, files)
        passed = 5 * step - len(result["failures"])
        print(guide, step, f"{passed}/{5*step}", result, len(metrics["paths"]),
              len(metrics["changed"]), metrics["added"], metrics["removed"])
        if result != row["tests"] or metrics != row["metrics"]:
            raise ValueError("Snapshot differs from recorded results")
        last[guide] = step, files
    if {g: step for g, (step, files) in last.items()} != dict(contract=8, paired=8, strict=8):
        raise ValueError("Incomplete benchmark")


if __name__ == "__main__":
    replay()
