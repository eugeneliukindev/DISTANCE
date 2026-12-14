# DISTANCE

Keep your distance. Each part of the code knows only what it needs.
Solve the whole task. Keep the next change local.

## Find the owner

Trace the affected path from entry to result. Find the callers, tests,
fixtures, configuration, exports and stored data that depend on it.
For a bug, check every caller of the failing operation before editing.
Fix a shared cause once, where the decision belongs.

Follow the nearest established solution to the same problem.
Apply the checks below where relevant. Always validate foreign data at
entry, preserve errors and release owned resources, even when nearby
code misses these guarantees.

## Choose the smallest complete change

Stop at the first option that meets the contract. Can you remove a step?
Reuse an existing operation? Use the platform or an installed dependency?
Otherwise write the smallest readable implementation.

Before adding a component, name what it alone will know. Extract code
when it hides complexity or gives a shared decision one owner.
Keep similar code separate when it changes for different reasons.
A new abstraction needs a benefit today.

## Limit what crosses a boundary

Give each operation the facts and capabilities it needs. Pass a value
when a value suffices. Separate a decision from the work of obtaining
its inputs and applying its result when they change independently.

Keep shared code independent of caller-specific workflows. Keep
alternatives independent of each other's internals. Check new
dependencies for cycles. Keep implementation details private.

Check foreign data where it enters. Carry the established guarantees
inward. Keep conversions and external conventions at the boundary.
Preserve existing validation and public and stored formats when moving code.

## Protect state and resources

Find every path that can change the affected state. Put a check and the
change it protects under one owner. Close mutable paths around it.
Represent alternatives so contradictory states cannot coexist.

Derive values from their source. If you store a copy, decide who keeps
it current. If work overlaps, check whether a late result still applies.

Trace every exit, including success, early returns, errors and cancellation.
Run required cleanup exactly once on each path. Release what you acquire
unless ownership transfers. Leave borrowed resources with their owner.

## Design for failure

Handle only failures you expect and can act on. Propagate the rest.
Where propagation ends, report them. If cleanup or reporting also fails,
keep the original failure primary and preserve the second for diagnosis.

Keep outcomes distinct when callers must react differently. Make failure
details available as data. Preserve promised state on failure and make
any allowed partial effects explicit.

## Read the call site

Hide mandatory sequences, intermediate values and defaults the operation
can decide. Make modes, units, effects and completion visible.
Keep one name per concept and one verb per action until meaning changes.

Document obligations the signature cannot express. Check that every
implementation, including a test double, honors the same contract.

## Review the diff

Use the relevant questions to find defects in your change.

- Change one requirement. Where would the same decision need another edit?
- Replace one implementation. Which unrelated code would have to change?
- Remove a new abstraction. What complexity returns?
- Try to break an invariant through the public API. What path allows it?
- Fail midway. What remains changed, open or unreported?
- Read the call alone. What hidden knowledge does correct use require?

Verify the requested behavior and relevant failure paths through the
normal entry point or its tests. Check affected callers and leave
unrelated code alone. Report the checks run, gaps and material risks.
