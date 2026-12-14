# A third change to two existing projects

This experiment favored [Contract](../../variants/guides/contract.md).
The [later ownership comparison](../ownership/README.md) selected Strict.
In the experiment below, Contract
passed every external check in all four runs and used the fewest tokens.
One run still left a failing test in the project. If we also require
the agent's own tests to pass, Contract and Strict tie at three runs.

| Guide | Clean /4 | New checks /64 | Failed earlier checks | Own suite passed /4 | Faults detected | Lines changed |
|---|---:|---:|---:|---:|---:|---:|
| [Contract](../../variants/guides/contract.md) | 4 | 64 | 0 | 3 | 8/12 | 248 |
| [Strict](../../variants/guides/strict.md) | 3 | 61 | 2 | 4 | 13/16 | 398 |
| [Paired](paired.md) | 3 | 60 | 6 | 3 | 10/12 | 299 |

Contract starts with observable behavior and applies checks relevant to
the change. Strict requires six steps in order. Paired asks for a case
that should fail and the closest one that should work. It also asks
what still holds references after repeated use.

All six Board runs passed the external checks. Tiles separated the
guides. Strict's own tests caught the most injected faults, but missed
the nested load bug. Contract's tests missed an unnecessary loader call
for an empty batch in both Tiles runs.

Two attempts per task on one model cannot establish which guide will
generalize. Both projects are small and synthetic. The guides differ
in several ways, so these results cannot isolate the effect of ordering.

## Where the guides failed

- **Contract** passed the external checks on its first Board run, but
  the test it wrote expected an empty board after three changes and
  two undos. The first change must remain. Correcting just that
  expectation in a separate copy made all 13 local tests pass.
  The recorded run keeps the failing test.
- **Strict** let an outer load overwrite a newer value in its first
  Tiles run. The second implementation passed the fixed checks.
  A [later probe](lifetime.py) found that it kept 100 discarded keys
  alive until an unrelated load finished. The other five Tiles runs
  released all 100. This probe is outside the ranking.
- **Paired** used a single flag for a whole batch in its second Tiles
  run. Writing the first key invalidated the remaining keys. The agent
  noticed a failing test and left the regression in place.

## Token use

| Guide | Guide size | Input | Cached part | Uncached | Output |
|---|---:|---:|---:|---:|---:|
| Contract | 486 | 752558 | 674944 | 77614 | 11234 |
| Strict | 631 | 1219161 | 1069056 | 150105 | 13526 |
| Paired | 579 | 924228 | 796160 | 128068 | 11813 |
| Paired calibration | 579 | 798580 | 690816 | 107764 | 10802 |
| All 16 sessions | | 3694527 | 3230976 | 463551 | 47375 |

Guide size uses o200k_base. CLI input includes cached context and tool
results across turns. A shorter guide alone cannot explain the difference.

Five of the 12 comparison sessions attempted read-only Git diff commands
despite the common request to avoid Git. Those commands failed outside
a repository. One Paired session also wrote a temporary patch script
under /tmp. We removed it. The ranking measures behavior of the submitted
code. It does not measure adherence to every tool instruction.

## How the comparison worked

The [earlier experiment](../README.md) let each guide build its own
starting point for the second change. This time all three guides got
identical code for the third change. We used the step 2 snapshots from
[that experiment](../runs.jsonl) that passed all its primary checks
and both extra probes for their project.

- [Tiles](tiles.txt) started with the no-guide snapshot, 253 lines across
  five Python files. A caller can now refresh a cached value while
  another caller reads or changes it. We checked nested loads, mixed
  batches, invalidation and whether discarded keys stayed in memory.
- [Board](board.txt) started with the Strict snapshot, 328 lines across
  six JavaScript files. The editor needs bounded undo and redo. An edit
  inside an input iterator must fail. The same edit from a listener
  after the first change takes effect must work.

Line counts include existing tests. We fixed the guides,
requests, [plan](plan) and both suites of new checks
([Tiles](extension.py), [Board](extension.js)) before generation.
Each guide got two fresh sessions
per project. Within a round we started the three sessions concurrently
and reversed launch order in round two. A session could edit files and
run its tests. It saw no scores or hidden checks and got no retry.

A clean run passes the unchanged starting tests, all prior external
checks including both former probes, and 16 new checks. Each guide
faces 64 new checks across four runs. Regression counts include failed
checks from the earlier suites. Two original smoke tests per project
also appear in the starting suite. Failures can share a cause.
We rank by clean runs, then total checks passed, then fewer production
lines added and removed. An exact tie keeps Contract.

### Separate checks

We ran each submitted suite on its own code. For suites that passed,
we [introduced four faults](../mutations.py) one at a time through the
public API. We counted a detection when the suite failed. We skipped
suites that were already failing. These examples were chosen after
generation began and have no weight in the ranking.

We also tried Paired on the earlier two-step tasks. It passed 12/14
and 18/20 checks on Tiles, 13/13 and 19/19 on Board, and all four extra
probes. Both Tiles stages missed the same two nested loads. Its own
suite failed at step two on Tiles. The earlier totals were 62/66 for
Contract and 66/66 for Strict, with 3/4 and 2/4 probes respectively.
These were separate runs on different starting points after step one.
The calibration had no weight in the ranking.

## Replay

[Saved snapshots](runs.jsonl) contain source files, tests, results and
usage for all 12 comparison runs and four calibration steps. Treat them
as untrusted code. From the repository root, on Linux with bubblewrap,
Python 3.14 and Node 26 under /usr, run the following command.

```sh
python3 -B benchmarks/projects/compare.py
```

The [scorer](../compare.py) restores each snapshot in a temporary
directory, runs tests in read-only sandboxes without networking and
compares results with the saved scores. No model access is required.

For a new sample use the [previous CLI setup](../README.md#reproduction-and-limits)
with Codex CLI 0.177.3, gpt-6-luna and low reasoning. Start outside Git
with an isolated CODEX_HOME, the selected step 2 files and one guide
named AGENTS.md. Send [common](../common) followed by the project
request in one call, with a 250 second timeout. The model can produce
different code on each run.
