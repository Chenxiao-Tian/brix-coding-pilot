"""Public recursive-view input/output examples."""
from collections import Counter
import unittest
from ivm import Engine


class ReachExamples(unittest.TestCase):
    def test_directed_cycle_and_removing_its_closing_edge(self):
        plan = {"sources": {"edges": 2}, "nodes": [{"id": "r", "op": "reach", "input": "edges"}], "outputs": ["r"]}
        e = Engine(plan)
        try:
            e.commit("chain", [("edges", ("a", "b"), 1), ("edges", ("b", "c"), 1)])
            self.assertEqual(e.snapshot("r"), Counter({("a", "b"): 1, ("a", "c"): 1, ("b", "c"): 1}))
            e.commit("cycle", [("edges", ("c", "a"), 1)])
            self.assertEqual(e.snapshot("r"), Counter({(a,b):1 for a in "abc" for b in "abc"}))
            receipt = e.commit("remove", [("edges", ("c", "a"), -1)])
            self.assertEqual(receipt["deltas"]["r"], Counter({("a","a"):-1,("b","a"):-1,("b","b"):-1,("c","a"):-1,("c","b"):-1,("c","c"):-1}))
        finally:
            e.close()

    def test_edge_multiplicity_and_shared_recursive_inputs(self):
        plan = {"sources": {"edges": 2}, "nodes": [
            {"id":"twice","op":"union","inputs":["r","r"]},
            {"id":"r","op":"reach","input":"edges"}],"outputs":["r","twice"]}
        e = Engine(plan)
        try:
            e.commit("seed", [("edges", (None, 7), 2)])
            self.assertEqual(e.snapshot("r"), Counter({(None, 7):1}))
            self.assertEqual(e.snapshot("twice"), Counter({(None, 7):2}))
            self.assertEqual(e.commit("one-copy", [("edges", (None, 7), -1)])["deltas"], {"r":Counter(),"twice":Counter()})
            e.commit("last-copy", [("edges", (None, 7), -1)])
            self.assertEqual(e.snapshot("r"), Counter())
        finally:
            e.close()


if __name__ == "__main__":
    unittest.main()
