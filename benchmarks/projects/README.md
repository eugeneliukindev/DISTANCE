# Two changes to the same project

The [follow-up comparison](extensions/README.md) gives every guide the same
starting code for a third change and runs each task twice.

Does a guide help an agent leave code ready for the next change? We compared
[Contract](../variants/guides/contract.md), [Strict](../variants/guides/strict.md)
and no AGENTS.md. All three kept the ordinary Codex system instructions.

Each project started from identical files for each guide. In each session
the agent could read files, edit the project, write tests and run commands.
The second request started in a fresh session with the first session's
files, including its tests. There was no manual repair, conversation
history or feedback from the external checks between requests.

## Tasks

- [Tiles](cases/tiles/base) is a five-file Python map viewer. The
  [first request](cases/tiles/1.txt) covers reentrant single and batch loads,
  invalidation, retention of discarded keys and one-shot input.
  The [second](cases/tiles/2.txt) adds per-map invalidation through the
  store, cache and view, including failures after partial work. Inspired
  by Pashe, this is a standalone exercise with a different API.
- [Board](cases/board/base) is a six-file JavaScript card editor. The
  [first request](cases/board/1.txt) covers atomic commands, paste, duplicate,
  input validation, isolated snapshots and notifications.
  The [second](cases/board/2.txt) adds renaming, file migration and FIFO
  notification delivery during nested edits, including listener errors.

## Results

The [plan](plan) ranks complete project sequences first, then final checks,
then initial checks. A complete sequence passes the original and hidden
checks at both stages. A repeated check can fail twice for the same bug.
Extra probes and the agent's own tests are reported separately.

| Guide | Tiles 1 /14 | Tiles 2 /20 | Board 1 /13 | Board 2 /19 | Complete /2 | Final /39 | Extra /4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| None | 11 | 20 | 13 | 18 | 0 | 38 | 4 |
| Strict | 14 | 20 | 13 | 19 | 2 | 39 | 2 |
| Contract | 13 | 19 | 12 | 18 | 0 | 37 | 3 |

## Size and usage

| Guide | Tiles step 2 lines | Board step 2 lines | Input | Cached part | Uncached | Output |
|---|---:|---:|---:|---:|---:|---:|
| None | 85 | 56 | 678379 | 593792 | 84587 | 10552 |
| Strict | 49 | 63 | 1088303 | 968704 | 119599 | 15443 |
| Contract | 19 | 56 | 723879 | 619008 | 104871 | 9207 |
| All | | | 2490561 | 2181504 | 309057 | 35202 |

## Interpretation

Strict passed all 66 primary checks, including the repeated ones. Contract
and the control each passed 62. All 12 snapshots passed their own test
suites on replay. The first control run on Tiles left an incomplete change
and added no tests. The next session repaired those bugs without receiving
the external scores. A missing AGENTS.md did not prevent that recovery.

- Strict added a Tiles test expecting a nested load started *after* a
  successful invalidation to remain uncached. The implementation then
  blocked that fresh write. Both [additional cache probes](checks/tiles/probe.py)
  exposed this assumption. Older work must be blocked. Fresh work should
  still populate the cache.
- Contract retained removed keys in a version table even after the last
  active load had ended. Board also notified listeners when several
  commands returned the list to its initial state. Both defects survived
  step two. The [rename probe](checks/board/probe.js) exercises the same
  bug with a new command. Contract also left inactive subscriptions in
  the listener array, retaining their callbacks.
- With no guide, Board attached later errors to `errors` instead of
  `secondary`. Its tests accepted the wrong field.
- In the second change, Strict and Contract passed all 13 new checks,
  while the control passed 12. The two guides differed on inherited
  behavior. All three kept version-specific field names in the file
  module. Contract changed 75 production lines in step two across both
  projects, Strict changed 112 and the control changed 141.

On this sample Strict led the preselected measure. Extra probes narrow
that lead and show why a test written by the same agent can reinforce an
incorrect assumption. Always pair the case a rule should reject with
the closest case it should still allow. Keep the existing default while
evidence is limited to these two sequences.

## Reproduction and limits

Codex CLI 0.177.3, gpt-6-luna, low reasoning, one two-step sequence per
project and guide. Agents ran in separate disposable directories outside
Git. An isolated CODEX_HOME kept personal instructions out. Copy the
base files to a new directory, add the chosen guide as AGENTS.md or omit
it for the control. From there run the command below twice, setting the
absolute path variables for each request. Preserve the working directory.
Use a sandbox suitable for untrusted code.

```sh
cat "$common" "$request" | codex exec --ignore-user-config --ephemeral \
  --skip-git-repo-check -s workspace-write -m gpt-6-luna \
  -c model_reasoning_effort=low --json - > "$log"
```

[Common instructions](common) and project prompts were identical across
guides. Each project's original checks and extension checks were fixed
before its runs. The two probe files were added afterward. Original
tests were restored for external scoring. On Board the v1-only output
check applies at step one, then v2 output and backward reads are required.

[Saved runs](runs.jsonl) contain candidate source and tests after each
step, measured usage, scores and per-file line changes. Treat the code
as untrusted. To replay locally without a model, use `python3 score.py`
in this directory on Linux with bubblewrap, Python 3.14 and Node 26
under /usr. The scorer uses disposable read-only sandboxes without
networking. Review any new samples before running them.

Production churn counts additions plus deletions from the preceding
snapshot using unified diffs, excluding tests. It includes any fixes for
earlier defects. A small change that leaves a bug earns no quality bonus.
The cases are compact synthetic projects. One run cannot separate guide
effects from model variation. These results say little about larger
repositories, other models or changes spanning months.
