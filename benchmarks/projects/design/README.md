# Designing the API from the caller's side

Keep [Local](../transfer/local.md) as the default. [Calls](calls.md)
gave the clearest ordinary calls in this sample but lost a functional
submission. It is an alternative standalone guide. The original Local
and the two later candidates were compared on the same ten requests.

| Guide | Working /10 | Names /6 | Calls /6 | Abstraction /6 | Encapsulation /6 | API /24 | Stock and playlist /4 | Output tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Local | 10 | 6 | 2 | 4 | 6 | 18 | 1 | 13180 |
| Calls | 9 | 6 | 5 | 5 | 6 | 22 | 1 | 13980 |
| Core | 7 | 3 | 2 | 1 | 3 | 9 | 1 | 10962 |

The API score covers board, clip and mixer only. All three guides
still struggled with ownership on stock and playlist. The encapsulation
column alone cannot establish that a guide protects every boundary.

### What changes in code

Both Local mixer solutions made the panel call `mixer.change_db(3)`
and `mixer.change_db(-3)`. Both Calls solutions exposed `mixer.louder()`
and `mixer.quieter()`. Only one stored the step once. The other moved
both literals into the owner. The single-edit test caught the difference.

The board produced almost identical names across working solutions,
including `board.move_up(card)`. We found no naming advantage over Local.
One Calls playlist solution treated a returned list as a Show and called
`combined.cues()`. The missing method broke successful loads. The same
solution reached into private storage. This is a failure in one trial,
not evidence that the guide causes this error.

### Selection history

The [initial plan](plan) required a strict API gain without losses in
names, encapsulation, functionality or earlier architecture checks.
Across eight sessions each, Design and Local both passed 8/8 functional
tasks. Design passed 2/4 earlier change probes against Local's 1/4 but
scored 13/16 on the API review against 14/16. Design had more readable
calls and repeated the same interval in two implementations.

The [follow-up](followup) added the mixer task. The [last revision](core.md)
kept more of Local's original structure and ran under the [same criteria](final-plan).
Three Core submissions left the starting stubs unchanged. All are counted
as failures. [Snapshots](core.jsonl) and [marks](core-review.json) include
those results. This is tuning on familiar tasks. We did not repeat failures
or remove them from the table. The two comparisons reuse Local results.

## How to read the scores

We fixed the [rubric](plan) before launching sessions. For the two new
tasks we reviewed production diffs under shuffled IDs without guide
labels. Each solution can earn one point for each of four properties.

- **Names.** Read the verb and argument names in their enclosing scope.
  Units must be clear when the caller supplies a time.
- **Calls.** Read both clients. Can a new caller perform the common
  action without knowing a hidden number, mode or sequence?
- **Abstraction.** Look for one owner of each decision. Count repeated
  defaults as separate decisions even when the values currently match.
- **Encapsulation.** Check private access, dependency direction and
  invariants. Rename each original private field in its owner and rerun
  the starter and external tests.

[Review notes](review.json) store the four marks in that order. A failed
behavioral submission earns zero API points. Naming and abstraction are
judgments by one reviewer. The tests do not decide whether a name sounds
natural. Separate submissions can reasonably choose the same interface.

The [board](board/request) has a keyboard shortcut and a menu. The
[clip](clip/request) has a player and a remote. The requests give the
client signatures and leave the owner's API open. The [stock](../batch/bag/request)
and [playlist](../transfer/cues/request) tasks reuse the previous
[behavior and change probes](../transfer/README.md), including the check
for new public methods that admit invalid state. They test earlier weak
spots and are scored separately from the API review.

## Follow-up

[Calls](calls.md) asks the agent to read the common call and its
alternatives together and change a default in one place. The
[follow-up plan](followup) repeats all four tasks with Calls and reuses
the first eight Local sessions. Only [mixer](mixer/request) is fresh.
Both guides get two mixer sessions. Design is excluded from that comparison.

A [separate probe](mixer/probe.py) checks whether changing one occurrence
of 3 to 5 in Mixer changes both buttons, with a dial operation between
them. Each integer literal is tried independently. The probe assumes an
integer literal inside mixer.py. A different representation would need
a different probe. Its result gates the abstraction point. The remaining
marks use the same rubric. The reviewer knew which guide was on the
repeat tasks. Mixer labels stayed hidden until marking.

[Follow-up snapshots](more.jsonl) and [marks](more-review.json) are
separate from the initial comparison.

## Recheck the comparison

From the repository root on Linux with Python and bubblewrap, run

```sh
cd benchmarks/projects/design
python3 -B -m unittest -v
python3 -B replay.py
```

[Replay](replay.py) runs [saved solutions](runs.jsonl) in read-only
sandboxes with networking disabled. It checks the matrix, test suites,
storage renames and prior architecture probes, then applies the recorded
review marks. [Controls](test_design.py) include a working implementation
that leaks storage and a check of the selection rule.

For new trials, copy each task's base Python files into a separate empty
directory with either [Local](../transfer/local.md) or the selected candidate, [Design](design.md) or [Calls](calls.md),
as AGENTS.md. Append the request to [common](../transfer/common).
Use Codex CLI 0.177.3 with a separate authenticated CODEX_HOME, keeping
the prompt and log outside the working directory.

```sh
timeout 240 codex exec --cd "$PWD" --ignore-user-config --ephemeral \
  --skip-git-repo-check -s workspace-write -m gpt-6-luna \
  -c model_reasoning_effort=low --json - < "$prompt" > "$log"
```

Alternate launch order across tasks and repetitions. The sample contains
two trials per condition per task. It cannot establish a stable ranking
across languages or a general token cost.

## Optional skill checks

The main comparison used no skills. We separately tried the updated
[distance-check](../../../skills/distance-check/SKILL.md) with Local on
two saved examples, the playlist loader (f) and the duplicated mixer
step (k). The first two review sessions mentioned the skill by name.
Neither log showed the file being read. The playlist review wrongly
claimed the duration check was missing and missed the list error.

Two more read-only sessions specified the skill file path and asked
for a concrete input trace. Both logs showed the file being read.
The playlist review found the list error and private write. Neither
mixer review identified the duplicated step. The executable step probe
caught it. These four review sessions are separate from generation and
their prompts differed, so they cannot isolate a skill effect.
