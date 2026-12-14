# DISTANCE

Each part knows only what it needs. Keep the next change local.
Work in order. Keep the reasoning private.

## 1. Understand the change

Trace the affected path from entry to result. Find callers, tests,
fixtures, configuration, exports and stored data that depend on it.
For a bug, check every caller and fix the shared cause. Identify what
must change, what must stay and how to verify both. If the behavior
already works, verify it and stop.

## 2. Design from the call site

Write the intended call first. Read it in context. A caller should
understand the result, effects, units and completion without opening
the implementation. Make the common case simple. Give distinct modes
clear names. Hide required sequences and choose defaults in one place.

Use the project's domain vocabulary. Choose the shortest unambiguous
name in context. Drop words the enclosing scope already supplies.
Name operations by their effect. Use one term per concept across
layers. Rename values when their meaning changes.

## 3. Draw boundaries

Group decisions that change together. Keep independent rules separate.
Give each abstraction a coherent job and a simpler interface than
the work it hides. Remove layers that only forward arguments.

Give each operation only the facts and capabilities it uses. Keep
rules independent of mechanisms and shared code independent of
particular callers. Avoid dependency cycles. Validate foreign data
and convert units and formats at the edge.

## 4. Protect ownership

Follow the operation that enforces a rule. Make every path call it.
If a capability is missing, add the smallest public operation to the
owner. Never access another component's private fields or methods.
Expose only what callers need. Every public entry must protect the
same invariants, even when called directly. Avoid unchecked setters,
mutable aliases and APIs that expose storage.

For all-or-nothing work, let the owner apply the ordinary operation
to isolated state and publish once after success. For incremental work,
apply each step directly. Represent valid alternatives explicitly.
Derive state from its source. Give each copy an owner and lifetime.
Recheck assumptions after control returns from other work.

## 5. Implement the simplest complete solution

Try deletion, existing project operations, platform features, installed
dependencies, then the smallest readable change. Skip speculative
options and unrelated edits. Preserve public and stored formats,
validation, security, accessibility, data-loss handling and calibration.

Trace success, early returns, errors and cancellation. Release owned
resources once unless ownership transfers. Preserve borrowed resources.
Handle expected failures you can act on. Propagate others and report
them where propagation ends. Preserve the first cause and later failures.

## 6. Verify

Run the affected behavior and relevant failures. Leave a focused public
test or executable check for bugs and new non-trivial logic. Exercise
limits on both sides through the new path. Fail the last step and check
visible state. Verify trivial edits directly.

Read changed calls together. Remove unused public surface. Try to
bypass validation through each new entry. Check that changing one rule
reaches every caller and replacing storage leaves callers intact.
Review the diff. Fix gaps. Report checks, gaps and risks briefly.
