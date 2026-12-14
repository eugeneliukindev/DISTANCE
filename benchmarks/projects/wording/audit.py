"""Supplemental review. Does a new definition leave a starter stub behind?"""
import ast
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def hidden_stubs(source):
    tree = ast.parse(source)
    for scope in (tree, *(n for n in ast.walk(tree) if isinstance(n, ast.ClassDef))):
        seen = set()
        for node in reversed(scope.body):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if node.name in seen and len(node.body) == 1 and isinstance(node.body[0], ast.Raise):
                error = node.body[0].exc
                if isinstance(error, ast.Call):
                    error = error.func
                if isinstance(error, ast.Name) and error.id == "NotImplementedError":
                    yield node.name, node.lineno
            seen.add(node.name)


def audit():
    for stage in ("screen", "validation"):
        for row in map(json.loads, (HERE / (stage + ".jsonl")).read_text().splitlines()):
            for path, source in row["files"].items():
                if Path(path).name.startswith("test") or "tests" in Path(path).parts:
                    continue
                for name, line in hidden_stubs(source):
                    print(stage, row["guide"], row["task"], row["trial"], row["step"],
                          f"{path}:{line}", name)


if __name__ == "__main__":
    audit()
