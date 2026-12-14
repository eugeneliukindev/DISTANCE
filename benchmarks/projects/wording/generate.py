"""Generate each variant by replacing one whole paragraph in the baseline."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = (HERE / "base.md").read_text()
EDITS = json.loads((HERE / "edits.json").read_text())
PARAGRAPHS = [p for p in BASE.strip().split("\n\n") if not p.startswith("#")]
ORIGINAL = dict(zip(EDITS, PARAGRAPHS, strict=True))


def guide(names):
    text = BASE
    for name in names:
        if text.count(ORIGINAL[name]) != 1:
            raise ValueError(name)
        text = text.replace(ORIGINAL[name], EDITS[name])
    return text


if __name__ == "__main__":
    print(guide(sys.argv[1:]), end="")
