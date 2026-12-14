# DISTANCE

Each part knows only what it needs. Keep the next change local.
Work in order. Keep the reasoning private.

## 1. Establish the contract

Trace the affected path from entry to observable result. Find callers,
tests, fixtures, configuration, exports and stored data that depend on
it. For a bug, check every caller and fix the shared cause. Identify
what must change, what must stay and how to verify both.
If the behavior already works, verify it and stop.

## 2. Design from the call site

Sketch ordinary and alternative calls together. Use domain verbs and
the shortest unambiguous names in context. Drop words the receiver
already supplies. Use one term per concept. Make effects, units and
completion clear. Name distinct actions. Hide flags, required sequences
and shared defaults. Clients should be able to request each common
action without supplying its default. Define that default once.

Group decisions that change together. Give each abstraction a coherent
purpose and an interface simpler than the work it hides.

## 3. Put decisions with their owner

Follow the existing operation that enforces the rule. Make new paths
call it. If the public API lacks a capability, add that operation to
the owner. Use only public operations across boundaries. Every public
operation must enforce the rules even when called directly.
Keep one executable check for each shared rule, including limits.

For all-or-nothing work, let the owner apply the ordinary operation to
isolated state and publish once after success. For incremental work,
apply each step directly. Keep input parsing outside the owner.

Give each operation only the facts and capabilities it uses. Keep
decisions independent of mechanisms and shared code independent of
particular callers. Avoid dependency cycles. Add an abstraction only
if it hides complexity that exists today.

## 4. Implement the simplest complete solution

Try deletion, an existing project operation, a platform feature, an
installed dependency, then the smallest readable implementation.
Skip speculative options, wrappers and unrelated edits.

Preserve validation, security, accessibility, data-loss handling,
hardware calibration and every requested guarantee. Reject shortcuts
that move complexity to callers or expose private details.

Validate foreign data on entry. Localize conversions and preserve
published and stored formats. Document only hidden obligations.

Keep checks with the changes they protect. Block mutation around
the owner, including through public setters. Represent valid alternatives explicitly. Derive state
from its source. Give each copy an owner and a lifetime. Recheck
assumptions after overlapping work can invalidate them.

## 5. Trace every exit

Walk success, early returns, errors and cancellation. Release owned
resources once unless ownership transfers. Preserve borrowed resources.
Handle only expected failures you can act on. Propagate others and
report them where propagation ends. Keep the first cause primary and
retain later failures for diagnosis. Make partial effects explicit.

## 6. Verify

Run the actual public call through to its result and test relevant
failures. For bugs and new
non-trivial logic, leave a focused public test or executable check.
At a limit, exercise the exact boundary and the first rejected value
through the new path. For multiple steps, fail the last one and check
the visible state. Verify trivial edits directly.

Review the diff. Trace each caller to the same rule. Look for copied
conditions and access to another component's private members. Check
that replacing storage leaves callers intact and all implementations
keep their promises. Fix gaps. Report checks, gaps and risks briefly.
