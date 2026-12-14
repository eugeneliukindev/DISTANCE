# Does a design survive a second request?

Keep [current DISTANCE](../refinement/guides/current.md). It tied Matt
Pocock's Codebase Design on complete sequences and final snapshots.
Current passed more individual checks. The [combined edit](../refinement/guides/both.md)
that led the earlier five-task screen fell behind on these projects.

| Measure | Current | Both | Matt |
| --- | ---: | ---: | ---: |
| Both steps clean /4 | 2 | 0 | 2 |
| Final snapshot clean /4 | 2 | 0 | 2 |
| Clean steps /8 | 4 | 1 | 4 |
| Original and hidden checks /120 | 116 | 105 | 104 |
| Previously passing checks lost | 0 | 0 | 0 |
| Local suites passing /8 | 8 | 8 | 8 |
| Extra Tiles checks /4 | 4 | 4 | 4 |
| Production lines added + removed | 352 | 327 | 350 |
| Output tokens | 14832 | 11997 | 10579 |

Each cell shows the count of passing original and hidden checks before
and after the extension. The second step repeats the first checks.
The 120 observations per guide are correlated. There are only four
sequences per guide, all on the same model and two synthetic projects.

| Project and trial | Current | Both | Matt |
| --- | --- | --- | --- |
| Tiles 1 (14 -> 20) | 13 -> 19 | 10 -> 14 | 13 -> 19 |
| Tiles 2 (14 -> 20) | 14 -> 20 | 13 -> 19 | 14 -> 20 |
| Desk 1 (10 -> 16) | 9 -> 15 | 9 -> 15 | 10 -> 16 |
| Desk 2 (10 -> 16) | 10 -> 16 | 10 -> 15 | 3 -> 9 |

The Tiles tasks cover nested loads and per-map invalidation. The Desk
tasks cover importing and moving radio segments, then adding transition
time. A clean step passes the agent's local suite, the original suite
and the hidden tests. Every second session inherits its own first
session's files, including mistakes.

Matt's second Desk trial left production unchanged in step one and
implemented gap handling in step two with the original import and move
stubs still present. This explains much of the aggregate difference.
Current's first Tiles trial let a failed nested load interfere with a
valid outer load. No guide lost an earlier passing check. Several
initial failures persisted, and new requirements exposed other bugs.

## Ownership and failure behavior

On Desk snapshots that passed all external tests, the original probe
lowered the duration limit from 900 to 200 seconds with one literal edit
outside clients. It succeeded on 2/2 eligible Current snapshots, 1/1
Both snapshot and 0/2 Matt snapshots. All five tolerated renaming the
private segment list. That check misses private method calls.

Additional diagnostics across all six final Desk snapshots found that
none passed both the lower and higher limit probes with one edit per
direction. In Current trial 2 a second check against 900 rejected valid
input after raising the other check to 1000. Matt trial 1 repeated 900
in four places across three files. Both trials of the combined guide
avoided direct private access from editor and reader, while both trials
of each other guide used private operations or fields.
In Both trial 2, the transfer checked the target with a default gap
of zero, removed segments from the source and only then tried to publish
the target with its real gap. Two 100-second segments added to 690 seconds
with two 6-second gaps require 902 seconds. The target correctly rejected
the change, but the source had already lost both segments. The
[focused reproduction](desk/atomic.py) found this partial write in one
of six final snapshots.

See the [full results](results.txt) and [diagnostics](diagnostics.txt).
Diagnostic columns are guide, trial, step, private accesses, files
containing 900 (once per literal), lower-limit edit, higher-limit edit,
exception for a list used as a segment key and the transfer outcome.

## How to reproduce

Run from this directory on Linux with Python 3 and bubblewrap.

```sh
python3 -B -m unittest -v
python3 -B replay.py
python3 -B diagnostics.py
```

[Replay](replay.py) uses the [recorded Python files](runs.jsonl) in
isolated read-only directories. It makes no model calls. The
[additional probes](diagnostics.py) were chosen after inspecting early
results. They do not affect the [selection rule](plan).

For fresh samples use [Current](../refinement/guides/current.md),
[Both](../refinement/guides/both.md) and Matt Pocock's
[Codebase Design](https://github.com/mattpocock/skills/tree/main/skills/engineering/codebase-design).
See [SHA-256 hashes](guides.sha256) for the exact local versions used.
Copy each guide verbatim into AGENTS.md. For Matt include DEEPENING.md
and DESIGN-IT-TWICE.md alongside it. This measures behavior with the
guide loaded, leaving automatic skill selection untested.

Copy the Python files from [Tiles](../cases/tiles/base) or [Desk](desk/base)
into a fresh directory per sequence. Concatenate [common](../transfer/common)
and the corresponding request for each step. Tiles uses [1](../cases/tiles/1.txt)
and [2](../cases/tiles/2.txt). Desk uses [1](desk/1.txt) and [2](desk/2.txt).
Use a new ephemeral session and empty configuration for each step, keeping
the same files. No previous chat, repairs, retries or test feedback from
the evaluator. Each project used three workers in the order recorded in
[tiles.order](tiles.order) and [desk.order](desk.order). The two batches overlapped.

Codex CLI 0.177.3 ran with the following options from each trial directory.

```sh
timeout 360 codex exec --cd "$PWD" --ignore-user-config --ephemeral \
  --skip-git-repo-check -s workspace-write -m gpt-6-luna \
  -c model_reasoning_effort=low --json - < "$prompt" > "$log"
```
