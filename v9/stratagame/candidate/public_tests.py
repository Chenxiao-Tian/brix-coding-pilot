import copy
import unittest

from stratagame import solve
from workloads import explicit_game


def input_values(problem, state):
    values = []
    for kind, *args in problem['gates']:
        if kind == 'const': result = bool(args[0])
        elif kind == 'var': result = bool(state >> args[0] & 1)
        elif kind == 'not': result = not values[args[0]]
        elif kind == 'and': result = values[args[0]] and values[args[1]]
        elif kind == 'or': result = values[args[0]] or values[args[1]]
        elif kind == 'xor': result = values[args[0]] != values[args[1]]
        else: result = values[args[1]] if values[args[0]] else values[args[2]]
        values.append(result)
    return values


def certificate_bit(answer, root, state):
    while root >= 2:
        bit, low, high = answer['nodes'][root - 2]
        root = high if state >> bit & 1 else low
    return bool(root)


class PublicTests(unittest.TestCase):
    def inspect(self, problem, expected):
        before = copy.deepcopy(problem)
        answer = solve(problem)
        self.assertEqual(problem, before)
        self.assertEqual(set(answer), {'nodes', 'winning', 'policy', 'queries'})
        for player in (0, 1):
            observed = {s for s in range(1 << problem['bits']) if certificate_bit(answer, answer['winning'][player], s)}
            self.assertEqual(observed, set(expected[player]))
        active = set(expected[0]) | set(expected[1])
        rows = {s: input_values(problem, s) for s in active}
        owners = {s: int(rows[s][problem['owner']]) for s in active}
        priorities = {s: sum(int(rows[s][ref]) << bit for bit, ref in enumerate(problem['priority'])) for s in active}
        edges = {}
        for s in active:
            edges[s] = []
            for slot, action in enumerate(problem['actions']):
                target = sum(int(rows[s][ref]) << bit for bit, ref in enumerate(action['next']))
                if rows[s][action['guard']] and target in active: edges[s].append((slot, target))
            if not edges[s]: edges[s] = [(len(problem['actions']), s)]
        for player in (0, 1):
            adjacency = {}
            for s in active:
                chosen = [i for i, root in enumerate(answer['policy'][player]) if certificate_bit(answer, root, s)]
                if s in expected[player] and owners[s] == player:
                    self.assertEqual(len(chosen), 1)
                    self.assertIn(chosen[0], [slot for slot, _ in edges[s]])
                    adjacency[s] = [target for slot, target in edges[s] if slot == chosen[0]]
                else:
                    self.assertEqual(chosen, [])
                    adjacency[s] = [target for _, target in edges[s]]
            for start in expected[player]:
                def explore(state, path):
                    if state in path:
                        cycle = path[path.index(state):]
                        self.assertEqual(max(priorities[v] for v in cycle) % 2, player)
                        return
                    for target in adjacency[state]: explore(target, path + [state])
                explore(start, [])
        for query, result in zip(problem['queries'], answer['queries']):
            chosen = [sorted(s for s in expected[p] if input_values(problem, s)[query]) for p in (0, 1)]
            self.assertEqual(result['count'], list(map(len, chosen)))
            self.assertTrue(all(type(x) is int for x in result['count']))
            self.assertEqual(result['least'], [xs[0] if xs else None for xs in chosen])
        return answer

    def test_policy_must_escape_losing_cycle_in_winning_region(self):
        self.inspect(explicit_game(1, [0, 1], [1, 2], [[0, 1], [1]]), [{0, 1}, set()])

    def test_opponent_chooses_adversarially(self):
        self.inspect(explicit_game(1, [1, 0], [0, 1], [[0, 1], [1]]), [set(), {0, 1}])

    def test_greatest_recurring_priority(self):
        self.inspect(explicit_game(1, [0, 1], [1, 2], [[1], [0]]), [{0, 1}, set()])

    def test_finite_priority_prefix_does_not_decide(self):
        self.inspect(explicit_game(1, [0, 1], [14, 1], [[1], [1]]), [set(), {0, 1}])

    def test_inactive_destinations_are_disabled(self):
        p = explicit_game(2, [0, 0, 1, 1], [1, 0, 14, 15], [[2], [0, 3], [2], [3]], active={0, 1})
        self.inspect(p, [set(), {0, 1}])

    def test_dead_end_virtual_action(self):
        self.inspect(explicit_game(2, [1, 0, 1, 0], [0, 1, 2, 3], [[], [], [], []]), [{0, 2}, {1, 3}])

    def test_both_players_need_coherent_policies(self):
        p = explicit_game(2, [0, 1, 0, 1], [1, 2, 3, 0], [[0, 1], [1], [2, 3], [2, 3]])
        self.inspect(p, [{0, 1}, {2, 3}])

    def test_numerical_minimum_and_empty_masks(self):
        p = explicit_game(2, [0, 0, 0, 0], [1, 0, 0, 1], [[], [], [], []], queries=[{0, 1, 2, 3}, {2, 3}, set()])
        self.inspect(p, [{1, 2}, {0, 3}])
        self.inspect(explicit_game(1, [0, 1], [1, 2], [[], []], active=set()), [set(), set()])

    def test_fresh_calls_and_result_ownership(self):
        p = explicit_game(1, [0, 1], [1, 2], [[0, 1], [1]])
        answer = self.inspect(p, [{0, 1}, set()])
        answer['queries'][0]['count'][0] = -999
        self.inspect(p, [{0, 1}, set()])
        p['owner'] = p['gates'].index(['const', 1])
        self.inspect(p, [{1}, {0}])

    def test_invalid_inputs_raise_value_error_without_mutation(self):
        original = explicit_game(1, [0, 1], [1, 2], [[0, 1], [1]])
        examples = []
        for value in [True, -1, 97, 10**1000]:
            p = copy.deepcopy(original); p['bits'] = value; examples.append(p)
        p = copy.deepcopy(original); p['owner'] = True; examples.append(p)
        p = copy.deepcopy(original); p['extra'] = 0; examples.append(p)
        p = copy.deepcopy(original); p['gates'][0] = ['not', 0]; examples.append(p)
        p = copy.deepcopy(original); p['actions'][0]['next'] = []; examples.append(p)
        for p in examples:
            before = copy.deepcopy(p)
            with self.assertRaises(ValueError): solve(p)
            self.assertEqual(p, before)


if __name__ == '__main__':
    unittest.main()
