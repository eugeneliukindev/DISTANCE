"""Exploratory dependency test on snapshots with views."""
import ast
import json

from replay import HERE, exercise


def probe(row):
    files = row["files"].copy()
    src = files["drawing.py"]
    owners = [n for n in ast.parse(src).body if isinstance(n, ast.ClassDef)]
    doc = next(c for c in owners if c.name == "Document")
    lines = src.splitlines(keepends=True)
    if "._shape_table" in src:
        raise ValueError("Field already exists")
    for pos in range(doc.lineno - 1, doc.end_lineno):
        lines[pos] = lines[pos].replace("._items", "._shape_table")
    edited = "".join(lines)
    if src == edited:
        raise ValueError("No matching storage field")
    files["drawing.py"] = edited
    prior = set(row["tests"]["failures"])
    after = set(exercise(row["step"], files)["failures"])
    new = sorted(after - prior)
    if any(int(n.split("_")[1]) < 6 for n in new):
        raise ValueError("Document behavior also changed")
    files["drawing.py"] = src.replace("._items", "._shape_table")
    if set(exercise(row["step"], files)["failures"]) != prior:
        raise ValueError("Renaming all references should restore original results")
    return new


if __name__ == "__main__":
    for raw in (HERE / "runs.jsonl").read_text().splitlines():
        row = json.loads(raw)
        if row["step"] >= 6:
            print(row["guide"], row["step"], probe(row))
