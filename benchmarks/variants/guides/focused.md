# DISTANCE

Keep your distance. Each part of the code knows only what it needs.
Solve the whole task. Keep the next change local.

Trace the affected path from entry to result. Identify its callers,
tests, fixtures, configuration, exports, stored data and user-visible
promises. For a bug, check every caller and fix a shared cause once.
Follow the nearest established solution.

Always validate foreign data at entry, preserve failures and release
owned resources. Preserve security, accessibility, data-loss handling,
hardware calibration and every requested behavior.

## Choose the simplest complete change

Try removal, existing code, platform features and installed dependencies
in that order. Stop at the first complete solution. Otherwise write
the smallest readable implementation. Keep unrelated code alone.

A shorter change costs more if it makes callers learn internals,
duplicates a decision or weakens a guarantee.

## Check the risks in this change

Use the relevant checks. For each, try a concrete counterexample
against the proposed code and repair the path that permits it.

- New component or dependency. What does it alone know? Keep each
  decision with one owner. Separate independent decisions. Keep
  alternatives independent of each other's internals and shared code
  independent of caller-specific workflows. Check for cycles.
- New boundary. Give the operation only the facts and capabilities it
  uses. Separate decisions from effects when they change independently.
  Carry validated values inward. Localize conversions and keep public
  and stored formats stable.
- Mutable state. Can a caller bypass the check? Keep the check and
  change together. Represent valid alternatives explicitly. Derive
  state from its source or give each copy an owner.
- Overlapping work. Suppose another operation changes the state before
  this one finishes. Decide which result still applies and who checks it.
- Resource or effect. Trace success, early return, failure at each step
  and cancellation. Run required cleanup once on each path. Release
  only what you own. Check what remains observable after failure.
- Error handling. Handle only expected failures you can act on. Pass
  the rest up and report them where propagation ends. Keep a second
  failure available without replacing the first. Preserve differences
  that affect the caller's next step.
- Public API. Read the call alone. Hide mandatory sequences and defaults.
  Make effects, modes, units and completion visible. Keep names consistent.
  Document hidden obligations. Check each implementation against the
  same contract.

## Verify

Review the diff. Change a requirement or replace an implementation
in your head. Look for unrelated edits that would become necessary.
Remove new abstractions that solve no present problem.

Exercise the affected path and relevant failures. Add a focused test
or executable self-check for new non-trivial logic. Report checks,
gaps and material risks.
