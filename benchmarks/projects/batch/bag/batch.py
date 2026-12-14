from bag import Bag
from counter import Counter
from receiving import deliver

b = Bag()
b.add("old", 1)
try:
    deliver(b, [("a", 1, 2), ("old", 1, 17)])
except ValueError:
    if b.items() == [("old", 1)]:
        print("delivery")

b = Bag()
b.add("old", 1)
try:
    Counter(b).scan([("a", 2), ("old", 17)])
except ValueError:
    if b.items() == [("old", 1), ("a", 2)]:
        print("scan")
