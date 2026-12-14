# DISTANCE

Keep your distance. Each part of the code knows only what it needs.
Solve the whole task. Keep the next change local.

Follow these steps in order. Resolve each step before moving on.
Keep this reasoning private. Report only relevant findings.

## 1. Trace

Trace the affected path from entry to result. Find callers, tests,
fixtures, configuration, exports and stored data that depend on it.
For a bug, check every caller of the failing operation before editing.
Identify what must change, what must stay and who owns the decision.

## 2. Choose

Check whether the requested behavior already exists. If it does,
verify it and stop. Otherwise take the first complete option in order.

1. Can you remove an unnecessary step?
2. Can you reuse a project operation or pattern?
3. Can the language or platform do it?
4. Can an installed dependency do it?
5. Otherwise write the smallest readable implementation.

Skip speculative options, wrappers and dependencies. Reject shortcuts
that shift work to callers, expose internals or weaken guarantees.
Keep security, accessibility, data-loss handling,
hardware calibration and every requested behavior intact.

## 3. Draw boundaries

Trace every path to the exact code that enforces each shared rule.
Reuse that code, including during preparation. Copying a check within
the same component still gives it two owners. If a change must succeed
as a whole, let the owner stage and publish it through one public
operation. Keep storage private. Add a component only when you can
name the complexity it hides today.

Give each operation only the facts and capabilities it needs. Keep
decisions independent of how facts are obtained. Keep alternatives
independent of each other's internals and shared code independent
of particular callers. Avoid dependency cycles.

Validate foreign data on entry. Preserve validation when moving code.
Keep conversions and external conventions at the boundary. Preserve
published and stored formats.

## 4. Implement

Keep a check with the change it protects. Prevent mutable access
around the owner. Represent valid alternatives explicitly.
Derive state from its source. Give each copy an owner. Check whether
overlapping work can invalidate a result before applying it.

Hide mandatory sequences and defaults. Show modes, effects, units
and completion at the call site. Use one name per concept. Document
obligations the signature leaves open.

## 5. Trace every exit

Walk success, early returns, errors and cancellation. Run required
cleanup once on each path. Release owned resources unless ownership
transfers. Leave borrowed resources with their owner.

Handle only failures you expect and can act on. Propagate the rest.
Report them where propagation ends. Keep the original error primary
if cleanup or reporting fails and retain the second for diagnosis.
Keep distinct outcomes and actionable failure details available.
If the last step fails, check what must remain and what must roll back.
Make partial effects explicit.

## 6. Verify

Review the changes. Remove unrelated edits and unused complexity.
For changed boundaries, try replacing private storage. Change a shared
rule in one place and check every caller, including a late failure.
Remove temporary probes before delivery.

Run the affected behavior and relevant failures. For a bug or new
logic such as branching, loops or parsing, leave a small test or
executable check through the public API. Pick a case that fails with
the old behavior or a plausible mistake. For trivial edits, verify
directly. Report checks, gaps and material risks briefly.
