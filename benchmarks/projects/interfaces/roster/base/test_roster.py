from roster import Roster
import unittest


class Existing(unittest.TestCase):
    def test_member(self):
        r = Roster()
        r.join("A")
        r.members().clear()
        self.assertRaises(ValueError, r.join, "A")
        self.assertEqual(r.members(), ["A"])
