"""Sync the standalone distance skill from the root AGENTS.md."""
import argparse
from pathlib import Path

root = Path(__file__).resolve().parents[1]
skill = root / "skills/distance/SKILL.md"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true", help="Fail if the guide and skill differ")
args = parser.parse_args()

current = skill.read_bytes()
header, separator, _ = current.partition(b"\n---\n")
if not header.startswith(b"---\n") or not separator:
    parser.error("Expected YAML frontmatter in skills/distance/SKILL.md")

expected = header + separator + b"\n" + (root / "AGENTS.md").read_bytes()
if current != expected:
    if args.check:
        raise SystemExit("Run python3 scripts/sync_skill.py to update the skill")
    skill.write_bytes(expected)
