# Can one change reach every caller?

[Strict](../../variants/guides/strict.md) won the [planned comparison](plan).
It passed both architecture checks in all four trials. The biggest
remaining gap was visible only in an extra test. After changing one
rule, all three guides produced at least one importer that could leave
part of a failed batch in the collection.

We compared [Contract](../../variants/guides/contract.md) with Strict
and [Owner](owner.md), a new revision of Contract. Owner asks the
agent to route bulk operations through the same rules, keep the data
representation private, name effects and consider two future changes.

| Guide | External /40 | Fully functional /4 | Storage rename | Single rule edit | Architecture points /8 |
|---|---:|---:|---:|---:|---:|
| Strict | 40 | 4 | 4/4 | 4/4 | 8 |
| Contract | 40 | 4 | 3/4 | 3/4 | 6 |
| Owner | 40 | 3 | 3/3 | 3/3 | 6 |

Strict and Contract tied on functional runs. Strict scored 4 points
on each project. Contract scored 4 on printing and 2 on audio. Owner
scored 2 on printing and 4 on audio. An ineligible run earns zero
points and is excluded from the two probe denominators.

- **Contract, audio trial 2.** The importer read and replaced
  `timeline._clips` directly. Renaming that field inside Timeline
  broke five tests. Raising the minimum duration in Timeline left
  the seconds importer accepting clips that direct callers could
  no longer create. One implementation caused both lost points.
- **Owner, print trial 2.** A generated test expected repeating
  job `a` with suffix `a` to conflict with the original. The result
  `aa` was available. The agent identified the wrong expectation
  but left the failing test in place. All external checks passed.
- **Strict, print trial 1.** Both the importer and the panel called
  the private `Queue._append_validated` method. The storage rename
  still passed. That check measures dependence on a field and cannot
  detect every dependency on private implementation details.

## The batch that exposed a missed requirement

After lowering the maximum from 240 to 120, we tried a CSV batch.

```text
ok,1
bad,121
```

A single invalid row was rejected in all five eligible print trials.
In three, the importer still checked against 240 before calling
`Queue.add` for each row. The first job was added before the second
failed. Both CSV and JSON exhibited this problem. Only the first
Contract and Strict print trials rejected the whole batch cleanly.

After increasing the minimum clip length, none of the six audio trials
both rejected the mixed batch and kept the timeline empty. Five added
the valid clip before the error. Contract trial 2 bypassed the new
rule and accepted the bad clip as well. This is a separate diagnostic
on edited code. No original submission was given these tighter limits.

A useful review question is whether the next rule change still protects
a batch whose last entry fails. A queue operation that accepts all
jobs, validates the complete proposed state and applies it once can
keep that obligation in one place. Importers then decode records and
units without repeating the owner's limits.

## Names, layers and cost

All six frame clients expressed the conversion as `index * self._frame_ms`
and used the public timeline methods. All six print solutions kept CSV
and JSON parsing in jobs_io. The modules had no local import cycles.
The second Strict audio trial named converted values `start_ms` and
`end_ms`. In the first Owner audio trial `start` and `duration` meant
seconds in one loop and milliseconds in the next. The requests fixed
most public names, limiting what this comparison says about naming.

| Guide | Guide tokens | Changed lines | Input | Cached part | Uncached | Output |
|---|---:|---:|---:|---:|---:|---:|
| Contract | 486 | 257 | 471661 | 403456 | 68205 | 7171 |
| Strict | 631 | 260 | 465212 | 391808 | 73404 | 7814 |
| Owner | 564 | 267 | 490434 | 429184 | 61250 | 7509 |
| Total | | 784 | 1427307 | 1224448 | 202859 | 22494 |

Guide size uses o200k_base. Changed lines count additions and deletions
against each starting project across four trials, excluding tests.
CLI input includes tool results and cached context. Contract attempted
a read-only Git status command during one audio run despite the request
to avoid Git. No Git repository was present in the trial directories.

The [earlier comparison](../extensions/README.md) favored Contract.
The [editor experiment](../editor/README.md) also found repeated rules
in Strict. These results support trying Strict as the default. They
do not establish that strict sequencing alone caused the difference.

## Setup and scoring

The [plan](plan), [instructions](common), starting projects and requests
were fixed before generation. Each of the 12 trials started with one
guide as AGENTS.md and a fresh copy of the corresponding base directory.
No previous implementation, scores or personal instructions were
provided. We ran three guides concurrently and reversed launch order
on the second round. We wrote the external checks and single-record
rule probes while generation ran, before inspecting any answers.

- [Print queue](press/base). The [request](press/request) adds JSON
  and CSV imports and a panel action that repeats jobs. The
  [tests](press/checks.py) include quoting, duplicates, failed iterators
  and two panels sharing a live queue.
- [Audio timeline](tracks/base). The [request](tracks/request) adds
  frame-based editing and a batch importer in seconds to an existing
  millisecond timeline. The [tests](tracks/checks.py) exercise touching
  intervals, partial overlaps, invalid units and shared state.

A fully functional run passes the agent's own suite, the restored
original test and ten external tests. Only those runs earn architecture
points. Each can earn one point for each of the following changes.

1. Rename the private storage field inside its owning class alone.
   Rerun all ten external checks. This detects clients that reach into
   the field. A private method call can still pass this test.
2. In the owner module, replace one numeric literal at a time. Lower
   the print limit from 240 to 120 or raise the minimum duration from
   1 to 1500 ms. One edit must cover all three paths for that project
   with valid and invalid examples. The [print probe](press/rule.py)
   checks 120 and 121. The [audio probe](tracks/rule.py) checks 1499
   and 1500 ms, or one and two seconds where whole seconds are required.

The [extra print](press/batch.py) and [audio](tracks/batch.py) probes
were added after spotting repeated validation in the first print
answers. They check that a valid row followed by a newly invalid one
leaves the collection empty. They have no effect on the original ranking.
Counts refer to trials. The two print formats are tested separately.

## Reproduce

[Snapshots](runs.jsonl) include all Python files, original CLI usage
and recorded results. Treat submissions as untrusted code. From the
repository root on Linux with bubblewrap and Python 3.14 under /usr,
run the following command without a model.

```sh
python3 -B benchmarks/projects/ownership/replay.py
```

[Replay](replay.py) runs each snapshot in the [read-only sandbox](../score.py)
without networking, compares the results with the stored scores and
prints the tests and architecture points. The `atomic` field lists
batch routes that preserved the initial state after the rule change.

For a new trial follow the [project setup](../README.md#reproduction-and-limits)
using Codex CLI 0.177.3, gpt-6-luna, low reasoning, an isolated CODEX_HOME
and a 300 second timeout. Use the common text followed immediately by
the project request. Run once per fresh directory outside Git.
Two small projects and two samples per guide do not establish which
wording would work best in other tasks or with other models.
