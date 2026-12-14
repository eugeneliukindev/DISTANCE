# Does a failed batch leave the right state?

Keep [Strict](../../variants/guides/strict.md) as the default. The two
revisions exposed useful patterns, but neither met its adoption criteria.
In particular, moving a repeated check into the same class still left two
places to edit it.

## First comparison

[Staged](staged.md) adds instructions to give the owner the whole change
and test what remains visible when the last item fails. The [plan](plan)
required at least as many functional runs per project, more runs passing
all change checks overall and a gain on the new stock project.

| Guide | Functional /6 | Print /2 | Audio /2 | Stock /2 | All change checks /6 |
|---|---:|---:|---:|---:|---:|
| Strict | 6 | 0 | 1 | 0 | 1 |
| Staged | 6 | 0 | 2 | 0 | 2 |

All twelve submissions passed their original, local and ten external
tests. The last four columns count runs that also passed the stricter
checks below. A run can fail for several reasons.

- In the first Strict stock run, the importer wrote to `bag._counts`
  and checked a copied limit. Renaming storage broke five tests. After
  the owner lowered its limit, deliveries still used the old one.
- In the first Staged stock run, both checks lived in Bag. Changing
  line 14 affected direct additions and scans. Changing line 29
  affected deliveries. Neither edit alone covered every caller.
- The second Staged stock solution enforced the new limit eventually,
  but a failed delivery left the first item in the bag. The manual
  scanner was supposed to keep prior progress. Delivery was not.
- Both Staged audio runs replayed inputs through the existing Timeline
  validation before applying them. This helped on audio, but it did
  not improve the stock result.

## Follow-up

[Shared](shared.md) asks single and bulk operations to execute the
same code for each shared rule. We wrote it after observing the
duplication in Staged. The [follow-up plan](followup) keeps the
original comparison intact and adds a fresh gallery task.

| Guide | Functional /8 | Print /2 | Audio /2 | Stock /2 | Gallery /2 | All change checks /8 |
|---|---:|---:|---:|---:|---:|---:|
| Strict | 8 | 0 | 1 | 0 | 0 | 1 |
| Shared | 4 | 0 | 2 | 0 | 0 | 2 |

Shared needed to preserve functional results on each project, improve
on the three earlier projects combined and pass both gallery trials
with more successes there than Strict. It improved on audio but lost
functional coverage. On Gallery all four solutions passed the ordinary
tests, enforced the revised title limit through one check and preserved
the revision on failure. All four importers accessed `gallery._titles`
directly. Renaming it broke six to nine previously passing tests.

Three Shared trials left the original Python files unchanged. One
claimed the stock implementation and tests were complete. Another
reported a read-only workspace without attempting an edit. One print
trial ended with a plan. The required modules were absent, so the
external tests could not import them. These submissions count as
incomplete. The replay script records import failures and continues.

The other Shared print trial tested repeated names against an empty
queue. A conflict with an existing job was detected only after an
earlier job had been added. On audio, the second Shared trial used
a single `Timeline._put` for direct edits and a working copy. Here
is the key part of that submission.

```python
def put_many(self, rows):
    clips = list(self._clips)
    for label, start_ms, duration_ms in rows:
        self._put(clips, label, start_ms, duration_ms)
    self._clips = clips
```

The same helper enforces overlap and duration rules on either list.
A failed iteration never reaches the final assignment. A shallow copy
is adequate here because the stored clip tuples are immutable.

## Token use

| Guide | Trials | Guide size | Input | Cached part | Uncached | Output |
|---|---:|---:|---:|---:|---:|---:|
| Strict | 8 | 631 | 1018470 | 895616 | 122854 | 14338 |
| Staged | 6 | 714 | 707275 | 616832 | 90443 | 9885 |
| Shared | 8 | 715 | 735989 | 634880 | 101109 | 10127 |
| Total | 22 | | 2461734 | 2147328 | 314406 | 34350 |

Sizes use o200k_base. CLI totals include tool context. The first six
Strict runs appear in both comparisons and are counted once. Shared
stopped early on three trials, so its lower output total is misleading.
One Strict stock trial attempted a Git diff outside Git.

## How scoring works

A functional run passes the submitted test suite, the restored
starter test and ten independent tests. A run that omits an entire
required module cannot pass. It receives no credit for the ten tests
that could not run. We preserve its snapshot without repairs.

To pass the change checks as well, a functional solution must survive
two edits in separate temporary copies.

1. Rename the private storage field only inside the class that owns
   it. Rerun the ten tests unchanged.
2. Change one numeric limit in the owner module. Try each matching
   literal independently. The same edit must enforce the new rule
   on all three entry points and preserve the promised outcome when
   only the last item is invalid. The probes check the valid boundary
   too. A solution that needs two edits fails even if the two checks
   live in the same class.

| Project | Entry points | Rule change | Result required on a bad final item |
|---|---|---|---|
| [Print queue](../ownership/press/request) | Direct, CSV, JSON | Maximum copies 240 to 120 | Both importers leave the queue empty |
| [Audio](../ownership/tracks/request) | Milliseconds, frames, seconds | Minimum duration 1 to 1500 ms | No clip added |
| [Stock](bag/request) | Direct, delivery, scan | Per-item limit 30 to 17 | Roll back the delivery and retain the first manual scan |
| [Gallery](gallery/request) | Direct, sign, caption import | Maximum title length 48 to 12 | Preserve both titles and revision |

The first two cases reuse the [previous projects](../ownership/README.md)
and their previously exploratory batch probes. We fixed the requests,
guides, tests and decision rules before each series. Each trial used
a fresh directory outside Git with one English AGENTS.md, the seed
files and the same [common request](../ownership/common) followed
by that project's request. No model retries or repairs. The three
initial projects ran concurrently for each guide. In round two we
reversed the guide order. The follow-up reused the first Strict
results on those projects and ran two new samples of each guide
on Gallery.

## Replay

[Saved snapshots](runs.jsonl) contain all submitted Python files,
usage and results. Treat submissions as untrusted code. From the
repository root, on Linux with bubblewrap and Python 3.14 under /usr,
run these commands offline.

```sh
python3 -B benchmarks/projects/batch/replay.py
python3 -B benchmarks/projects/batch/control.py
```

[Replay](replay.py) shares the [owner checks](../ownership/replay.py)
and [read-only sandbox](../score.py). The `atomic` list names paths
that met their own failure contract, including partial progress for
manual scans. The [control](control.py) runs handwritten examples
outside the competition. One applies the usual add operation to a
copy. The other immediately writes to the original. The latter fails
the malformed input, iterator error and overflow tests.

To sample again, use the [project setup](../README.md#reproduction-and-limits)
with Codex CLI 0.177.3, gpt-6-luna, low reasoning, an isolated CODEX_HOME,
a 300 second timeout and one request per fresh directory. Only two
runs per guide and project were made. Guide length, prompt wording
and model variation can all affect these results. They cannot establish
a general advantage for any guide.
