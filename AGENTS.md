# DISTANCE

Keep your distance. Each part of the code knows only what it needs.
Use these steps to change code in any language.

## Before you start

A1, S4 and the check of foreign data in T1 always apply. For other rules,
follow the nearest established convention when the codebase already
solves the same task that way. Skip a default when following it adds
more than it removes. If rules conflict, check N1 first, then apply T
and A before C and S, followed by I, D and E. Apply a rule only where
its condition holds.

## 1. Trace the change

- Find the entry points, callers, tests, fixtures, configuration and
  exports affected by the change. Identify stored data or user behavior
  those callers rely on. For a bug, find every caller of the failing
  operation before editing and fix the shared cause.
- Find who owns the affected state, rules and resources. Follow the
  actual path through the code before choosing where to edit.

Done when you can identify the paths the change must reach and the
behavior each path needs to preserve.

## 2. Choose the smallest complete change

- **N1.** Write only what the task requires; what the always-rules demand is
  part of the task. Think ahead only where a later change is expensive
  because others already depend on it, such as data already stored or an API
  others already call.
- **N2.** Introduce an interface when there are two implementations now; a
  test fake counts (C2). While there is one, depend on the class: extracting
  the interface later is a mechanical change.
- **D1.** A module takes complexity on itself: its public API is simpler
  than what it hides. What the module can decide or do itself, such as an
  order of steps, an intermediate value or a default, it does not hand to
  its caller. Extract a function, class or module when its name tells a
  meaning of its own and it either hides something behind a public API
  simpler than the code it replaces or gives one place to logic that several
  callers share. Length alone is no reason to split. Neither is a wrapper
  that only passes the call on, unless it fulfills a contract its caller
  needs, such as an interface the caller declared (I3). Everything is
  private unless code outside needs it; a package has a public API too, and
  other packages use only that.
- **D4.** Code that changes for one reason lives in one module, and code
  that changes for different reasons lives apart. Cut a module around the
  knowledge it hides, such as an area of the domain or an external system,
  not around the kind of code, such as all the interfaces, all the models or
  all the helpers. A module holds only its own knowledge, and not only in
  its code: its names, types, settings, errors, logs and metrics, comments,
  documentation, dependencies and tests do not tell what the code that uses
  it does, such as which business events it handles or which state it
  changes, unless the module's own job needs that.

Done when each addition has a current caller or requirement and a
clear owner.

## 3. Follow data, errors and resources across boundaries

- **T1.** Foreign data is anything that reaches the code from outside its
  own memory, such as a request, a table row, an API response, a settings
  file, a command-line argument. Check it once, where it enters. By default
  parse it there into your own type that guarantees validity; a value that
  needs no check stays as it is. Inside, trust what was checked and do not
  check again.
- **T2.** Where you call an external system, translate its error the caller
  can react to, such as a refusal or an outage, into your own error. Its
  other errors stay as they are (A2): an answer that shows your own bug is
  not an outage. In the other direction, your own errors become a reply to
  the client only in the code that takes the client's request.
- **T3.** Data that leaves the code, such as a response, an event or a
  stored row, gets its format where it leaves: the code at the boundary
  builds it from your own types. An entity does not serialize itself, so a
  change of its fields does not change what others read.
- **A1.** Handle only the error you expect and know what to do with. Pass
  every other error up; never drop one.
- **A2.** A bug, and a failure nobody can react to, are not turned into an
  ordinary result: they fall through to the single top-level handler, which
  reports them. Where there is no caller, as in a background task or a queue
  consumer, that code is the top-level handler and reports the error itself.
- **A3.** An error class whose message follows one template takes its facts
  as fields and builds the message from them, so a caller reads the fields,
  not the text. An error with no facts needs no fields.
- **S4.** A resource is anything that must be given back, such as a
  connection, a file, a lock, a background task, a temporary directory. The
  code that acquires it releases it on every path, an error included. Code
  that receives a resource does not release it, unless the contract hands
  that duty over (C1).

Done when each changed input is checked at entry, each expected failure
has a handler, and each resource has a release path.

## 4. Check ownership and dependency direction

- **S1.** A decision is anything that could have been otherwise, such as a
  business rule, a format, a threshold, an algorithm, a choice of provider.
  Every decision is written in one place. Code that looks alike but changes
  for different reasons is two decisions and stays separate. A fact that
  could not be otherwise, such as the seconds in a minute, is a constant. A
  value of policy, such as a limit, a threshold or a number of retries,
  belongs to the component that applies it: the component takes it when it
  is created or with the call, with a default where one makes sense, and
  does not read it from a global constant.
- **S2.** An invariant is a condition that state must always meet. State
  with an invariant is changed only by its owner's method, and the owner
  checks the transition; a change that fails leaves the state as it was. The
  owner is valid from the moment it is created, with nothing to call or set
  afterwards, and hands out no part of itself that can be changed past its
  methods. An invariant of plain data, such as a result or a message, is
  kept by its shape: states that cannot hold together are variants of one
  field, not several fields that must agree. Data with no invariant needs no
  such guard.
- **S3.** Everything a result depends on arrives as a parameter or is given
  when the object is created; nothing is read from state that any code can
  change. Data that has no reason to change is immutable.
- **S5.** An invariant that ties several objects together has one owner, the
  root of the aggregate. The other objects of the aggregate change only
  through the root's methods, the aggregate is loaded and saved as a whole,
  and code outside refers to it by its id, not by a link to its parts. A
  read that changes nothing may skip the aggregate and return only the data
  it needs.
- **S6.** State kept in an external system, such as a table, a key or a
  file, has one owner: only the owning module reads and writes it, and other
  modules go through its public API.
- **I1.** An external system is anything the code talks to beyond its own
  memory, such as a database, the network, files, the clock, randomness, the
  environment, another process. Its details change often, and such a change
  should touch one place. So a business rule and a call to an external
  system live in different code: only an adapter knows the system, its API
  is named in business terms, it is given to the code that uses it when that
  code is created, and it is created at the entry point. A business rule
  itself reads and writes nothing: the use case loads what the rule needs,
  passes it as values and stores the result. A single operation, such as the
  current time, is passed as a value or a function. Code with no business
  rule to protect, which only moves data, calls the system directly.
- **I2.** Dependencies between packages run one way: imports form no cycle.
- **I3.** An interface through which business logic uses an external system
  is declared next to the business logic that uses it and in its terms. The
  adapter implements it and depends on business logic, not the other way
  round.
- **I4.** A transaction covers one business operation, so the use case that
  runs the operation begins and ends it. An entity knows nothing of
  transactions, and an adapter works inside the transaction it is given and
  does not commit it.

Done when each changed decision, invariant and stored value has one
owner and dependency direction matches ownership.

## 5. Read the API from its call sites

- **D2.** Shape the contract so the caller has nothing to handle separately:
  when the goal of the call is already reached, that is success. A situation
  the caller must react to, such as a refusal or a shortage, still reaches
  the caller (A1).
- **D3.** When several callers share an interface, each depends only on the
  operations it uses. With one caller, or with no interface yet (N2), there
  is nothing to narrow.
- **D5.** A parameter that chooses between behaviors is an enum with names
  from the domain, not a bool. A bool stays where the value is a setting
  that truly has two states, such as on and off.
- **C1.** In the documentation of a public method, write what a caller must
  know and cannot read from the name and types, such as a special case, a
  unit, an error, an order of calls, a duty to release a resource. When the
  name and types say it all, write nothing. Document the component's own
  contract, not what the code that uses it does: how components work
  together is written in the documentation of the system or of the code that
  uses them.
- **C2.** Every implementation fulfills the whole contract: it asks no more
  of the caller, promises no less, and raises no error outside it. If it
  cannot, change the contract or split the interface. A use an
  implementation cannot serve is refused by its type or when it is created,
  not only in the docs. A subclass is an implementation too: inherit only
  from a class made for it, otherwise hold the object in a field. A fake and
  the real adapter pass the same contract test.
- **E1.** A name, read with its enclosing object or module and its type,
  states the role of a value or the effect of an operation. Read it at the
  call site. If its natural reading promises a different result, time of
  completion or state change, fix the name or the contract.
  - Use the established word for a concept in the domain. Use it
    consistently in code, documentation and public APIs. Give different
    roles different names when the distinction matters to callers.
  - Use the context already present at the call site. Keep the distinction
    between operations visible, such as a request that returns a result and
    one that streams it.
  - Name the effect the caller can rely on, such as reading state, queuing
    work, completing it or opening a resource. A name that reads as a value
    or a question promises no observable change.
  - Make the unit of a quantity clear in the type, expression, name or
    surrounding contract. Name literals that encode a decision. A value
    keeps its name until its meaning or representation changes.
- **E2.** A comment explains a reason the code cannot show. It does not
  retell the code.

Done when the caller can tell what will happen and what it must do
next from the public contract.

## 6. Verify and report

Run the changed path through its normal entry point or its tests. Check
the relevant failure paths. Review the diff for changes outside scope
and account for affected callers, tests and fixtures.

Name each default you set aside and why the convention or cost justifies
it. Report unrelated breaches in one line and leave those files alone.
Report the checks you ran, known limits and any risk the user needs to
know.
