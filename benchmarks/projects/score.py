"""Score saved project files inside disposable, read-only Linux sandboxes."""
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(folder, command):
    args = [
        "bwrap", "--unshare-all", "--die-with-parent", "--clearenv",
        "--setenv", "PATH", "/usr/bin", "--ro-bind", "/usr", "/usr",
        "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
        "--symlink", "usr/lib", "/lib64", "--proc", "/proc", "--dev", "/dev",
        "--tmpfs", "/tmp", "--ro-bind", str(folder), "/work", "--chdir", "/work",
    ]
    result = subprocess.run(args + command, text=True, timeout=12, capture_output=True)
    return result.returncode, result.stdout + result.stderr


def write_sources(folder, files):
    for name, text in files.items():
        dest = folder / name
        if not dest.resolve().is_relative_to(folder) or dest.suffix not in (".py", ".js"):
            raise ValueError(name)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)


def score(project, step, files):
    if project not in ("tiles", "board") or step not in (1, 2):
        raise ValueError("Unknown case or step")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        write_sources(folder, files)
        python = project == "tiles"
        private = ROOT / "checks" / project
        original = "test_tiles.py" if python else "board.test.js"
        suite = ["python3", "-B", "-m", "unittest"] if python else ["node", "--test"]
        code, result = run(folder, suite)
        if code not in (0, 1):
            raise RuntimeError(result)
        own_suite = code == 0
        shutil.copy(ROOT / "cases" / project / "base" / original, folder)
        names = ["first"]
        if step == 2:
            names.append("second")
        elif not python:
            names.append("legacy")
        checks = [name + (".py" if python else ".js") for name in names]
        for name in checks:
            shutil.copy(private / name, folder)
        if python:
            code, result = run(folder, suite + ["-v", original, *checks])
            expected = 14 if step == 1 else 20
            reports = re.findall(r"^(test_\w+) \(.*?\) \.\.\. (ok|FAIL|ERROR)$", result, re.M)
            failures = [name for name, outcome in reports if outcome != "ok"]
        else:
            code, result = run(folder, suite + ["--test-reporter=tap", original, *checks])
            expected = 13 if step == 1 else 19
            reports = re.findall(r"^(not ok|ok) \d+ - (.+)$", result, re.M)
            failures = [name for outcome, name in reports if outcome != "ok"]
        if len(reports) != expected or code != int(bool(failures)):
            raise RuntimeError(result)
        outcome = dict(passed=expected-len(failures), total=expected, failures=failures, own_suite=own_suite)
        if step == 2:
            probe = "probe.py" if python else "probe.js"
            shutil.copy(private / probe, folder)
            code, result = run(folder, suite + (["-v"] if python else ["--test-reporter=tap"]) + [probe])
            passed = len(re.findall(r"^test_.* \.\.\. ok$" if python else r"^ok \d+ -", result, re.M))
            if code != int(passed < 2):
                raise RuntimeError(result)
            outcome["extra_passes"] = passed
        return outcome


if __name__ == "__main__":
    for line in (ROOT / "runs.jsonl").read_text().splitlines():
        row = json.loads(line)
        actual = score(row["project"], row["step"], row["files"])
        print(row["project"], row["guide"], row["step"], actual)
        if actual != row["score"]:
            raise RuntimeError("Result differs from recorded score")
