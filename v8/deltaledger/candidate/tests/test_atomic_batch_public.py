from collections import Counter
import unittest

from ivm import Engine


class AtomicGraphBatchPublicTests(unittest.TestCase):
    def test_path_splice_observes_only_final_graph(self):
        engine = Engine({'sources': {'edges': 2},
                         'nodes': [{'id': 'r', 'op': 'reach', 'input': 'edges'}],
                         'outputs': ['r']})
        engine.commit('seed', [('edges', (i, i+1), 1) for i in range(4)])
        # Move vertex 2 before vertex 0: final path 2 -> 0 -> 1 -> 3 -> 4.
        batch = [('edges', (1, 2), -1), ('edges', (2, 3), -1),
                 ('edges', (1, 3), 1), ('edges', (2, 0), 1)]
        receipt = engine.commit('splice', batch)
        self.assertEqual(receipt, {'version': 2, 'deltas': {'r': Counter({
            (0, 2): -1, (1, 2): -1, (2, 0): 1, (2, 1): 1})}})
        self.assertFalse(any(source == destination for source, destination in engine.snapshot('r')))


if __name__ == '__main__':
    unittest.main()
