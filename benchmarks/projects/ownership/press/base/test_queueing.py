import unittest
from panel import Panel
from queueing import Queue


class Printing(unittest.TestCase):
    def test_queue(self):
        q = Queue()
        q.add("a", 3)
        panel = Panel(q)
        self.assertEqual(panel.total(), 3)
        q.cancel("a")
        self.assertEqual(panel.total(), 0)
