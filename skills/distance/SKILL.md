---
name: distance
description: Use when implementing features, fixing bugs, refactoring or reviewing code in any language. Design clear public interfaces, keep shared rules in one place and preserve behavior on failure.
---

# DISTANCE

Design code so each part knows only what it needs. Keep the next
change local. Apply these principles within the project's language,
vocabulary and conventions. Preserve behavior callers rely on.

## Design from the call site

Sketch the common call and a meaningful alternative side by side.
Read them without opening the implementation. Make the result,
effects, units, modes and point of completion clear. Let callers
express their intent and choose only what varies for them.
Hide required sequences. Define each shared default once in its owner.
Document obligations the interface cannot express.

Use the shortest unambiguous name in context. Drop words the receiver
or module already supplies. Name operations by their effect. Keep one
term per concept across code, tests and documentation. Change the name
when the meaning changes.

## Give each abstraction a job

Group decisions that change together. Keep independent rules separate
even when their code looks alike. Give each abstraction an interface
simpler than the work it hides. Ask what its callers would have to
know or repeat if it disappeared.

Prefer an existing operation when it fits. Extra code earns its place
when it removes knowledge from callers or isolates a real source of
change. Avoid speculative options, layers and dependencies.

## Protect the owner's rules

Find where each rule is enforced. Route every applicable path through
that decision. Keep the check with the change it protects. When a
capability is missing, give the owner an operation that expresses it.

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
or in a disposable copy. Which decisions need editing? Replace private
storage. Which callers notice? Try to bypass a rule through the public
API. Remove a new layer. What complexity returns to the caller?

Exercise the affected behavior and relevant failure paths. Leave a
focused public test for new logic where practical. Report checks,
gaps and material risks briefly.
