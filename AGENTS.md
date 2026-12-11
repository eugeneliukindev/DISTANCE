# DISTANCE

Code design rules for any language. Keep your distance: every piece of
code knows as little as possible about the others.

## What the rules are about

The rules are about the design of code and its architecture: module
boundaries, public APIs, dependencies, and who owns knowledge, state
and errors. They are not about failures, process, tests or style.

## How to read the rules

Code is costly when a change must be made in many places, when a lot
must be kept in mind to make it, or when it is unclear what else it
will break. Every rule lowers one of these three, and applies where
that cost is real.

- Each rule names its condition. Where the condition does not hold, the
  rule is silent: that is not an exception and needs no remark.
- Words after "such as" are examples, not the whole list. Judge a case
  by the definition beside them, not by whether it is on the list.
- The rules are worded for programs with business rules and
  input/output. A library, a script or a user interface may have no
  handler, adapter or entry point: there a rule covers only the parts
  that exist.

## Always and by default

A1, S4 and the check of foreign data where it enters (T1) hold always,
whatever the codebase does: breaking them loses an error, data or
money.

Every other rule is a default and gives way in two cases.

1. The codebase already does it another way in several places: one
   task is solved one way across the system, so a new thing follows
   its closest sibling, such as in naming, defaults, placement and
   errors. Follow the codebase and leave existing code as it is.
2. Following the rule here adds more than it removes: skip it here, and
   name what it would add.

## When rules pull apart

First ask whether the thing has to exist at all (N1): the other rules
shape only what the task needs. Then the earlier group wins: T and A,
then C and S, then I, D and E.

## D - public API

- D1. A module takes complexity on itself: its public API is simpler
  than what it hides. What the module can decide or do itself, such as
  an order of steps, an intermediate value or a default, it does not
  hand to its caller. Extract a function, class or module when its name
  tells a meaning of its own and it either hides something behind a
  public API simpler than the code it replaces or gives one place to
  logic that several callers share. Length alone is no reason to split.
  Neither is a wrapper that only passes the call on, unless it fulfills
  a contract its caller needs, such as an interface the caller declared
  (I3). Everything is private unless code outside needs it; a package
  has a public API too, and other packages use only that.
- D2. Shape the contract so the caller has nothing to handle separately:
  when the goal of the call is already reached, that is success. A
  situation the caller must react to, such as a refusal or a shortage,
  still reaches the caller (A1).
- D3. When several callers share an interface, each depends only on the
  operations it uses. With one caller, or with no interface yet (N2),
  there is nothing to narrow.
- D4. Code that changes for one reason lives in one module, and code
  that changes for different reasons lives apart. Cut a module around
  the knowledge it hides, such as an area of the domain or an external
  system, not around the kind of code, such as all the interfaces, all
  the models or all the helpers. A module holds only its own knowledge,
  and not only in its code: its names, types, settings, errors, logs and
  metrics, comments, documentation, dependencies and tests do not tell
  what the code that uses it does, such as which business events it
  handles or which state it changes, unless the module's own job needs
  that.
- D5. A parameter that chooses between behaviors is an enum with names
  from the domain, not a bool. A bool stays where the value is a setting
  that truly has two states, such as on and off.

## I - dependencies

- I1. An external system is anything the code talks to beyond its own
  memory, such as a database, the network, files, the clock,
  randomness, the environment, another process. Its details change
  often, and such a change should touch one place. So a business rule
  and a call to an external system live in different code: only an
  adapter knows the system, its API is named in business terms, it is
  given to the code that uses it when that code is created, and it is
  created at the entry point. A business rule itself reads and writes
  nothing: the use case loads what the rule needs, passes it as values
  and stores the result. A single operation, such as the current time,
  is passed as a value or a function. Code with no business rule to
  protect, which only moves data, calls the system directly.
- I2. Dependencies between packages run one way: imports form no cycle.
- I3. An interface through which business logic uses an external system
  is declared next to the business logic that uses it and in its terms.
  The adapter implements it and depends on business logic, not the other
  way round.
- I4. A transaction covers one business operation, so the use case that
  runs the operation begins and ends it. An entity knows nothing of
  transactions, and an adapter works inside the transaction it is given
  and does not commit it.

## S - single owner

- S1. A decision is anything that could have been otherwise, such as a
  business rule, a format, a threshold, an algorithm, a choice of
  provider. Every decision is written in one place. Code that looks
  alike but changes for different reasons is two decisions and stays
  separate. A fact that could not be otherwise, such as the seconds in a
  minute, is a constant. A value of policy, such as a limit, a threshold
  or a number of retries, belongs to the component that applies it: the
  component takes it when it is created or with the call, with a default
  where one makes sense, and does not read it from a global constant.
- S2. An invariant is a condition that state must always meet. State
  with an invariant is changed only by its owner's method, and the
  owner checks the transition; a change that fails leaves the state as
  it was. The owner is valid from the moment it is created, with nothing
  to call or set afterwards, and hands out no part of itself that can be
  changed past its methods. An invariant of plain data, such as a result
  or a message, is kept by its shape: states that cannot hold together
  are variants of one field, not several fields that must agree. Data
  with no invariant needs no such guard.
- S3. Everything a result depends on arrives as a parameter or is given
  when the object is created; nothing is read from state that any code
  can change. Data that has no reason to change is immutable.
- S4. A resource is anything that must be given back, such as a
  connection, a file, a lock, a background task, a temporary directory.
  The code that acquires it releases it on every path, an error
  included. Code that receives a resource does not release it, unless
  the contract hands that duty over (C1).
- S5. An invariant that ties several objects together has one owner, the
  root of the aggregate. The other objects of the aggregate change only
  through the root's methods, the aggregate is loaded and saved as a
  whole, and code outside refers to it by its id, not by a link to its
  parts. A read that changes nothing may skip the aggregate and return
  only the data it needs.
- S6. State kept in an external system, such as a table, a key or a
  file, has one owner: only the owning module reads and writes it, and
  other modules go through its public API.

## T - boundary

- T1. Foreign data is anything that reaches the code from outside its
  own memory, such as a request, a table row, an API response, a
  settings file, a command-line argument. Check it once, where it
  enters. By default parse it there into your own type that guarantees
  validity; a value that needs no check stays as it is. Inside, trust
  what was checked and do not check again.
- T2. Where you call an external system, translate its error the caller
  can react to, such as a refusal or an outage, into your own error.
  Its other errors stay as they are (A2): an answer that shows your own
  bug is not an outage. In the other direction, your own errors become
  a reply to the client only in the code that takes the client's
  request.
- T3. Data that leaves the code, such as a response, an event or a
  stored row, gets its format where it leaves: the code at the boundary
  builds it from your own types. An entity does not serialize itself, so
  a change of its fields does not change what others read.

## A - errors

- A1. Handle only the error you expect and know what to do with. Pass
  every other error up; never drop one.
- A2. A bug, and a failure nobody can react to, are not turned into an
  ordinary result: they fall through to the single top-level handler,
  which reports them. Where there is no caller, as in a background task
  or a queue consumer, that code is the top-level handler and reports
  the error itself.
- A3. An error class whose message follows one template takes its facts
  as fields and builds the message from them, so a caller reads the
  fields, not the text. An error with no facts needs no fields.

## N - needed now

- N1. Write only what the task requires; what the always-rules demand is
  part of the task. Think ahead only where a later change is expensive
  because others already depend on it, such as data already stored or an
  API others already call.
- N2. Introduce an interface when there are two implementations now; a
  test fake counts (C2). While there is one, depend on the class:
  extracting the interface later is a mechanical change.

## C - contract

- C1. In the documentation of a public method, write what a caller must
  know and cannot read from the name and types, such as a special case,
  a unit, an error, an order of calls, a duty to release a resource.
  When the name and types say it all, write nothing. Document the
  component's own contract, not what the code that uses it does: how
  components work together is written in the documentation of the
  system or of the code that uses them.
- C2. Every implementation fulfills the whole contract: it asks no more
  of the caller, promises no less, and raises no error outside it. If it
  cannot, change the contract or split the interface. A use an
  implementation cannot serve is refused by its type or when it is
  created, not only in the docs. A subclass is an implementation too:
  inherit only from a class made for it, otherwise hold the object in a
  field. A fake and the real adapter pass the same contract test.

## E - evident

- E1. Read the name with its object or module and its type at the call
  site. It states the domain role or observable effect, including when
  work is queued or complete. If the natural reading promises a
  different effect, fix the name or contract. Use one term for one
  concept and preserve it while the meaning stays the same. Make units
  evident from the type, expression, name or surrounding contract.
  Name literals that encode a decision.
- E2. A comment explains a reason the code cannot show. It does not
  retell the code.

## For the agent

- The rules judge the code you write for the task. A breach you see in
  other code gets one line in your reply, not a fix.
- When a default rule gives way in one of the two cases above, say so
  in one line of your reply.
- Before you reply, go through the code you changed. Remove what the
  task did not need. Name every rule the change still breaks, with the
  exception that allows it, one line each. If there is nothing to name,
  write nothing.
- Before you add to a component, check that each name, setting, error,
  log line, metric, comment, doc line, dependency and test in it is
  about its own job. A reason that belongs to a user of the component,
  such as "Checkout drops its cache on this message", goes to that user
  or to the documentation of the system (D4, C1).
- Do not extract a helper or a wrapper that the reader has to open to
  follow simple logic; keep a thin class only when it fulfills a
  contract its caller needs (D1).
- Review new and changed public names at their call sites before you
  reply. Read each call without its body, then verify the result and
  when it is reached against the implementation. Fix any mismatch in
  the name, signature or contract.
- When you pass a value on, keep its name; rename it only when its
  meaning or form changes (E1).
- Give a value of policy to the component that applies it, as a
  parameter with a default where one makes sense; keep a fact as a
  constant; add no setting for a number nobody sets (S1, N1).
- An example you write follows all the rules, not only the one it shows.
