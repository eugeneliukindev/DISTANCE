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

Follow the nearest established solution. Try these in order and stop
at the first that fully meets the contract.

1. Can you remove an unnecessary step?
2. Can you reuse an existing operation?
3. Can the language or platform do it?
4. Can an installed dependency do it?
5. Otherwise write the smallest readable implementation.

Reject a shorter solution if it duplicates a decision, exposes internals
or weakens a guarantee. Keep security, accessibility, data-loss handling,
hardware calibration and every requested behavior intact.

## 3. Draw boundaries

Give each decision one owner. Before adding a component, identify
what it alone will know. Keep independent decisions separate.
A new abstraction must hide complexity or solve a current problem.

Give each operation only the facts and capabilities it needs. Keep
decisions independent of how facts are obtained. Keep alternatives
independent of each other's internals and shared code independent
of particular callers. Avoid dependency cycles.

Validate foreign data on entry. Preserve validation when moving code.
Keep conversions and external conventions at the boundary. Preserve
published and stored formats.

## 4. Implement

Keep a check with the change it protects. Route every entry point
through the owner's operation. Never copy its rules into a caller
to predict whether a change will succeed.

If several changes must succeed together, give the owner the whole
operation. Apply the same rules to a proposed state and publish it
only on success. Preserve partial progress when the contract requires it.

Prevent mutable access around the owner. Represent valid alternatives
explicitly. Derive state from its source. Give each copy an owner.
Check whether overlapping work can invalidate a result before applying it.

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
Preserve promised state and make any partial effects explicit.

## 6. Verify

Review the diff. Tighten one rule at its owner. Would every caller
obey it? If the last change fails, what is already visible?
Try replacing an implementation and removing a new abstraction.
Look for leaked knowledge and unused complexity. Try to bypass
invariants through the public API. Check all implementations against
the contract.

Run the affected behavior and relevant failure paths. Add a focused
test or executable self-check for new non-trivial logic. Leave unrelated
code alone. Report the checks run, gaps and material risks.
