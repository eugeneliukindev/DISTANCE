import json
from queueing import Queue
from jobs_io import append_csv, append_json


def add(q, n):
    q.add("a", n)


def csv(q, n):
    append_csv(q, f"a,{n}")


def wire(q, n):
    append_json(q, json.dumps([{"job": "a", "count": n}]))


for route in (add, csv, wire):
    q = Queue()
    route(q, 120)
    assert q.jobs() == [("a", 120)]
    q = Queue()
    try:
        route(q, 121)
    except ValueError:
        assert q.jobs() == []
        print(route.__name__)
