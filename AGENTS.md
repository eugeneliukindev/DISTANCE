# DISTANCE

Code design rules for any language.

## Exceptions

A rule gives way in two cases only. In both, name the rule in your reply.

1. The codebase already does it another way in several places: follow
   the codebase and leave existing code as it is.
2. Following the rule here adds more than it removes: skip it here, and
   name what it would add.

A1 and T1 have no exceptions: new code passes errors up and validates
foreign input at the boundary, whatever the codebase does.

When two rules pull apart, the earlier group wins: T and A, then C, S,
I, D, N, E.

## D - public API

- D1. Extract a function, class or module when its public API is simpler
  than the code it hides. Length alone is no reason to split; a wrapper
  that hides nothing is no reason either.
- D2. Shape the contract so the caller has nothing to handle separately:
  if the goal of the call is already reached, that is success.
- D3. A caller depends only on the operations it uses.
- D4. Parameters go by importance: the subject first, then the options,
  the common before the rare, the test-only last. The order is part of
  the API.

## I - dependencies

- I1. A business rule and a call to an external system (database,
  network, files, clock, randomness, environment) live in different
  code. Only an adapter knows the external system: its API is named in
  business terms, it is given to the code that uses it when that code is
  created, and it is created at the entry point. Code that only moves
  data stays without an adapter.
- I2. Dependencies between packages run one way.

## S - single owner

- S1. Every decision (a rule, a format, a threshold) is written in one
  place. Similar code that changes for different reasons stays separate.
- S2. State with an invariant is changed only by its owner's method,
  and the owner checks the transition.
- S3. Everything a result depends on arrives as a parameter or is given
  when the object is created; there is no global mutable state. Data
  that has no reason to change is immutable.
- S4. Every resource (a connection, a file, a lock, a task) has one
  owner that releases it on every path, an error included. Code that
  receives a resource from outside does not release it.

## T - boundary

- T1. Parse a foreign format (a request, a table row, an API response)
  once at the boundary into your own type that guarantees validity.
  Inside, trust the types.
- T2. Translate an external system's error the caller can react to into
  your own error, at the place where you call that system.
- T3. A call to an external system has a time limit. A call that ran
  out of time is repeated only when the repeat is safe: the operation is
  idempotent, or carries a key by which the system recognizes it.

## A - errors

- A1. Handle only the error you expect and know what to do with. Pass
  every other error up.
- A2. Let a bug, and a failure nobody can react to, fall through to the
  single top-level handler. Where there is no caller, as in a background
  task, that code reports the error: an error not passed up is never
  lost.
- A3. An error with a fixed message carries its facts as data and builds
  the message from them.

## N - needed now

- N1. Write only what the task requires. Think ahead only about the
  stored data format and the external API; stored data carries the
  version of its format.
- N2. Introduce an interface when there are already two implementations;
  a test fake counts. While there is one, depend on the class.

## C - contract

- C1. Above a public method, write what the name and types do not show:
  special cases, units, errors.
- C2. Every implementation fulfills the whole contract. If it cannot,
  change the contract or hold the object in a field instead of
  inheriting. A use an implementation cannot serve is refused by its
  type or when it is created, not only in the docs.
- C3. A test calls the public API and checks the result. Your own fast
  code is real in a test; an external system is replaced by a fake.

## E - evident

- E1. A name states the meaning in the domain, one word per concept,
  taken from the standard of the domain where it has one. A quantity
  carries its unit. A significant number or string gets a name.
- E2. A new thing follows its closest sibling in naming, defaults,
  placement and errors.
- E3. A comment explains a reason the code cannot show.

## Before you reply

Go through the code you changed and name every rule the change breaks,
with the exception that allows it.
