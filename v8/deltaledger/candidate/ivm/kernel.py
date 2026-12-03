"""Legacy materialized-view kernel.

This implementation maintains exact bag semantics by rebuilding complete
derived relations for each transaction. It is usable for small deployments;
the engineering task is to preserve behavior while meeting the published
localized-update resource requirement.
"""

from collections import Counter, defaultdict

from .bags import accumulate, nonzero, normalize_changes
from .errors import ContractError
from .plan import validate_plan


def _key(row, columns):
    return tuple(row[index] for index in columns)


def _evaluate(node, states, arities):
    """Evaluate one complete relation against a consistent prospective state."""
    op = node["op"]
    result = Counter()
    if op == "project":
        for row, weight in states[node["input"]].items():
            result[_key(row, node["columns"])] += weight
    elif op == "filter":
        result = Counter({row: weight for row, weight in states[node["input"]].items()
                          if row[node["column"]] == node["equals"]})
    elif op == "union":
        for relation in node["inputs"]:
            for row, weight in states[relation].items():
                result[row] += weight
    elif op in ("join", "left_join"):
        index = defaultdict(list)
        for right, weight in states[node["right"]].items():
            index[_key(right, node["right_on"])].append((right, weight))
        padding = (None,) * arities[node["right"]]
        for left, left_weight in states[node["left"]].items():
            matches = index.get(_key(left, node["left_on"]), ())
            for right, right_weight in matches:
                result[left + right] += left_weight * right_weight
            if not matches and op == "left_join":
                result[left + padding] += left_weight
    elif op == "distinct":
        result = Counter({row: 1 for row in states[node["input"]]})
    elif op == "group":
        groups = {}
        for row, weight in states[node["input"]].items():
            value = row[node["value"]]
            if type(value) is not int:
                raise ContractError("group values must be integers, not bool or null")
            key = _key(row, node["keys"])
            if key in groups:
                count, total, minimum = groups[key]
                groups[key] = (count + weight, total + value * weight, min(minimum, value))
            else:
                groups[key] = (weight, value * weight, value)
        for key, aggregate in groups.items():
            result[key + aggregate] = 1
    elif op == "reach":
        graph = defaultdict(set)
        vertices = set()
        for (source, destination), weight in states[node["input"]].items():
            graph[source].add(destination)
            vertices.add(source)
            vertices.add(destination)
        for source in vertices:
            visited = set()
            pending = list(graph.get(source, ()))
            while pending:
                destination = pending.pop()
                if destination in visited:
                    continue
                visited.add(destination)
                pending.extend(graph.get(destination, ()))
            for destination in visited:
                result[(source, destination)] = 1
    return result


class Kernel:
    def __init__(self, plan):
        self.plan, self.arities = validate_plan(plan)
        self.outputs = tuple(self.plan["outputs"])
        self.states = {name: Counter() for name in self.arities}

    def normalize(self, changes):
        return normalize_changes(changes, self.plan["sources"], self.states)

    def preview(self, normalized):
        prospective = {name: self.states[name].copy() for name in self.plan["sources"]}
        for name, delta in normalized.items():
            accumulate(prospective[name], delta)
        for node in self.plan["nodes"]:
            prospective[node["id"]] = _evaluate(node, prospective, self.arities)
        deltas = {}
        for name, after in prospective.items():
            delta = after.copy()
            delta.subtract(self.states[name])
            deltas[name] = nonzero(delta)
        return deltas

    def apply(self, deltas):
        for name, delta in deltas.items():
            accumulate(self.states[name], delta)

    def snapshot(self, name):
        if not isinstance(name, str) or name not in self.states:
            raise ContractError("unknown relation")
        return self.states[name].copy()
