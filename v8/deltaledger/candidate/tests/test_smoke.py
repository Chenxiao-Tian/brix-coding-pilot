"""Public behavioral examples; no implementation algorithm is prescribed."""
from collections import Counter
import tempfile
import unittest
from ivm import Engine

class PublicExamples(unittest.TestCase):
    def test_projection_preserves_bag_multiplicity(self):
        plan = {"sources": {"items": 2}, "nodes": [
            {"id": "keys", "op": "project", "input": "items", "columns": [0]},
        ], "outputs": ["keys"]}
        engine = Engine(plan)
        try:
            receipt = engine.commit("load", [("items", ("a", 1), 2), ("items", ("a", 2), 1)])
            self.assertEqual(receipt, {"version": 1, "deltas": {"keys": Counter({("a",): 3})}})
            self.assertEqual(engine.snapshot("keys"), Counter({("a",): 3}))
        finally:
            engine.close()


    def test_one_commit_changes_both_join_inputs(self):
        plan = {"sources": {"left": 1, "right": 1}, "nodes": [
            {"id": "pairs", "op": "join", "left": "left", "right": "right",
             "left_on": [0], "right_on": [0]},
        ], "outputs": ["pairs"]}
        engine = Engine(plan)
        try:
            engine.commit("start", [("left", (7,), 2), ("right", (7,), 3)])
            receipt = engine.commit("change", [("left", (7,), -1), ("right", (7,), 2)])
            self.assertEqual(engine.snapshot("pairs"), Counter({(7, 7): 5}))
            self.assertEqual(receipt["deltas"]["pairs"], Counter({(7, 7): -1}))
        finally:
            engine.close()


    def test_group_result_changes_when_a_value_is_removed(self):
        plan = {"sources": {"values": 2}, "nodes": [
            {"id": "stats", "op": "group", "input": "values", "keys": [0], "value": 1},
        ], "outputs": ["stats"]}
        engine = Engine(plan)
        try:
            engine.commit("start", [("values", ("a", 2), 1), ("values", ("a", 5), 2)])
            receipt = engine.commit("remove", [("values", ("a", 2), -1)])
            self.assertEqual(engine.snapshot("stats"), Counter({("a", 2, 10, 5): 1}))
            self.assertEqual(receipt["deltas"]["stats"],
                             Counter({("a", 2, 10, 5): 1, ("a", 3, 12, 2): -1}))
        finally:
            engine.close()


if __name__ == "__main__":
    unittest.main()
