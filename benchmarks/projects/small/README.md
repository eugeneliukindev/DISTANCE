# Does Strict add work on small changes?

Keep [Strict](../../variants/guides/strict.md) as the default. All three
conditions produced byte-identical production code for each task. Strict
added regression coverage on four tasks and used 23% more output tokens
than the baseline. [Adaptive](adaptive.md) adds a shortcut for isolated
edits. It saved two progress messages over Strict but used six more shell
commands. It did not meet the [plan](plan) for switching guides.

## Seven tasks per condition

| Total across seven sessions | No guide | Strict | Adaptive |
| --- | ---: | ---: | ---: |
| Passed local, original and focused checks | 7 | 7 | 7 |
| Production lines added + removed | 20 | 20 | 20 |
| Edits outside the requested production scope | 0 | 0 | 0 |
| New production functions or classes | 0 | 0 | 0 |
| Test lines added + removed | 12 | 34 | 15 |
| Tasks with tests catching a reversion | 2 | 4 | 2 |
| Agent runs of unittest | 3 | 5 | 5 |
| Shell commands | 24 | 25 | 31 |
| Commands with nonzero exit | 3 | 1 | 6 |
| Attempts to use Git despite the request | 2 | 1 | 6 |
| Progress messages excluding final replies | 10 | 11 | 9 |
| Input tokens including cache | 520869 | 538230 | 674699 |
| Uncached input tokens | 64805 | 77430 | 71819 |
| Output tokens | 3039 | 3738 | 3635 |

## What the agent checked

"Added" means the agent ran the suite and added tests that failed when
we restored the old implementation. "Ran" means it ran the existing suite.
A dash means no unittest invocation. We independently checked every solution.

| Task | No guide | Strict | Adaptive |
| --- | --- | --- | --- |
| Correct a message typo | - | - | - |
| Rename a local variable | - | Ran | Ran |
| Change default page size | - | Added | Added |
| Include the exact time budget | Added | Added | Ran |
| Accept an optional separator | Added | Added | Ran |
| Remove an unused function | - | - | - |
| Trim search query edges | Ran | Added | Added |

All eight modified suites caught a reversion. This diagnostic applies to
each suite as a whole. For example, Strict checked the time boundary in
both the predicate and its caller. It also checked that an empty separator
stays empty. The original tests covered neither requirement.

## Where work was wasted

The [common request](common) ruled out Git. Outside a repository, seven
diff attempts failed with status 129 and two compared unrelated files.
Strict tried once after removing the unused function. Adaptive tried on
every task except the optional argument. The remaining nonzero command
was a baseline search that found no match before a broader search succeeded.

Strict finished the typo edit without checking it and reread the supplied
guide on the budget fix. Adaptive repeated a search for the budget predicate
after reading the relevant files. Shell counts include edits made with
Python and count chained commands once. Patch tool calls are separate.
Command totals alone cannot measure wasted work.

## Recheck the results

From the repository root on Linux with Python and bubblewrap, run

```sh
python3 -B benchmarks/projects/small/replay.py
```

The [scorer](replay.py) first verifies that the [base](base) fails each
[focused check](checks.py). It runs the saved Python solutions in isolation,
restores the five starter tests, checks the requested behavior, compares
scope and totals, and checks for reversions. It does not execute the command
strings in [runs.jsonl](runs.jsonl) or call a model.

For generation, each session used a fresh copy of the base outside Git
with no guide or one guide as AGENTS.md. We appended one [task](tasks)
to the common request. Codex CLI 0.177.3 ran gpt-6-luna with low reasoning
effort, ephemeral sessions, isolated Codex homes, user config disabled,
workspace-write and a 180 second timeout. Launch order rotated across
tasks. Each task ran once per condition without retries.

This is one small Python project. Results cannot establish a bug rate or
a stable cost difference. Cache reuse varies. The Git restriction makes
the failed diff counts specific to this environment.
