# Does more explicit API guidance help?

Keep [Architecture](../architecture/architecture.md). [Intent](intent.md)
made names, units, defaults and private access more explicit. It missed
all four adoption criteria in the [plan](plan). The combined score for
names, calls and encapsulation fell from 19 to 11.

| Metric | Architecture | Intent |
| --- | ---: | ---: |
| Working /10 | 8 | 4 |
| No production changes /10 | 2 | 5 |
| Names /10 | 6 | 4 |
| Call sites /10 | 5 | 4 |
| Composition /10 | 3 | 2 |
| Dependency direction /10 | 8 | 3 |
| Encapsulation /10 | 8 | 3 |
| One edit in the owner /10 | 3 | 2 |
| Total /100 | 65 | 34 |
| Mean among working solutions /10 | 8.13 | 8.50 |
| Production lines added + removed | 207 | 155 |
| Uncached input tokens | 127807 | 97633 |
| Output tokens | 9556 | 7318 |

Each cell below gives trial 1 and trial 2, each out of 10.

| Task | Architecture | Intent |
| --- | --- | --- |
| [Clip](../design/clip/request) | 7, 8 | 0, 8 |
| [Mixer](../design/mixer/request) | 10, 0 | 0, 0 |
| [Bag](../batch/bag/request) | 0, 7 | 0, 10 |
| [Parcel](../architecture/parcel/request) | 8, 9 | 0, 6 |
| [Roster](roster/request) | 8, 8 | 10, 0 |
| Round total /50 | 33, 32 | 20, 14 |

Seven zeros came from untouched production files. R04 changed the code
but failed the hidden Bag checks. Its scanner unpacks rows without first
checking their shape. A missing row raises TypeError instead of ValueError.
All four working Intent solutions earned both naming and call points.
These are different subsets of tasks. Two trials per task cannot establish
a naming advantage or explain why sessions ended without edits.

## What the new task caught

R03 and R16 both offered a clear group operation, join_all. Both copied
the capacity check from join. The [behavior tests](roster/checks.py)
passed, but reducing the capacity from 12 to 3 in just one place left
a path accepting too many members. R01 used join on a temporary roster
and published the additions after validation. The same [change
probe](roster/probe.py) passed with one edit.

## Reproduce

Run from this directory on Linux with Python 3 and bubblewrap.

```sh
python3 -B -m unittest -v
python3 -B replay.py
```

Replay uses the saved [files and usage](runs.jsonl) and the [review](review.json).
It makes no model calls. One reviewer scored shuffled production changes
before revealing guide assignments. The [rubric](../architecture/plan)
awards four points for behavior and six for architecture. A failed
solution gets zero. The three manual marks cover names, calls and
composition. The remaining checks use imports, access to private state,
storage renames where applicable and a single literal edit. These probes
cover selected changes. Roster checks exercise direct join and both
clients. The choice of public group method is reviewed manually.

For fresh samples follow the [architecture setup](../architecture/README.md)
with the two guides above (579 and 606 o200k_base tokens), Codex CLI
0.177.3, gpt-6-luna at low effort and a 240 second timeout. Use the
[common prompt](../transfer/common) followed by each linked request and
copy its sibling base files into a fresh directory. Launch four sessions
at a time in roster, mixer, parcel, clip, bag order. Alternate the first
guide for each task, starting with Architecture and reversing in round
two. No retries. These are fresh draws, including the control.
