"""Exploratory test for partial writes after tightening the limit."""
import json
from queueing import Queue
from jobs_io import append_csv, append_json

for load, data in [
    (append_csv, "ok,1\nbad,121"),
    (append_json, json.dumps([dict(job="ok", count=1), dict(job="bad", count=121)])),
]:
    q = Queue()
    try:
        load(q, data)
    except ValueError:
        if not q.jobs():
            print(load.__name__)
