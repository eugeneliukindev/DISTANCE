# Which paragraph changes help DISTANCE?

Keep the [original guide](base.md). The [naming edit](finalist.md)
was the only candidate to clear the first-round thresholds. It
finished behind the original on both two-step projects.

| Validation measure | Original | Naming edit |
| --- | ---: | ---: |
| Complete sequences /4 | 2 | 0 |
| Fully passing final snapshots /4 | 2 | 0 |
| Clean steps /8 | 5 | 0 |
| Original and hidden checks /120 | 115 | 108 |
| Earlier checks lost on step two | 0 | 0 |
| Successful lower-limit edits on passing steps | 2 | 0 |
| Final Desk snapshots passing both limit changes /2 | 0 | 1 |
| Production lines added + removed | 396 | 397 |
| Output tokens | 15439 | 16550 |

The naming edit produced standard_price_cents where both original
trials used standard_price. It also left the original shipping and
total stubs in place above new definitions. Python used the later
definitions and the tests passed. The supplemental audit found five
such stubs in three first-round solutions and none in validation.

Both finalist Desk trials failed to reject invalid moves as specified.
In the first Tiles trial both guides mishandled nested loads. The
finalist also retained removed keys. One finalist Desk snapshot passed
the two limit changes despite failing the invalid move test. The
original still needs work on localizing shared rules.

These results apply to the sampled sessions. The screen favors three
small Python tasks and uses one subjective review. The second round
uses other projects with more prescribed APIs. It tests transfer to
larger changes and cannot establish that the naming advice caused the
failures. Only one alternative per paragraph was tested.

## One paragraph at a time

We tested every prose paragraph with one replacement. No variant
changed the headings, order or other paragraphs. The [plan](plan)
was fixed before sampling. The three tasks were [Mixer](../design/mixer/request),
[Bag](../batch/bag/request) and [Parcel](../architecture/parcel/request).
Each task has a maximum of 10 points.

| Paragraph | Mixer | Bag | Parcel | Total /30 | Working /3 | Owner edits /3 | Composition /3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline 1 | 10 | 6 | 9 | 25 | 3 | 2 | 2 |
| Baseline 2 | 0 | 8 | 9 | 17 | 2 | 2 | 2 |
| purpose | 7 | 0 | 9 | 16 | 2 | 1 | 1 |
| calls | 0 | 8 | 0 | 8 | 1 | 1 | 1 |
| names | 10 | 8 | 6 | 24 | 3 | 2 | 2 |
| depth | 10 | 0 | 8 | 18 | 2 | 2 | 1 |
| restraint | 10 | 8 | 6 | 24 | 3 | 1 | 1 |
| owner | 0 | 8 | 9 | 17 | 2 | 1 | 0 |
| private | 8 | 10 | 6 | 24 | 3 | 1 | 1 |
| direction | 7 | 10 | 6 | 23 | 3 | 1 | 1 |
| boundary | 10 | 7 | 0 | 17 | 2 | 2 | 1 |
| failure | 0 | 10 | 6 | 16 | 2 | 1 | 1 |
| change | 7 | 8 | 5 | 20 | 3 | 1 | 1 |
| verify | 0 | 8 | 10 | 18 | 2 | 2 | 2 |

Each single change had only one trial per task. The spread between
baseline trials (17 to 25) exceeds the difference between the top
score and the baseline mean (24 vs 21). Ranking all twelve replacements
on this sample alone would be unreliable.

Names, restraint and private tied on points. Only names matched the
baseline mean of two successful rule changes in the owner. Its new
wording asks the agent to read the name with its receiver, drop repeated
words and make result units clear. Compared with the baseline, the
[finalist](finalist.md) grew from 579 to 580 o200k_base tokens. All
combinations of up to three edits fit in 607 tokens.

One reviewer saw shuffled production changes without guide labels.
The three bits in each review are names, ordinary calls and composition.
The [rubric](../architecture/plan) also awards points for dependency
direction, encapsulation and changing one rule in one place. A working
submission earns four points before these six checks. Failed behavior
or local tests score zero. Of nine zeros, six left production unchanged.
For runs 03 and 23 the evaluator added an empty tests/__init__.py
in the disposable copy so unittest would discover the nested suite.
The saved solutions are unchanged.

The [full output](results.txt) includes changed production lines,
new test names and one-line forwarding functions with unchanged
positional arguments. These are diagnostics. A forwarder can be
useful, and few changed lines can mean an unfinished task.

## Validation criteria

[Validation](validation.order) uses two new trials each of
[Tiles and Desk](../evolution/README.md) per guide. The model extends
its own work. Both steps must pass the local suite, original tests and
hidden checks to count as a complete sequence. The second step includes
all earlier external checks, so the 120 observations are correlated.

The finalist needs more complete sequences, no fewer clean final
snapshots, no more lost checks, no fewer total checks and no fewer
successful lower-limit edits on externally passing Desk snapshots.
We also compare how often the same owner location in final Desk
can change the time limit to both 200 and 1000 seconds in separate
copies. The finalist must match or beat the baseline here too.

We added [a stub audit](audit.py) after seeing a duplicate definition.
It checks for a function raising NotImplementedError hidden by a later
definition of the same name in the same scope. The audit has no weight
in the selection rule.

## Run offline

From this directory on Linux with Python 3.10+ and bubblewrap, run

```sh
python3 -B -m unittest -v
python3 -B evaluate.py
python3 -B audit.py
```

The evaluator reads [first-round solutions](screen.jsonl),
[review marks](review.json) and [two-step solutions](validation.jsonl).
No model calls are needed. To print a particular wording, run
`python3 generate.py owner` or pass multiple paragraph names.
The [baseline](base.md) and [alternatives](edits.json) are ordered by
paragraph. Each variant keeps all headings and all other paragraphs.

For new samples use the [first-round order](order) and
[validation order](validation.order). Each row specifies guide, project
and trial. Use five workers for the first round and four for validation.
Copy the project's base Python files and a single AGENTS.md to a fresh
directory. Append the request to [common](../transfer/common). Follow
the [architecture setup](../architecture/README.md) using Codex CLI
0.177.3, gpt-6-luna at low effort and a 360 second timeout. A second
step starts in a fresh ephemeral session with the actual files from
the first step. No feedback from hidden checks and no model retries.
