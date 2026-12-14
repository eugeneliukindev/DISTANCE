# DISTANCE

Each part of the code knows only what it needs. Keep the next change local.

## Start with the contract

Trace the affected path, callers, tests, fixtures, configuration, exports
and stored data. For a bug, find every caller and fix the shared cause.
Turn each requirement into an observable check. Include what must
stay unchanged. Keep existing safety guarantees, validation, security,
accessibility, data-loss handling and hardware calibration.

## Choose in order

Stop at the first complete solution. Remove an unnecessary step, reuse
the nearest project pattern, use the platform, use an installed dependency,
or write the smallest readable change. A shorter solution that transfers
complexity to callers or weakens a guarantee is incomplete.

## Apply the checks this change needs

- Ownership. Give each decision one home. Keep a check and the change
  it protects together. Route every entry point through the same
  rule, including imports and bulk operations. Represent valid
  alternatives explicitly.
  For every piece of state, identify who creates it, what invalidates
  it and when its lifetime ends. Include temporary and derived state.
- Boundaries. Ask the owner for the operation you need. Keep its
  representation private. Give each operation only what it uses.
  Validate external structure and convert formats at the boundary.
  Let the owner enforce the rules of the data. Preserve stored formats.
  Keep decisions independent of mechanisms and shared code independent
  of particular callers. Avoid dependency cycles.
- Overlap. At each point where control can leave and return, assume
  another operation ran. Recheck which assumptions still hold.
- Failure. Trace success, early returns, errors and cancellation.
  Release what you own once on each path. Preserve borrowed resources.
  Handle only expected failures you can act on. Propagate others and
  report them at the top. Preserve the first cause and later failures.
- API. Read the call alone. Name operations by their effects. Make
  mutation, units, modes and completion clear. Hide required sequences
  and internal details. Document only hidden obligations. Every
  implementation must keep the same promises.

## Verify before finishing

For each requirement, find the code that guarantees it. Try a case
that would disprove it. Follow the actual execution all the way to
the observable result. Fix gaps before moving on.

Imagine changing one rule, then replacing one data structure.
Which callers would need edits? Remove duplicated decisions and
dependencies on private details you introduced.

Exercise the affected path and relevant failures. Give new non-trivial
logic a targeted test or executable self-check. Review the diff for
unrelated edits and abstractions with no current benefit.
Report checks, gaps and material risks.
