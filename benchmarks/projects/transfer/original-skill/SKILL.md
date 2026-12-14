---
name: distance-check
description: Use when implementing or reviewing another caller of an existing rule, a bulk operation, or an import that updates shared state. Check ownership, dependency direction and failure behavior. Skip isolated edits and verification of unchanged behavior.
---

# Check one change across callers

Trace each affected route to the operation enforcing the rule. Use the
actual call sites. Identify what the caller knows about the owner.

- Keep input formats and unit conversions at the edge. The rule owner
  must work without importing the new caller.
- Reuse the public operation. If it cannot express the requested change,
  extend the owner with a public operation. No caller should need a
  private method, storage layout or copied condition.
- For all-or-nothing work, let the owner run ordinary operations against
  isolated state and publish once. Keep incremental changes visible
  when required. Check what observers see while input is being read.

Verify through public behavior. Leave a focused test for new logic.
Exercise the exact limit and first invalid value through the new path.
Fail the last step. Check prior state, visible effects and the error.

Try a counterexample in a disposable copy if practical. Change one
rule at its source. Every affected path should follow it without edits.
Rename private storage. Callers should still work. Inspect private
method calls separately. Never leave experimental mutations in the
working tree.

For review requests, report concrete failures and affected callers.
For implementation requests, fix gaps within scope and run the checks.
State which probes were actually run and any remaining risk.
