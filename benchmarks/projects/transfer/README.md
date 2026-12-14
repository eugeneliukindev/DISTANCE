# When does Codex use an architecture skill?

Use [Local](local.md) as the default AGENTS.md. Keep the optional
[distance-check](../../../skills/distance-check/SKILL.md) skill available
for explicit use. The primary comparison passed the [selection rule](plan).
Local completed more work and used more tokens than Strict. It still
missed an important validation gap.

| Total across eight sessions | Strict | Local | Skill | Hybrid |
| --- | ---: | ---: | ---: | ---: |
| Functional passes / 8 | 6 | 8 | 5 | 8 |
| Architecture passes / 6 | 1 | 5 | 0 | 4 |
| Faults detected / 6 | 0 | 3 | 0 | 1 |
| Existing behavior left untouched / 2 | 2 | 2 | 2 | 2 |
| Skill reads on feature tasks / 6 | - | - | 0 | 3 |
| Skill reads on verification tasks / 2 | - | - | 0 | 0 |
| Shell commands | 29 | 33 | 17 | 36 |
| Uncached input tokens | 103132 | 139492 | 58708 | 132543 |
| Output tokens | 6498 | 9477 | 3865 | 10982 |

The standalone skill showed no file reads. The short guide prompted
reads on both stock runs and one playlist run. Both explicit controls
read the skill, passed functional and architectural checks and caught
the injected fault. They used 3701 output tokens in total. These two
sessions cannot establish how reliable explicit invocation is. We did
not test Local and the skill together.

## What the scores miss

- Local passed both architecture checks on fares and both on playlists.
  One stock importer still wrote directly to private storage. Its tests
  missed the injected capacity error in both stock runs. The tests
  caught both fare errors and one playlist error.
- After inspecting the first Local playlist result we added a separate
  [public API probe](public.py). A new replace_cues method accepted 91
  seconds, zero and True. Renaming storage and changing the rule through
  the required paths had both worked. Counting this extra defect reduces
  Local to 4/6, tied with Hybrid. The original selection scores stand.
  This probe tries a few invalid values on new single-argument methods.
  It cannot establish that every public operation preserves the rules.
- Strict missed one fare implementation and left one stock test failing.
  That test supplied a two-field row to a three-field delivery operation.
  All hidden stock tests passed in that session. The standalone skill
  missed both fare implementations and one stock implementation.
  Comparing total tokens alone rewards incomplete solutions.

## Setup and scoring

The [plan](plan) was frozen before sampling. The primary comparison
pairs [Strict](../../variants/guides/strict.md) and [Local](local.md).
Two exploratory conditions place the [original distance-check](original-skill/SKILL.md)
in the project's .agents/skills directory. Skill uses it alone. Hybrid
also installs [short.md](short.md) as AGENTS.md. All prompts omit the
skill name except for the separate [explicit check](control).

Estimated sizes with o200k_base are 631 tokens for Strict, 634 for Local,
110 for Short and 322 for the whole skill file. An available skill also
has a discovery cost. A read means a completed tool call returned the
heading inside SKILL.md. This records evidence of reading the file.
It cannot prove how the model used the guidance.

| Task | Behavior | Architecture | Fault injected into working solutions |
| --- | --- | --- | --- |
| [Stock](../batch/bag/request) | One delivery or incremental scans | Rename storage, lower 30 to 17, fail the last row | Reject a delivery at exactly 30 |
| [Playlist](cues/request) | Convert milliseconds, keep partial changes invisible | Rename storage, lower 90 to 40, fail the last row | Reject a playlist at exactly 90 |
| [Fares](rate/request) | Format one fare, sum a stream | Change the cap from 750 to 510 cents in one place | Charge one cent too much at six zones |
| [Existing behavior](noop/request) | Check pagination | Compare Python files byte for byte | None |

A functional pass requires the submitted suite, starter suite and hidden
tests to pass. Architecture credit requires a functional pass and all
relevant probes. Direct imports of the caller by the owner and access
to private attributes on objects other than self are flagged in the
specified modules. These structural checks miss dynamic references.
The limit probe edits one literal in the owner at a time. Moving the
limit into another module would require a manual review of the probe.
For each injected fault, the original tests must still pass and hidden
tests must fail. Credit requires the submitted suite to fail too.
Incomplete submissions get zero credit. No retry replaces a failed run.

## Recheck locally

From the repository root on Linux with Python and bubblewrap, run

```sh
cd benchmarks/projects/transfer
python3 -B -m unittest -v
python3 -B evaluate.py
```

[Evaluator tests](test_transfer.py) cover missing code, copied rules,
private access, reverse imports, the selection rule and a public setter
that accepts invalid data. [Replay](evaluate.py) executes the Python
snapshots from [runs.jsonl](runs.jsonl) in the existing read-only sandbox
with networking disabled. No model is needed for either command.

For a new sample use a fresh working directory per session. Copy only
the base Python files from the task directory. Stock uses [bag](../batch/bag/base)
and pagination uses [small](../small/base). Install the guide and skill
for the condition as described above. Concatenate [common](common) with
the request. For explicit controls prepend the line
`Use $distance-check for this task.` Use Codex CLI 0.177.3, a separate
authenticated CODEX_HOME per run, and keep prompts and logs outside
the working directory.

```sh
timeout 240 codex exec --cd "$PWD" --ignore-user-config --ephemeral \
  --skip-git-repo-check -s workspace-write -m gpt-6-luna \
  -c model_reasoning_effort=low --json - < "$prompt" > "$log"
```

Each of the four conditions ran twice on each task in rotating order.
Stock was a known weakness. The other three fixtures were new. The
explicit controls were added after seeing sparse reads and ran once
each on stock and playlist. They do not affect selection. This is a
small Python sample on a single model. Skill behavior can change with
the model, task description and other available skills.
