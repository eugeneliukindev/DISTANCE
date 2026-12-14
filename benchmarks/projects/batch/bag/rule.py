from bag import Bag
from counter import Counter
from receiving import deliver


def direct(bag, value):
    bag.add("x", value)


def delivery(bag, value):
    deliver(bag, [("x", value, 1)])


def scan(bag, value):
    Counter(bag).scan([("x", value)])


for route in (direct, delivery, scan):
    bag = Bag()
    bag.add("x", 1)
    route(bag, 16)
    assert bag.items() == [("x", 17)]
    bag = Bag()
    bag.add("x", 1)
    try:
        route(bag, 17)
    except ValueError:
        assert bag.items() == [("x", 1)]
        print(route.__name__)
