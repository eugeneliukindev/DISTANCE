# DISTANCE

**English** | [Русский](README.ru.md)

**DISTANCE is a guide to code architecture.** Each part of a program should know only what it needs about the others.

You can see a good boundary in the next change. When a rule changes, you can update it in one place. When a module changes its internal representation, callers can keep using the same interface.

The principles apply across languages and domains. Choose the layers, directory structure and patterns that fit the problem. Examples use pseudocode.

## Choose one format

Both formats contain the same architecture rules. Each works on its own.

- **Project rules.** Copy [AGENTS.md](AGENTS.md) to your project root to apply DISTANCE by default. If the file exists, merge the rules into it.
- **Skill.** Copy the [distance folder](skills/distance) to `.agents/skills/distance/` in your project. In Codex, try `$distance Design the public API for importing documents.` You can keep your existing AGENTS.md as it is.

For a separate review of an existing change, see [distance-check](skills/distance-check).

## Start with the call

Imagine a mixer with two buttons and a dial. Before writing the implementation, put the calls that the panel and dial need side by side.

```text
mixer.louder()
mixer.quieter()
mixer.turn(delta_db)
```

The receiver already tells us which device we are using. The buttons express intent. The dial supplies a precise change, so the unit matters in that call.

Both buttons change the level by 3 dB. If one method calls `turn(3)` and the other calls `turn(-3)`, the same decision lives in two places. Let the mixer define the step once and enforce the level limits through one operation shared by all three calls.

**Try the next change.** Tomorrow the step becomes 5 dB. Both buttons should follow the new setting. The dial should still be able to add exactly 1 dB.

Now suppose the user can choose a different step for each panel. The panel gets to decide the step. The mixer still owns the level limits. Where the boundary belongs depends on what must vary independently.

## The eight principles of DISTANCE

Pick the question that fits your change. For a quick review, use the [six checks](#six-checks-for-a-change) at the end.

| Question | Principle |
|---|---|
| Which details can a function hide? | [D - Deep](#d---deep) |
| Can I replace one part without rewriting the rest? | [I - Independent](#i---independent) |
| Who keeps the data correct? | [S - Single owner](#s---single-owner) |
| Where should I check and convert input? | [T - Translate at boundaries](#t---translate-at-boundaries) |
| What happens if a step fails? | [A - Account for failure](#a---account-for-failure) |
| Do I need this extra code? | [N - Needed now](#n---needed-now) |
| What does the operation promise? | [C - Contract](#c---contract) |
| Can I tell what a call does by reading it? | [E - Evident](#e---evident) |

## D - Deep

A useful function saves you from having to learn how it works. The same goes for a module or a whole library.

Compare two calls for the same action. With `shorten(labels.title(key), 24)`, every menu has to know the standard width. With `labels.caption(key)`, the menu asks for the usual caption. A preview with less space can ask for `labels.caption(key, width=12)`. The caller supplies only the choice it owns.

### D1. Group code by what it needs to know

Ask what you would have to edit if the rules for line breaks changed. The code that chooses a break and the code that measures how much fits belong close together. The rules for saving a document can change independently. Keep them separate.

### D2. Hide steps that everyone repeats

Suppose every view has to measure the text before it can wrap a line.

```text
letters = shape(text, font)
widths = measure(letters)
lines = wrap(letters, widths, width)
```

If all views need is the finished lines, let one function handle the sequence and pick the defaults.

```text
lines = layout(text, font, width)
```

The view still chooses the font and width. A tool that positions a cursor might need individual measurements too. Expose them when that need arises.

### D3. Give a new function a job you can name

`find_line_break` gives a name to a decision. A reader can guess what goes in and what comes back. Splitting a long formula into `step1` and `step2` makes the reader visit three places to understand one calculation. Length alone tells you little about where to split.

### D4. Keep internal details private

A public setter can expose just as much as a field. If a playlist has a time limit, `replace_tracks(rows)` must enforce it even when called directly. If callers only append tracks, offer `append(tracks)` and keep replacement private.

Every helper, field or file that others use directly becomes harder to change. Keep those details inside the module or package. If several callers reach into a private file, find out which operation they are missing.

**Check.** Can someone use the function correctly without opening its body?

## I - Independent

Compose operations where the whole task is visible. A print command can read the page width, ask the layout code for lines and send them to a printer. The layout code needs the width. It can work without a printer, a window or a print command.

### I1. Pass only what the function uses

To calculate the area of a selected shape, pass the shape. Passing the whole editor exposes the document, menus and other state. Passing every coordinate separately forces the caller to know how the shape is built.

### I2. Separate a rule from how it gets its inputs

To check a deadline, you need a point in time. Pass it in and you can test the exact moment the deadline passes without waiting for the clock.

```text
expired(item, now) = item.deadline <= now
```

To measure elapsed time you may need to read a clock twice. In that case pass a way to read it. Keep the order of steps where the whole operation is visible. A function that just copies a file can use the file system directly.

### I3. Keep the caller's choices with the caller

```text
wrap(text, is_mobile) -> wrap(text, available_width)
```

A phone can rotate. A desktop window can shrink. Both views know how much space they have. With the width as input, the same wrapping code also works for print.

Check names, settings, imports, errors, logs, metrics, tests and docs too. A line wrapper that reports a "mobile layout error" still assumes where it runs.

### I4. Let alternatives work independently

A PNG exporter should still work if you remove the JPEG plugin and its libraries. If both need the same color conversion, share that calculation. A wrapper can use another exporter's public operations while leaving its private details alone.

### I5. Break cycles between modules

If the editor imports the exporter and the exporter imports the editor, ask what the exporter needs. Passing the document may remove the second import. Sometimes the cycle shows that you split one idea across two modules. Create a shared module only if you can name what it will do.

**Check.** Replace one implementation. What else has to change, and why?

## S - Single owner

The owner of a rule is the part of the code that can enforce it every time. One function may be enough.

### S1. Keep independent settings separate

Imagine a text editor that wraps lines at 80 characters. The editor and the print preview each have their own copy of that rule. You change the limit to 100. The editor looks right, but the preview still breaks lines at 80.

If both views must show the same page, give them one line layout to display. If the editor wraps to the window and the preview wraps to the paper, each view should choose its own width. They can still share the code that breaks text into lines.

An editor remembers 100 changes. Search returns 100 matches. If someone asks for a longer undo history, should search change too? Give each feature its own limit and default. A fixed fact like the number of seconds in a minute can be a constant.

### S2. Keep the check and the change together

Suppose layer names must be unique. A rule like this, which must hold whenever anyone can see the data, is called an **invariant**.

```text
layers.remove(old)
layers.add(new)
```

If the new name is taken, the old layer may already be gone. A single operation can check the name first and keep the layer in place.

```text
layers.rename(old, new)
```

Check names when you first create the list too. If other code can edit the underlying list directly, it can still bypass the rule.

Suppose you paste three layers and the last name is taken. If paste promises to add all three or leave the drawing untouched, give the list the entire change.

```text
layers.add_all(incoming)
```

Inside `add_all`, call the usual `add` for each layer on a copy of the list. Replace the original contents only after the last operation succeeds.

Try limiting names to 20 characters in `add`. Paste three layers where only the last name is too long. The drawing should stay unchanged without adding a length check to the paste code.

### S3. Make contradictions hard to express

What should a caller do with a result marked successful that also contains an error? Give each outcome its own data.

```text
Result(success, optional_value, optional_error)
-> Success(value) | Failure(error)
```

If your language cannot express these alternatives directly, control how the result is created and which fields can change.

### S4. Know when a copy goes stale

Read the number of selected items from the selection itself. A separate counter needs updating on every change. If a copy or index makes a real difference to speed, decide who updates it and when to discard it.

A search for `cat` can finish after a search for `cats`. Only show the latest search in each window. Try two cases.

- Start both searches in one window. The late result for `cat` must stay hidden.
- Start them in different windows. Both results should appear, each in its own window.

A single "latest search" for the whole editor passes the first check and fails the second. Let each window track its own search. When the window closes, release its search state and ignore late results.

### S5. Decide who releases a resource

If a function opens a file, it closes it on success, error, early return and cancellation. If it receives an open file, the caller keeps that duty unless the two explicitly agree to transfer it. Apply the same rule to locks, subscriptions, background tasks and memory you free by hand.

**Check.** Can any code bypass the rule? Who cleans up if the operation stops halfway?

## T - Translate at boundaries

A boundary is where data enters your code or changes form. A file reader, for example, turns bytes into something the rest of the program can use.

### T1. Check input when you receive it

If a file says an image is 800 pixels wide, check that the width is a positive integer within the supported range before using it. Pass the checked width along. The drawing code can then rely on it. If you read the file again, check the new data.

Apply the same approach to user input, settings, stored records and replies from other systems. Check the properties the code relies on. Leave values alone when they need no check.

### T2. Convert once, where both forms are understood

To tell whether a click landed on a shape, first convert screen coordinates to document coordinates.

```text
hit_test(shape, screen_x, screen_y, zoom, scroll)
-> hit_test(shape, viewport.to_document(pointer))
```

Only the viewport needs to know how zoom and scrolling work. The shape calculation stays the same when zoom changes.

### T3. Keep outside conventions at the edge

If a library returns `-1` for "missing", interpret it where you call the library. Give the rest of the code a result it understands. Do the same for units and error codes. Translate expected errors that the caller can act on, keep the original cause and pass unexpected errors on.

### T4. Choose what goes into a file or message

Adding an internal field such as `last_opened` should leave saved drawings unchanged. List the fields the file format requires. A type that represents a file header can write its own bytes. Add a separate converter when it has a job of its own.

**Check.** If the file format changes, how far into the program do those changes spread?

## A - Account for failure

### A1. Handle errors you can act on

If the file is missing, a file picker can ask the user to choose another. An unexpected bug while reading the file should reach the code that reports errors. Pass failures up until someone can act. A background task with no caller must report its own errors.

### A2. Keep outcomes distinct when they lead to different actions

| Reading a folder | What the program can do |
|---|---|
| The folder is empty | Show an empty list |
| The folder is missing | Offer to create it |
| Access was denied | Explain which permission is missing |

Returning an empty list for all three hides what happened. When two outcomes really mean the same thing to the caller, a single result is enough.

### A3. Decide what changes if a step fails

A filter that overwrites a picture one piece at a time can leave a half-edited image. If the editor promises to keep the original on failure, prepare a replacement first.

```text
candidate = filter_copy(image)
replace_image(candidate)
```

A preview may show progress as it goes. If partial results are useful, say which part is ready and safe to use.

### A4. Keep the first error visible

A write can fail and closing the file can fail too. Keep the write error as the main one and attach the second for diagnosis. If the program needs a fact such as the number of bytes written, return it as data so no one has to parse an error message.

**Check.** Imagine each step failing in turn. What changed? What stayed open? Can you find the original cause?

## N - Needed now

Count the work on both sides of the interface. A few extra lines inside a module can save every caller from repeating the same checks or remembering the order of steps.

### N1. Solve the problem you have

If users want to export plain text, start with plain text. Spend extra care on choices others will depend on, such as a file format or public API. A future exporter can wait until someone needs it.

### N2. Ask what an extra layer buys you

```text
TextExporterFactory.create(PLAIN).export(document)
-> plain_text(document)
```

A direct call is enough for one command. If users can install exporters, you may need a way to register them even when you ship only one. Two similar functions can also serve different purposes. The number of implementations alone cannot tell you when to introduce an interface.

### N3. Reuse an operation when its meaning fits

Two screens may both need a sorted list. If both promise alphabetical order, they can share that operation. If one promises the user's preferred order, keep that choice in the screen even while the default is alphabetical.

**Check.** Remove the new layer. Which problem comes back?

## C - Contract

A **contract** spells out what you need to supply, what the operation promises and what you still have to do afterward.

### C1. Say what the caller can count on

For `open_document(path)`, the name and types might already explain the input and result. Can it create a file? What happens if the file is missing? Who closes it? Put these answers in the API where possible. Document what remains unclear, including the order of calls and how long a result stays valid.

### C2. Keep the same promises in every implementation

A file reader may be able to rewind. A live stream may only move forward. If both promise to read, give them a common read operation. Offer rewind separately where it works. Run the same examples against real and test implementations, including failure cases.

### C3. Make the choices visible

Which of these calls tells you how the image will fit?

```text
resize(800, 600, true, false)
resize(Size(800, 600), fit=Contain)
```

Name distinct modes. A simple on/off setting can stay boolean. Group values that describe one thing or have to agree, such as the two dimensions of a size. A long list of arguments alone gives you no reason to put them all in one object.

### C4. Spare callers unnecessary checks

If `deselect(name)` promises to leave an item unselected, it can succeed when the item was never selected. A function that also promises to return the removed item has to explain what happens when the item is missing.

**Check.** What could someone still get wrong after reading the API?

## E - Evident

### E1. Use one name for one idea

Start with the call you want to read. Let the surrounding code supply context. On a board, `board.move_up(card)` says which way the card goes. `board.move_board_card_up(card)` repeats the context. Shortening it to `board.move(card, -1)` makes the reader guess what the number means.

Use the project's words in code, tests and docs. If an operation stays the same as it passes through modules, keep its verb. Change the name when the data takes a new form, as in a compiler.

```text
source_text -> tokens -> expression
```

### E2. Name what actually happens

| Name | What the reader can expect |
|---|---|
| `find_user` | Looks up a user |
| `get_or_create_user` | Can create a missing user |
| `enqueue` | Returns once the job is in the queue |
| `is_ready` | Checks readiness without changing it |

### E3. Show units and roles

Is `timeout=5` five seconds or five milliseconds? Write `timeout_ms=5` or `timeout=milliseconds(5)`. Once the unit is clear you can stop. Use the same idea to distinguish a source from a destination.

### E4. Explain why a choice matters

```text
# Older readers use these numbers as file tags.
Circle = 1
Line = 2
```

The numbers are easy to see. The comment tells the next person why renumbering would break old files.

**Check.** Read a call and predict the result. Now open the implementation. What surprised you?

## Six checks for a change

| Try this | Ask yourself |
|---|---|
| Change one requirement | Would I have to edit the same rule twice? |
| Replace one implementation | Who else needs to know how it works? |
| Remove a new layer | Which problem comes back? |
| Try a forbidden change and a similar valid one | Does the API block only the forbidden one? |
| Stop halfway with an error | What changed, what stayed open and where is the error? |
| Read just the call | What else do I have to remember to use it safely? |

## Sources and experiments

We [tested one change per paragraph](benchmarks/projects/wording/README.md) across the entire guide. The strongest candidate made the units of a return value visible in the name or type. We then tested it against the original on two other projects.

In the [two-step comparison](benchmarks/projects/evolution/README.md), each agent extended its own code. Adding transition time exposed a transfer that removed segments from one show before the other could accept them.

The [wording experiment](benchmarks/projects/refinement/README.md) compares changes to the rules for designing calls and sharing decisions. Two new tasks check how the winning version handles history limits and caption widths.

In the [API experiment](benchmarks/projects/interfaces/README.md), two solutions put both `join` and `join_all` on the same roster. Each method checked the 12-member limit separately. Lowering the limit in one method still let the other admit a fourth member. The solution that reused `join` for the whole group needed one edit.

The [architecture comparison](benchmarks/projects/architecture/README.md) tests the current guide against Local, Ponytail and no guide. It includes a new pricing task where two clients need the same calculation.

The [guide and skill comparison](benchmarks/projects/transfer/README.md) and the other experiments below cover earlier versions of the instructions.

The [API design comparison](benchmarks/projects/design/README.md) shows how agents named operations for two clients and where they put defaults and validation.

The [Ponytail comparison](benchmarks/projects/comparison/README.md) checks whether smaller edits still work when a shared rule changes. It includes a [standalone experimental guide](benchmarks/projects/comparison/revised.md) that combines DISTANCE with shortcuts inspired by Ponytail. To try it, use its contents as your project AGENTS.md.

The [source review](docs/sources.md) covers the previous edition and uses its rule numbers. The examples and wording here reflect the author's judgment.

In the [batch experiment](benchmarks/projects/batch/README.md), we changed a rule and checked what happened when only the last item failed. The [other experiments](benchmarks/README.md) cover dependencies, error handling and how much code an agent had to change.

## Maintaining the two formats

Edit the rules in [AGENTS.md](AGENTS.md), then run `python3 scripts/sync_skill.py`. Use `python3 scripts/sync_skill.py --check` to check for differences without writing files.
