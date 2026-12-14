# DISTANCE variants

Which instructions help on changes with overlapping work, failures and
shared state? All variants use DISTANCE alone. No Ponytail instructions
or personal settings were loaded. The earlier drawing benchmark is
[separate](../README.md).

## Results

Two fresh calls per case and variant. Each cell adds the checks passed
across both calls. A clean run passes every primary check for its case.

| Guide | Tokens | Cache /18 | Writer /16 | Signal /16 | Format /16 | Total /66 | Clean runs /8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Current](guides/current.md) | 727 | 17 | 16 | 16 | 7 | 56 | 5 |
| [Strict](guides/strict.md) | 631 | 16 | 16 | 16 | 14 | 62 | 4 |
| [Focused](guides/focused.md) | 582 | 16 | 16 | 12 | 14 | 58 | 3 |
| [Contract](guides/contract.md) | 486 | 17 | 16 | 16 | 14 | 63 | 5 |

Current is the guide at the start of this experiment. Strict requires six
sequential steps. Focused chooses checks by risk. Contract orders solution
choices, then asks for a counterexample and evidence for each promise.

The [original plan](plan) ranked the first three by clean runs on signal
and format, then individual checks on those cases, then development results
and size. Strict led those three on the held-out cases with 2 clean runs
and 30/32 checks. Current had 2 and 23/32. Focused had 1 and 26/32.

Contract was added after seeing cache and writer answers and before
inspecting signal and format answers. Its 30/32 matches Strict on those
two cases. The single extra pass overall came on the already seen cache
problem. Both went to a fresh [final round](final-plan).

## Cases and limitations

- [Cache](cases/cache.txt) was inspired by invalidation during loads in
  Pashe. The exercise uses a standalone, synchronous cache. Six of eight
  answers restored a value after a nested clear.
- [Writer](cases/writer.txt) exercises one-shot input, early termination,
  cancellation and multiple failures. All eight solutions shared the
  lifecycle and passed all checks.
- [Signal](cases/signal.txt) covers reentrant publication, subscriptions
  and removal. One focused answer compacted the active list while walking
  it and failed four checks.
- [Format](cases/format.txt) adds two readers and a custom decoder. All
  seven valid modules centralized range validation. They all rejected
  a valid sample with 5000 leading zeroes, hitting the interpreter's
  integer conversion limit. Current's second answer declined to produce
  a module in a read-only workspace. Under the plan it scores zero.
  This accounts for a large part of the observed spread.

Three probes added after reading answers were excluded from ranking.
[Retention](retention.py) found 100 out of 100 discarded keys still
reachable in each cache. [Receiver](receiver.js) found that ordinary
callbacks could modify their registration through JavaScript's receiver
in all eight modules. [Iteration](iteration.py) found that five of the
seven valid readers translated an iterator's TypeError instead of
propagating it. Only Strict trial 1 and Focused trial 2 preserved it.
Passing the primary checks leaves real defects.

## Final round

Both finalists passed 18/18 checks across two runs on the new
[history task](cases/history.txt). It tests edit isolation, validation,
undo/redo, bounded history, rollback and reentrant callbacks. The
[preselected tie-break](final-plan) favors Contract for its smaller
guide, 486 vs 631 tokens. That is a size advantage. This sample gives
little evidence of a behavioral difference between the finalists.

## Token accounting

| Guide, first four cases | Input | Cached part | Output |
|---|---:|---:|---:|
| Current | 110576 | 83072 | 1758 |
| Strict | 109832 | 80640 | 2067 |
| Focused | 109416 | 75776 | 2057 |
| Contract | 108648 | 87936 | 2132 |

The last four calls added 56344 input tokens (37888 cached) and 1882
output tokens. Across all 36 calls, 494816 input tokens included
365312 cached and 129504 uncached. Output totaled 9896 tokens.

Input includes CLI context and cached tokens. Guide sizes use tiktoken
o200k_base for comparison. Cache hit rates varied across runs.

## Reproduce

Codex CLI 0.177.3, gpt-6-luna with low reasoning. Each call had a
separate directory containing only the selected variant as AGENTS.md.
An isolated CODEX_HOME kept user instructions out. No tool calls were
recorded. The two trials reversed the order of the first three guides.
No code failures were retried. Prompts and primary tests were fixed
before their runs. The model never saw tests or other answers.

```sh
codex exec --ignore-user-config --ephemeral --skip-git-repo-check -s read-only \
  -m gpt-6-luna -c model_reasoning_effort=low --json -o "$answer" - < "$prompt"
```

[Runs](runs.jsonl) contain the source, case, variant, trial, usage and
checks. Treat answers as untrusted code. Review a selected answer and
save its source as candidate.py or candidate.js alongside the matching
checks in an isolated environment. The original runs used Python 3.14.10
or Node 26.15.0 inside read-only bubblewrap sandboxes without networking.
Run only the commands for that case.

| Case | Primary | Supplemental |
|---|---|---|
| cache | `python3 check.py Cache` | `python3 retention.py` |
| writer | `python3 check.py Writer` | |
| signal | `node check.js` | `node receiver.js` |
| format | `python3 check.py Format` | `python3 iteration.py` |
| history | `python3 history.py` | |

This measures small code-only answers on one model. It does not measure
repository navigation, tool use or long-term maintenance. Checks in a
case are correlated. The variants also differ in wording and length,
so these scores cannot isolate the effect of ordering.
