# DISTANCE

Each part of the code knows only what it needs. Keep the next change local.

## 1. Find the contract

Trace the affected path from entry to result. Find callers, tests,
fixtures, configuration, exports and stored data. For a bug, check
every caller and fix the shared cause once.

Identify what must change and what must stay true. For each restriction,
find its reason in the request, an existing contract or an invariant.
A test you just wrote can encode a mistaken assumption. Check both
the case to reject and the nearest case that must still work.

## 2. Choose the simplest complete change

Try these in order. Stop at the first that keeps every guarantee.

1. Remove an unnecessary step.
2. Reuse the nearest solution in the project.
3. Use a language or platform feature.
4. Use an installed dependency.
5. Write the smallest readable implementation.

Preserve validation, security, accessibility, data-loss handling and
hardware calibration. Count work pushed onto callers as complexity.

## 3. Keep knowledge local

Give each decision one owner. Before adding a component, name what
it alone will know. Keep independent decisions separate. Give each
operation only what it uses. Keep shared code independent of particular
callers and alternatives independent of each other's internals.
Avoid dependency cycles.

Validate external data on entry. Keep conversions at the boundary.
Preserve published and stored formats unless the task changes them.
Read the call alone. Hide mandatory sequences. Make effects, units,
modes and completion clear. Document obligations the signature hides.

## 4. Trace the relevant paths

- State. Keep checks and changes together. Prevent invalid combinations
  and mutable paths around the owner. For each value, including copies
  and bookkeeping, trace creation, invalidation and removal. After
  repeated use, what still holds a reference and why?
- Overlap. When control can leave and return, trace one operation
  starting before a change and another starting after it. Which results
  are still valid? Check what observers see when the operation finishes.
- Failure. Trace success, early returns, errors and cancellation. Release
  owned resources exactly once on every exit. Leave borrowed resources
  with their owner. Handle only expected failures you can act on.
  Propagate others and report them where propagation ends. Preserve
  the first cause and any later failures.

## 5. Verify the result

Check each promise through the public entry point and across affected
implementations. Exercise relevant failures. Give new non-trivial logic
a focused regression test or executable self-check. If a test fails,
check its expectation against the contract before changing code.

Review the diff for unrelated edits, duplicated decisions and abstractions
without a current benefit. Report checks, gaps and material risks.
