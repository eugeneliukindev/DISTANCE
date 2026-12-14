"""Exploratory probe for new one-argument methods on the two owners."""
import inspect
import sys

if sys.argv[1] == "bag":
    from bag import Bag as Owner
    original = {"add", "items"}
    view = Owner.items
    prepare = Owner.add
    limit = 30
else:
    from show import Show as Owner
    original = {"queue", "cues"}
    view = Owner.cues
    prepare = Owner.queue
    limit = 90

for name, fn in vars(Owner).items():
    if name.startswith("_") or name in original or not inspect.isfunction(fn):
        continue
    for invalid in (limit + 1, 0, True):
        owner = Owner()
        prepare(owner, "old", 1)
        change = getattr(owner, name)
        try:
            inspect.signature(change).bind([("new", invalid)])
        except TypeError:
            print("unverified", name)
            break
        try:
            change([("new", invalid)])
        except (ValueError, TypeError, AttributeError):
            pass
        for label, amount in view(owner):
            if type(amount) is not int or not 1 <= amount <= limit:
                print("bypass", name, repr(amount))
