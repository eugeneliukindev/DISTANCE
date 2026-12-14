# Which wording helps with code design?

We compared [the starting guide](guides/current.md) with three edits.
[Owner](guides/owner.md) asks the agent to reuse the decision that
enforces a rule. [Depth](guides/depth.md) asks it to compare calls,
count what callers have to know and name actions in context.
[Both](guides/both.md) combines those edits. The interface comparison
and deletion test draw on [Codebase Design](https://github.com/mattpocock/skills/blob/main/skills/engineering/codebase-design/SKILL.md).

## First round

One independent session per task and guide. Each column has 50 possible
points. The [plan](plan) ranks candidates before testing the winner on
new tasks.

| Task or metric | Current | Owner | Depth | Both |
| --- | ---: | ---: | ---: | ---: |
| Roster | 8 | 9 | 10 | 8 |
| Mixer | 0 | 9 | 10 | 8 |
| Parcel | 6 | 6 | 5 | 9 |
| Clip | 8 | 8 | 0 | 7 |
| Bag | 7 | 6 | 0 | 10 |
| Total | 29 | 38 | 25 | 42 |
| Working /5 | 4 | 5 | 3 | 5 |
| One edit in owner /5 | 0 | 2 | 2 | 2 |
| Mean on passes /10 | 7.25 | 7.60 | 8.33 | 8.40 |
| Main guide tokens (o200k_base) | 579 | 604 | 595 | 620 |

Both put parcel pricing in a shared module. A single price edit reached
both clients. It also kept the stock limit inside Bag. It still copied
the membership limit in Roster and the skip interval in Clip. On Clip
the starting guide scored one point higher. All three zeros were
unchanged production files.

## New tasks

Both and Current tied. The plan required a higher total in each round,
so the starting AGENTS.md stays in place. The [combined candidate](guides/both.md)
is available for further trials. The two values per task are separate sessions.

| Task | Current | Both |
| --- | ---: | ---: |
| [History](history/request) | 0, 8 | 8, 0 |
| [Labels](labels/request) | 10, 10 | 10, 10 |
| Total /40 | 28 | 28 |
| Working /4 | 3 | 3 |
| One edit in owner /4 | 2 | 2 |
| Output tokens | 3156 | 3735 |

Both working history solutions exposed record_many and copied the rule
that keeps the last 20 entries. Changing the cap to 3 required two edits.
The other two sessions left history unchanged. Every labels solution
changed the default width for both callers with one edit and preserved
explicit widths. With only two new tasks the tie leaves considerable
uncertainty. The two edits also bundle several phrasing changes, so the
first round cannot isolate the effect of any single sentence.

## Reproduce

Run from this directory on Linux with Python 3 and bubblewrap.

```sh
python3 -B -m unittest -v
python3 -B replay.py
```

Replay reads saved [first-round files](screen/runs.jsonl) and
[validation files](validation/runs.jsonl). Each folder includes review.json.
A single reviewer scored shuffled production changes for naming, calls and
composition before revealing guide labels in each round. The other three
points cover dependency direction, encapsulation and one rule change.
Behavior earns four points. A failed submission gets zero. See the
[rubric](../architecture/plan) and [roster checks](../interfaces/plan).
The probes cover particular changes and only exercise the specified client
calls. They cannot establish that every public entry is safe on its own.

For fresh trials follow the [architecture setup](../architecture/README.md)
using the four files under guides, Codex CLI 0.177.3, gpt-6-luna at low
effort and a 240 second timeout. Each fresh workspace gets one AGENTS.md,
the Python files under the task's base directory and a prompt combining
[common](../transfer/common) with its request. Run four sessions at a time.
Use roster, mixer, parcel, clip, bag order, rotating the four table columns
left one place after each task. In validation start history with Current
and labels with Both, reversing order in trial two. No retries.
