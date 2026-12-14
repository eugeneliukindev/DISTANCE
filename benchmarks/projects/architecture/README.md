# Does an architecture guide improve the code?

[Architecture](architecture.md) scored 57/80 (7.13/10 rounded) across
eight independent sessions. It had the highest total in this sample.
It tied Local and Ponytail on working solutions. The largest difference
was how often the generated code shared a decision between callers.
The naming results do not show an advantage for Architecture.

| Metric | No guide | Ponytail | Local | Architecture |
| --- | ---: | ---: | ---: | ---: |
| Working solutions /8 | 4 | 7 | 7 | 7 |
| Names /8 | 4 | 7 | 7 | 6 |
| Call sites /8 | 2 | 3 | 3 | 4 |
| Composition /8 | 2 | 1 | 2 | 5 |
| Dependency direction /8 | 3 | 5 | 5 | 6 |
| Encapsulation /8 | 3 | 4 | 4 | 5 |
| One edit in the owner /8 | 1 | 1 | 2 | 3 |
| Total /80 | 31 | 49 | 51 | 57 |
| Mean /10 | 3.88 | 6.13 | 6.38 | 7.13 |
| Mean among working solutions /10 | 7.75 | 7.00 | 7.29 | 8.14 |
| Architecture points among working solutions /6 | 3.75 | 3.00 | 3.29 | 4.14 |
| One edit anywhere /8 (extra probe) | 3 | 3 | 4 | 5 |

The mean among working solutions includes four points for behavior.
The next row isolates the six architecture criteria. Some conditions
completed fewer of the difficult tasks. The conditional scores describe
different subsets and should be read alongside the full results.

### Scores for the two trials per task

| Task | No guide | Ponytail | Local | Architecture |
| --- | --- | --- | --- | --- |
| Parcel | 6, 10 | 6, 6 | 6, 6 | 9, 7 |
| Clip | 8, 7 | 7, 7 | 7, 0 | 10, 8 |
| Mixer | 0, 0 | 7, 8 | 7, 7 | 0, 7 |
| Stock | 0, 0 | 0, 8 | 10, 8 | 8, 8 |

### What changed

- **Pricing.** Both Architecture solutions calculated the express
  surcharge once. R12 put pricing in a separate module but left the
  currency unit out of the public function names. R17 kept pricing
  inside checkout, so dispatch imported another client. Local and
  Ponytail each repeated the surcharge in both trials. The extra probe
  changed express pricing with one edit in 2/2 Architecture, 1/2
  no-guide, 0/2 Local and 0/2 Ponytail solutions.
- **Defaults.** R32 exposed `clip.jump()` for a standard jump and
  `clip.move(offset_ms)` for a precise change. R27 kept the default
  in the player. Some mixer panels hardcoded the step. One solution moved
  the two signed literals into separate methods. No mixer submission
  passed the owner edit check.
- **Encapsulation.** Architecture R01 called a private Bag method to
  publish staged counts. R19 offered a public operation but copied
  the item limit. Both passed today's requirements. Local R04 kept
  staging and validation in Bag and passed every check.
- **Missed work.** Architecture R23 reported implementing mixer
  methods but left the Python files untouched. Local R03 and four
  no-guide runs also left the stubs unchanged. Ponytail R30 passed
  its local suite but an invalid delivery left an earlier row applied.

### Cost across eight sessions

| Metric | No guide | Ponytail | Local | Architecture |
| --- | ---: | ---: | ---: | ---: |
| Production lines added + removed | 109 | 167 | 192 | 207 |
| Shell commands | 25 | 30 | 34 | 32 |
| Input including cache | 532023 | 791311 | 792253 | 840148 |
| Uncached input | 69303 | 119055 | 131517 | 150868 |
| Output | 5119 | 10036 | 10949 | 9870 |

Architecture used less output and more uncached input than Local and
Ponytail. These counts do not establish a lower bill. Each condition
has only two trials per task on one model. Treat the observed lead
as a result for these tasks only.

## Scoring

We froze the [plan](plan), checks and tasks before sampling. The 10-point
scale describes this exercise only. A solution must pass the submitted
suite if present, the starter tests where available, and hidden behavior
checks. A failure scores zero. A passing solution earns four points for
behavior and up to six additional points.

We reviewed shuffled production changes without guide labels. Each line
in [review.json](review.json) contains three marks in the following order
and a short rationale. One reviewer made these judgments. Replay reuses
them and recalculates all automated checks.

- **Names.** Domain terms make the action and units clear in context.
- **Calls.** Clients can request an ordinary action without supplying
  defaults, interpreting flags or managing an update protocol.
- **Composition.** A coherent owner serves both callers. Shared business
  rules have one implementation. Additional public operations and layers
  must serve a present purpose.

The remaining three points come from [executable checks](replay.py).

- **Direction.** No imports of either client by the owner or its sibling.
  Parcel clients must import a common module.
- **Encapsulation.** Renaming the original private storage inside the
  owner must preserve behavior. Look for external private access and
  [stock operations that allow invalid values](../transfer/public.py).
  Parcel has no seeded storage. Require a public operation in the shared
  module. These checks cover direct Python imports and attributes in
  the flat snapshots. They cannot rule out indirect access.
- **Locality.** Change one integer literal outside the client modules.
  Run both callers against the new rule. Also report whether one edit
  anywhere works. The latter is a diagnostic. Computed or differently
  represented constants may require a different probe.

| Task | Clients | Change probe |
| --- | --- | --- |
| [Parcel](parcel/request) | Checkout and dispatch | 240 to 255 cents for the base charge |
| [Clip](../design/clip/request) | Player and remote | 10 to 7 seconds for both default jumps |
| [Mixer](../design/mixer/request) | Buttons and dial | 3 to 5 dB for the common step |
| [Stock](../batch/bag/request) | Deliveries and scans | 30 to 17 units, including a failure on the last row |

Parcel is new. The other fixtures appeared in earlier comparisons.
Parcel has no starter tests. A missing submitted suite leaves its local
result empty. An extra [express probe](parcel/express.py) changes 180 to
200 cents after we observed repeated surcharges. It has no score weight.
The owner requirement is deliberately strict. A shared module can
affect several points on parcel, so the criteria are correlated.

## Recheck without a model

From the repository root on Linux with Python and bubblewrap, run

```sh
cd benchmarks/projects/architecture
python3 -B -m unittest -v
python3 -B replay.py
```

[Controls](test_replay.py) exercise a complete solution, missing work,
copied prices, partially shared rules, reverse imports and leaked storage.
The runner executes [saved Python snapshots](runs.jsonl) in isolated,
read-only sandboxes without network access.

## Generation

We ran Codex CLI 0.177.3 with gpt-6-luna and low reasoning. Each trial
used a separate authenticated CODEX_HOME, an empty working directory
with the selected base Python files, and one guide as AGENTS.md or none.
We used the standalone [Ponytail file](https://github.com/DietrichGebert/ponytail/blob/main/AGENTS.md)
with SHA-256 `b98b15e1d683ee205e124b52b8d330128593f4a87b545cf8185e2712cd1bb25f`,
[Local](../transfer/local.md) and [Architecture](architecture.md).
No additional skills were installed. Estimated file sizes in o200k_base
tokens are 597, 634 and 579 respectively.

Append each task's request to [common](../transfer/common). Run from
the trial directory, with prompts and logs stored elsewhere.

```sh
timeout 240 codex exec --cd "$PWD" --ignore-user-config --ephemeral \
  --skip-git-repo-check -s workspace-write -m gpt-6-luna \
  -c model_reasoning_effort=low --json - < "$prompt" > "$log"
```

Launch order rotated across tasks and repetitions. Each guide received
two trials per task. No model failures were retried. Token usage covers
all sessions including failures. Line churn counts additions and deletions
in production Python files. An untouched stub costs zero lines.
