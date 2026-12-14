# Eight changes to a Python drawing editor

[Strict](../../variants/guides/strict.md) passed every stage.
[Contract](../../variants/guides/contract.md) recovered from a skipped
task. It finished with the same external score and a single place to
change the size rule. [Paired](../extensions/paired.md) also centralized
that rule, but returned doubled coordinates for some shapes.

**No guide kept the view independent of document storage.** Changing
a private field inside the document broke previously working view code
in all three projects. A passing test suite alone missed this coupling.

## Behavior

| Request | Contract | Strict | Paired |
|---|---:|---:|---:|
| [Shapes, selection and movement](tasks/1) | 5/5 | 5/5 | 5/5 |
| [Flat groups](tasks/2) | 5/10 | 10/10 | 10/10 |
| [Undo and redo](tasks/3) | 15/15 | 15/15 | 15/15 |
| [JSON](tasks/4) | 20/20 | 20/20 | 20/20 |
| [CSV](tasks/5) | 25/25 | 25/25 | 25/25 |
| [Independent views](tasks/6) | 30/30 | 30/30 | 30/30 |
| [Screen coordinates](tasks/7) | 35/35 | 35/35 | 35/35 |
| [Segments and bounds](tasks/8) | 40/40 | 40/40 | 39/40 |
| Clean stages | 7/8 | 8/8 | 7/8 |
| Passing local suites | 8/8 | 8/8 | 8/8 |

- Contract reported implementing groups and running tests at step 2.
  The log contained no shell commands. Both files were identical to
  step 1. Its existing two tests still passed. Step 3 implemented the
  missing groups along with undo and redo, without seeing the failures.
- Paired left the test file unchanged at step 8. For a square centered
  at (1, 2) with side 3, it returned (-1, 1, 5, 7). The required bounds
  were (-0.5, 0.5, 2.5, 3.5). Both Document and View doubled square and
  circle coordinates while keeping lines in their original units.
  The first failing assertion stops that test, so one failed check
  understates the scope of the bug.

## Cost of a later change

| Controlled edit | Contract | Strict | Paired |
|---|---:|---:|---:|
| Size checks to edit after JSON | 2 | 2 | 2 |
| Size checks to edit after CSV | 3 | 3 | 3 |
| Size checks to edit after segments | 1 | 3 | 1 |
| View references to Document._items at step 8 | 6 | 4 | 4 |
| Newly failing checks after renaming that field at step 8 | 13 | 10 | 9 |

**One owner for a rule.** When we added a maximum size of 100 only to
the existing add check at step 5, both importers still accepted 101.
After step 8 Contract used `_valid_shape` and Paired used
`_validate_shape` for all three routes. Strict still checked size
in `add`, `loads` and `loads_csv` independently. This also spread
the rule about even line lengths across those three methods.

**Dependence on storage.** All three views reached through the same
field, including the following line in their selection logic.

```python
self._selection.intersection_update(self._document._items)
```

Renaming the backing field only inside Document preserved all passing
pre-view checks. Renaming references in View too restored the original
scores. Paired already failed the bounds test, so it had one fewer
passing check to lose. Contract pruned the selection on `View.items()`
as well, exposing the dependency in more tests. Failure counts measure
the reach of this edit, not a ranking of design quality.

A document operation that filters names could own this knowledge.
All three views also repeated the line geometry from `Document.bounds`.
A view can instead project the document bounds through the camera,
swapping the vertical endpoints when the Y axis flips.

## Code review

| Production changes | Contract | Strict | Paired |
|---|---:|---:|---:|
| CSV, functions / lines | 2 / 50 | 2 / 51 | 2 / 64 |
| Camera, functions / lines | 4 / 22 | 4 / 23 | 4 / 22 |
| Segments, functions / lines | 6 / 42 | 5 / 34 | 6 / 58 |
| Added and deleted lines over all stages | 331 | 337 | 372 |
| Final production lines | 299 | 315 | 322 |

- **Layers and dependencies.** All chose one production file,
  `drawing.py`, with only csv, io and json imports by the end.
  There were no cross-module cycles to distinguish the guides.
  Document owned history and group movement, but also both file
  formats. The dependency between classes ran from View to Document.
  Every camera change stayed in four View methods. Each guide added
  CSV in two methods, despite duplicating validation there.
- **State and failures.** All kept selection out of the undo snapshots.
  The document pruned missing names on history changes. Each guide
  passed the checks for preserving prior state on a rejected import.
  Strict and Paired put view selection pruning in a helper. Contract
  repeated it in several methods.
- **Naming and API.** The final projects each had 21 public and eight
  internal functions or methods by the convention below. The requests
  fixed most public names. None used literal positional boolean flags.
  Contract's `_move_selection` tells the reader what moves. Strict's
  `_move` needs the arguments for context. Paired's `_move_names`
  names the identifiers, though the operation moves shapes. Strict's
  `_live_selection` also prunes stored state. A name such as
  `_prune_selection` would reveal that effect.
- **Tests.** The final local suites had 12, 16 and 16 tests for
  Contract, Strict and Paired respectively. All ran headlessly with
  the standard library. The unchanged suites at Contract step 2 and
  Paired step 8 show why new requests need independent checks.

## Tokens

| Guide | Input | Cached part | Uncached | Output |
|---|---:|---:|---:|---:|
| Contract | 1056633 | 887168 | 169465 | 12984 |
| Strict | 1316138 | 1156480 | 159658 | 13664 |
| Paired | 999719 | 818560 | 181159 | 13079 |
| Total | 3372490 | 2862208 | 510282 | 39727 |

These counts cover the 24 saved sessions, including tool context.
An earlier attempt was interrupted and its temporary directory was
lost. Its token usage is unknown. The completed series started over.
Contract attempted read-only Git diff commands in three sessions
despite the common instructions. The directories were outside Git.

## What was measured

The [plan](plan) and [eight requests](tasks) were fixed before this
comparison. There was one run per guide at each step. Each guide
started from an empty directory with just its AGENTS.md. Each step
started a fresh Codex session with the files left by the previous
step, including tests. It saw [common instructions](tasks/common)
and requests 1 through the current step. We supplied no future
requirements, external scores or manual fixes. The public API was
specified to allow the same tests. File layout, internal names,
state management and use of helpers were up to the agent.

We wrote the [external checks](checks.py) while generation was running,
before inspecting the generated code. Each stage adds five checks and
reruns all previous checks. The view Y convention changes at step 7.
A clean stage passes all applicable external checks. The local suite
runs separately on the same snapshot. A change to one test can affect
several later results. The 180 check executions per guide cover 40
distinct tests. They are correlated.

[Replay](replay.py) compares production files to the preceding snapshot
using line diffs. Added, deleted and modified functions count once per
step, including methods. Function comparisons use Python syntax trees,
ignoring locations and comments but retaining docstrings. An underscore
prefix marks internal names in these counts, including constructors.
We count imports and literal positional boolean arguments at call sites.
We reviewed actual names, validation paths, storage access, dependencies
and history by reading the snapshots. These observations have no numeric
weight. Few changed lines or functions can also mean missing work.

The [size limit](limit.py) and [field rename](rename.py) experiments
were designed after reading intermediate output. They run in separate
copies and do not affect the original scores. The limit experiment
changes one existing check at a time, then all of them. It checks which
routes still accept 101, that 100 remains legal and that zooming a
size of 100 to 200 is allowed where cameras exist. This measures a
direct edit to the current guards. Refactoring is another option.
The rename experiment changes the backing field in Document alone,
counts newly failing external tests and verifies that renaming the
references everywhere restores the original result.

## Reproduce

[Saved runs](runs.jsonl) contain all Python sources, tests, measured
usage, shell command counts, scores and per-step metrics. Treat model
output as untrusted code. From the repository root on Linux with
bubblewrap and Python 3.14 under /usr, run these offline commands.

```sh
python3 -B benchmarks/projects/editor/replay.py
python3 -B benchmarks/projects/editor/limit.py
python3 -B benchmarks/projects/editor/rename.py
```

The [shared runner](../score.py) uses a read-only working tree and
disables networking. To generate a fresh series, use the [project
setup](../README.md#reproduction-and-limits) with Codex CLI 0.177.3,
gpt-6-luna, low reasoning, an isolated CODEX_HOME and a 360 second
timeout per call. In a separate directory for each guide, use this
loop with absolute paths for tasks and logs. Start with only the
chosen guide as AGENTS.md.

```sh
set -eu
for i in 1 2 3 4 5 6 7 8; do
    {
        cat "$tasks/common"
        for j in $(seq 1 "$i"); do
            echo "Request $j"
            cat "$tasks/$j"
        done
    } | timeout 360 codex exec --ignore-user-config --ephemeral \
        --skip-git-repo-check -s workspace-write -m gpt-6-luna \
        -c model_reasoning_effort=low --json - > "$logs/$i.jsonl"
    cp -R . "$logs/step-$i"
done
```

Three series ran concurrently. Every run after step one inherited
different code across guides. The results describe those particular
histories. They cannot isolate the effect of a sentence in AGENTS.md
or establish which guide would work best in a larger repository.
