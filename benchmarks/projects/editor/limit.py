"""Measure which inputs each existing size guard protects in a disposable copy."""
import json
import tempfile
from pathlib import Path

from replay import HERE, run, write_sources


def probe(row):
    files, step = row["files"], row["step"]
    original = files["drawing.py"].splitlines(keepends=True)
    guards = {"size <= 0": "(size <= 0 or size > 100)", "size > 0": "(0 < size <= 100)"}
    sites = {i: guard for i, line in enumerate(original) for guard in guards if guard in line}
    routes = ["add", "json", "csv"][:2 if step == 4 else 3]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        (folder / "_limit.py").write_text((HERE / "limit_check.py").read_text())

        def blocked(lines):
            source = original.copy()
            for i in lines:
                source[i] = source[i].replace(sites[i], guards[sites[i]])
            (folder / "drawing.py").write_text("".join(source))
            code, out = run(folder, ["python3", "-B", "_limit.py", str(step)])
            if code:
                raise RuntimeError(out)
            outcomes = dict(line.split() for line in out.splitlines())
            if set(outcomes) != set(routes):
                raise ValueError(out)
            return [r for r in routes if outcomes[r] == "blocked"]

        if blocked([]) or blocked(sites) != routes:
            raise ValueError("Check existing guards before interpreting this sample")
        return {i + 1: blocked([i]) for i in sites}


if __name__ == "__main__":
    for raw in (HERE / "runs.jsonl").read_text().splitlines():
        row = json.loads(raw)
        if row["step"] in (4, 5, 8):
            print(row["guide"], row["step"], probe(row))
