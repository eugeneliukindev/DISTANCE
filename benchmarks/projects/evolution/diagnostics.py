"""Extra checks chosen after initial inspection. These do not affect selection."""
import ast
import json
import tempfile
from pathlib import Path

from replay import HERE, check_limit, production, run, write_sources


def inspect(row):
    files = row["files"]
    private = set()
    literals = []
    for path, source in production(files).items():
        for node in ast.walk(ast.parse(source)):
            if (isinstance(node, ast.Attribute) and node.attr.startswith("_")
                    and not node.attr.endswith("__") and path in ("editor.py", "reader.py")
                    and not (isinstance(node.value, ast.Name) and node.value.id == "self")):
                private.add(path + "." + node.attr)
            if isinstance(node, ast.Constant) and node.value == 900:
                literals.append(path)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        code, result = run(folder, ["python3", "-B", "-c", """
from editor import move
from show import Show
try:
    move(Show(), Show(), [[]])
except Exception as error:
    print(type(error).__name__)
else:
    print("accepted")
"""])
        if code:
            raise RuntimeError(result)
        edit = check_limit(folder, files, row["step"])
        raised = check_limit(folder, files, row["step"], higher=True)
        atomic = "-"
        if row["step"] == 2:
            write_sources(folder, {"_atomic.py": (HERE / "desk/atomic.py").read_text()})
            code, log = run(folder, ["python3", "-B", "_atomic.py"])
            atomic = log.strip() if not code else log.splitlines()[-1]
    return sorted(private), sorted(literals), edit, raised, result.strip(), atomic


if __name__ == "__main__":
    for row in map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()):
        if row["task"] == "desk":
            print(row["guide"], row["trial"], row["step"], *inspect(row))
