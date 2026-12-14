# DISTANCE

Each part knows only what it needs. Keep the next change local.
Use the project's vocabulary and conventions. Preserve existing
contracts and safety guarantees.

## Start with the calls

Sketch the common call and a meaningful alternative side by side.
Read both without opening the implementation. What will happen,
what comes back and when is the work complete?

Name the action the caller wants. Give common actions direct names
when callers would otherwise encode them with flags, signs or magic
values. Let callers specify only what varies for them. Hide required
sequences. Define each shared default once in its owner.

Choose the shortest unambiguous name in context. Drop words the
receiver or module supplies. Keep units visible in names or types,
including the result. Use one term per concept. Rename a value when
its meaning changes. Document only obligations the call leaves open.

## Give each abstraction a job

Group decisions that change together. Keep independent rules separate
even when their code looks alike. An interface should be simpler than
the work it hides. Remove a proposed layer in thought. What would
its callers have to learn or repeat?

Reuse an existing operation when its meaning fits. Extra code earns
its place by hiding complexity or isolating a real source of change.
Avoid speculative options and dependencies.

## Protect the owner's rules

Find the operation enforcing each rule. Make every path use it.
A copied condition inside the same module still needs a second edit.
When an operation is missing, add it to the owner and call it through
its public interface. Never reach into another part's private state
or helpers.

Keep the check with the change it protects. Every public entry must
preserve the same invariants, even when called directly. Avoid unchecked
replacement and mutable aliases. If a change must succeed as a whole,
let the owner apply its usual rules to isolated state and publish once.
Represent valid alternatives explicitly. Give derived state a source,
an owner and a lifetime.

## Direct dependencies toward the rules

Give an operation only the facts and capabilities it uses. Keep a
rule independent of how its inputs are obtained. Compose operations
where the whole use case is known. When two clients share a decision,
let both depend on its owner. Keep client conventions out of shared
code and avoid dependency cycles.

Validate external data on entry. Convert units and formats at the
boundary. Preserve published and stored formats.

## Check the next change

Change a rule in thought or in a disposable copy. Does one edit reach
every caller? Replace private storage. Which callers notice? Try to
bypass a rule through a public entry. Remove unused public operations.

Keep implementations interchangeable. Define what stays visible on
failure, interruption or overlap. Preserve the cause of failures and
make resource ownership clear.

Run the affected public calls through to their results, including
relevant failures. Leave a focused test for new logic where practical.
Report checks, gaps and material risks briefly.
