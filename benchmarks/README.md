# DISTANCE instruction benchmark

The [paragraph comparison](projects/wording/README.md) isolates twelve
changes to DISTANCE. It screens them on three tasks and tests the
selected text on two projects with follow-up requests.

The [two-step comparison](projects/evolution/README.md) tests current DISTANCE,
a combined revision and Matt Pocock's Codebase Design on successive changes
to a map cache and a radio editor.

The [wording experiment](projects/refinement/README.md) tests changes to
the ownership and interface rules separately and together. The top
candidate faces two new tasks in a second round.

The [interface comparison](projects/interfaces/README.md) tests two versions
of DISTANCE on five Python tasks. It measures API clarity, completion
and whether changing one rule reaches every caller.

The [architecture comparison](projects/architecture/README.md) runs four
guides or controls on the same Python projects. It separates completion,
API review and the effects of changing a shared rule.

The [API design comparison](projects/design/README.md) reviews the names,
calls and abstractions agents chose for two clients. It also checks
storage changes and attempts to bypass validation.

The [guide and skill comparison](projects/transfer/README.md) checks
whether agents discover a skill, reuse a rule across callers and leave
working code alone. It includes a separate test for public methods
that bypass validation.

The [Ponytail comparison](projects/comparison/README.md) tests two
standalone DISTANCE revisions against Strict, Ponytail and no guide.
It measures injected faults, extra tests and the impact of rule changes.

The [small changes experiment](projects/small/README.md) compares Strict,
Adaptive and no guide on seven Python tasks. It checks unrelated edits,
regression coverage, unnecessary commands and token use.

The [batch experiment](projects/batch/README.md) tests two revisions of
Strict. It checks which callers notice a rule change and what happens
when the last item in a batch fails.

The [ownership comparison](projects/ownership/README.md) selected Strict
as the default after testing changes to validation and private storage
on a print queue and audio timeline.

The [drawing editor experiment](projects/editor/README.md) follows eight
changes from an empty Python project and tests how far a later rule
change or private field rename spreads. The [previous comparison](projects/extensions/README.md)
uses repeated trials on identical starting code. See also the
[comparison of four DISTANCE variants](variants/README.md) and the
[two-stage project benchmark](projects/README.md).

One drawing module, two consecutive requests, one sample per variant and step.
The question was whether a shorter guide could keep the behavior correct
when requirements changed. This is a small diagnostic run.

| Instructions | File tokens | Initial / 9 | Change / 13 | Input | Cached input | Output | Lines added + removed |
|---|---:|---:|---:|---:|---:|---:|---:|
| none | 0 | 8 | 11 | 26730 | 18944 | 625 | 25 |
| old | 2831 | 7 | 13 | 32492 | 18944 | 667 | 34 |
| pony | 597 | 9 | 13 | 28422 | 18944 | 653 | 26 |
| draft | 706 | 7 | 11 | 28629 | 18944 | 624 | 23 |
| pony-draft | 1303 | 7 | 11 | 29796 | 18944 | 586 | 25 |
| final | 727 | 9 | 13 | 28658 | 21888 | 613 | 25 |
| pony-final | 1324 | 7 | 10 | 29850 | 18944 | 611 | 23 |

File tokens use tiktoken o200k_base as a common estimate. The final file
is 74.3% smaller by that measure. CLI usage covers both requests, including
the system context and the first answer supplied to the second request.
Input includes cached input. The final pair used 11.8% fewer total input
tokens than the old pair. Cache hits varied, so the difference in uncached
input cannot be attributed to the guide alone.

All 14 calls together used 204577 input tokens, including 135552 cached
and 69025 uncached, plus 4379 output tokens. Line churn counts additions
and deletions from the first answer to the second using Python difflib.ndiff
on split lines. It includes fixes for first-step errors.

## What happened

- Every change reused the point parser through the path parser and reused
  the path parser for loops. The syntax change stayed in one place.
- Without instructions the first solution lost the primary error when
  cleanup failed. Several solutions skipped cleanup after a successful
  return, breaking both the success and cleanup-only failure checks.
- After observing this in the draft, we explicitly named each exit path
  and required cleanup once on each. We reran the two affected variants.
  Both draft rows remain above. The final standalone answer handled the
  success path. The combined answer still missed it and moved a renamed
  item to the end of the selection.
- Both perfect scores have a limit. On step one both solutions swallowed
  the secondary error when both calls failed. The first request only required
  the primary exception to survive. Step two explicitly required access to
  the second failure and checked it. Neither perfect score means full
  compliance with the instructions.

The tests were written after inspecting answers and were never shown to
the model. The change suite repeats initial behavior under the new grammar.
These are correlated checks on a single Python task. The final instruction
was tuned on this case. No independent holdout, statistical ranking or
conclusion about other languages follows from this run.

## Reproduce

Codex CLI 0.177.3, gpt-6-luna, low reasoning, Python 3.12.15. Each call
used a fresh ephemeral session in an otherwise empty directory with the
variant as AGENTS.md or no file. An isolated CODEX_HOME kept personal
instructions out. No tool calls appeared in the transcripts.

- old is AGENTS.md at d77550bded8de10b27f29e7f8197bacfe160fc62.
- pony is [Ponytail](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md)
  with SHA-256 b98b15e1d683ee205e124b52b8d330128593f4a87b545cf8185e2712cd1bb25f.
- final is the [earlier guide](variants/guides/current.md) with SHA-256
  2cbf9bafc51fb42626a75c5fd2324a3672ea1c8b2465541bb11999fb21f25ac6.
- draft replaces the three lines starting with "Trace every exit" in
  final with the two lines below. Combined files concatenate Ponytail
  first, then the indicated guide, without extra separators.

```text
Release what you acquire on every exit unless ownership transfers.
Leave borrowed resources with their owner.
```

For a new run, feed [initial.txt](initial.txt) to the command below.
Then append that variant's raw answer to [change.txt](change.txt) and
feed the result to a fresh invocation. Use separate output paths outside
the working directory.

```sh
codex exec --ignore-user-config --ephemeral --skip-git-repo-check -s read-only \
  -m gpt-6-luna -c model_reasoning_effort=low --json -o "$answer" - < "$prompt"
```

[Recorded responses and usage](runs.jsonl) allow offline review.
To repeat a check, review the selected source first. Model output is
untrusted code. In an isolated environment, put the reviewed source in
candidate.py beside [check.py](check.py) and run the matching command.

```sh
python check.py initial
python check.py change
```
