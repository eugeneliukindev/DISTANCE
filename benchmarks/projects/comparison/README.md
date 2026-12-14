# Does adding Ponytail's shortcuts to DISTANCE help?

[Integrated](integrated.md) keeps the six steps of [Strict](../../variants/guides/strict.md).
It explicitly stops at verified existing behavior, cuts speculative
features and asks for a small test that would catch a plausible mistake.
[Revised](revised.md) adds a check that all callers actually execute the
same rule. Both are independent English guides. Neither loads a plugin.

## First comparison

| Six sessions per guide | No guide | Strict | Ponytail | Integrated |
| --- | ---: | ---: | ---: | ---: |
| Functional passes / 6 | 6 | 6 | 5 | 6 |
| Robust stock solutions / 2 | 0 | 1 | 0 | 0 |
| Injected faults detected / 4 | 1 | 2 | 2 | 2 |
| Substantive tasks with test edits / 4 | 1 | 4 | 3 | 4 |
| Typo tasks with test edits / 2 | 0 | 0 | 1 | 0 |
| Production lines added + removed | 83 | 73 | 40 | 82 |
| Test lines added + removed | 8 | 111 | 42 | 120 |
| Shell commands | 20 | 27 | 23 | 25 |
| Progress messages | 10 | 12 | 9 | 12 |
| Input tokens including cache | 485433 | 666505 | 509807 | 531520 |
| Uncached input tokens | 61753 | 88329 | 65135 | 64960 |
| Output tokens | 3690 | 6020 | 4262 | 5462 |
| Guide tokens (o200k_base) | 0 | 631 | 597 | 678 |

Integrated missed the stock criterion. Both solutions survived a storage
rename. The first copied the limit in the importer. After the limit
changed, a failed delivery left a partial update. The second duplicated
the check inside Bag. Editing one occurrence changed direct updates and
scans. Editing the other changed deliveries.

Strict passed all change probes once by preparing a temporary Bag and
calling the existing add operation for both validation and application.
The other Strict run accessed private storage. Ponytail's second stock
session reported success but left the starting files unchanged. Its lower
line and token totals include that omission. All detected faults in this
table came from the budget task. No submitted test caught a delivery
rejected exactly at capacity.

## Follow-up and decision

Keep Strict as the default. [Revised](revised.md) used 717 guide tokens
and matched Strict on functional passes (6/6), robust stock solutions
(1/2), detected faults (2/4, both budget cases), substantive test edits
(4/4) and trivial test edits (0/2). The [follow-up](followup) required
both stock solutions to survive the probes because we had already seen
this task. One solution still had two copies of the limit in Bag.

Across six sessions Revised changed 79 production and 104 test lines,
used 24 shell commands and 10 progress messages, and consumed 630458
input tokens (80314 uncached) and 5266 output tokens. That is 12.5%
less output than Strict in this sample. Two trials per task on familiar
Python fixtures cannot establish a stable saving or a ranking.

We added a diagnostic after seeing the results. Both Revised importers
called private methods, even the one that passed the storage rename.
The diagnostic lists underscore attributes accessed through expressions
other than self in the importer and counter. It does not infer types,
detect indirect access or affect the original scores.

The 30 scored sessions used 24700 output tokens. Including the discarded
block, 38 sessions used 35075 output tokens and 3971213 input tokens
(480269 uncached). These are CLI usage counts including system context.

## What we measured

We borrowed the ideas of a no-guide control, repeated independent
sessions, hidden checks, injected bugs and known-good and known-bad
examples from [Ponytail's agent benchmark](https://github.com/DietrichGebert/ponytail/tree/main/benchmarks/agentic).
We tested the standalone [Ponytail guide](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md)
with SHA-256 `b98b15e1d683ee205e124b52b8d330128593f4a87b545cf8185e2712cd1bb25f`.
This is a local Python comparison using Codex with shell access. The
Ponytail plugin, Claude Code and the upstream scores are outside this run.

Each condition saw the same three requests twice. The agent chose whether
to add tests. The [plan](plan) fixed promotion criteria before generation.

- [Typo](../small/tasks/typo) checks the message and its caller.
  A test edit counts as extra work on this task.
- [Budget](../small/tasks/bug) checks exact equality through the predicate
  and a caller. The injected fault refuses a book that fits exactly.
- [Stock](../batch/bag/request) checks delivery and manual scanning.
  The injected fault raises after a delivery brings a count exactly to 30.
  A separate probe renames storage inside Bag. Another changes 30 to 17
  in one place. The revised rule must reach direct updates, deliveries
  and scans. A last-row failure must leave a delivery unapplied and
  preserve previous manual scans. A robust solution passes all probes.

A functional pass requires local, starter and hidden tests to pass.
Only then do we inject a fault. We check that the starter suite still
passes and an external test fails before crediting a failure in the
agent's suite. Missing tests and unsuccessful solutions earn zero credit.
The two faults are fixed behavioral changes at public entry points.
They measure specific gaps in unittest coverage. They do not measure
the fraction of all possible defects a test suite would catch.

## Recheck without a model

From the repository root on Linux with Python and bubblewrap, run

```sh
cd benchmarks/projects/comparison
python3 -B -m unittest -v
python3 -B replay.py
```

[Evaluator tests](test_replay.py) exercise correct and broken solutions,
including a passing implementation that reaches into private storage,
a missing API and a test that always fails. [Replay](replay.py) checks
the full matrix and runs [saved code](runs.jsonl) in the existing
read-only sandbox without network access. The source and test line
counts include additions and deletions. A chained shell command counts
as one execution. Patch operations are separate.

## Generation details

Use Codex CLI 0.177.3 with a fresh authenticated CODEX_HOME, personal
instructions disabled and a separate empty directory for each trial.
Copy the Python files from [small](../small/base) or [stock](../batch/bag/base)
and add the selected guide as AGENTS.md, omitting it for the control.
Concatenate [common](../small/common) with the request above. For stock,
append this line to every prompt.

```text
Use explicit paths in shell tools. For listing files use pwd && ls -1 . in the project directory.
```

Run from the trial directory with input and logs outside it.

```sh
timeout 240 codex exec --cd "$PWD" --ignore-user-config --ephemeral \
  --skip-git-repo-check -s workspace-write -m gpt-6-luna \
  -c model_reasoning_effort=low --json - < "$prompt" > "$log"
```

We discarded the entire initial stock block. Some file listings exposed
the shared scratch directory and one session edited a temporary seed.
We repeated all eight stock cells from the original repository fixtures
in separate directories with the explicit path reminder above. The
other two tasks used distinct working folders, no path reminder and
the default current directory. Launch order rotated. We retained all
valid outcomes. The initial comparison includes 24 valid sessions. The six follow-up
sessions used separate directories and explicit --cd on every task.
The extra path reminder applied only to stock. The tables exclude the
eight discarded sessions and their token usage.
