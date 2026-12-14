# DISTANCE

Design code so each part knows only what it needs. Keep the next
change local. Apply these principles within the project's language,
vocabulary and conventions. Preserve behavior callers rely on.

## Design from the call site

Read the common call beside a meaningful alternative. Count everything
a caller must know, including order, units, state, failures and when
the work is complete. For a new interface, compare two ways to express
the same intent. Prefer the one that leaves fewer decisions to callers
while keeping effects and results clear.

Name the action from the caller's perspective. Use the shortest
unambiguous name in context. Drop words the receiver or module supplies.
Use one term per concept. Hide required sequences and define each
shared default once in its owner. Document obligations the interface
cannot express.

## Give each abstraction a job

Group decisions that change together. Keep independent rules separate
even when their code looks alike. A deep abstraction lets callers do
more with less knowledge. If removing a layer makes its complexity
disappear, leave it out. If callers inherit that complexity, keep
it behind the interface.

Prefer an existing operation when it fits. Extra code earns its place
when it removes knowledge from callers or isolates a real source of
change. Avoid speculative options, layers and dependencies.

## Give each decision one owner

Find the operation that enforces the rule. Reuse it or extract the
decision both paths need. Two checks in the same module still require
two edits. Keep the check with the change it protects. When several
clients need a capability, put it on the owner and let each client
call it directly.

Every public entry must preserve the owner's invariants, even when
called directly. Check construction, replacement and bulk changes.
Keep private details private and prevent mutation through returned
values. Represent valid alternatives explicitly. Give derived state
a source, an owner and a lifetime.

## Direct dependencies toward the rules

Give an operation only the facts and capabilities it uses. Keep a
rule independent of how its inputs are obtained. Compose operations
where the whole use case is known. Shared code must work without
importing a particular caller. Avoid dependency cycles.

Validate external data on entry. Keep format conversions and external
conventions at the boundary. Preserve published and stored formats.

## Make the contract hold

Keep implementations interchangeable under the same promises.
Define what remains visible on failure, interruption or overlapping
work. Preserve the cause of failures and the safety guarantees of
the existing code. Make resource ownership and transfer clear.

## Check the next change

Read the affected calls together. Change one requirement in thought
or in a disposable copy. Does one edit reach every caller? Replace private
storage. Which callers notice? Try to bypass a rule through the public
API. Remove a new layer. What complexity returns to the caller?

Exercise the affected behavior and relevant failure paths. Leave a
focused public test for new logic where practical. Report checks,
gaps and material risks briefly.
