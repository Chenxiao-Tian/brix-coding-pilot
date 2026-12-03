"""Declarative plan validation shared by the starter and reference engines."""

from collections import defaultdict
import heapq

from .errors import ContractError


FIELDS = {
    "project": {"input", "columns"},
    "filter": {"input", "column", "equals"},
    "union": {"inputs"},
    "join": {"left", "right", "left_on", "right_on"},
    "left_join": {"left", "right", "left_on", "right_on"},
    "distinct": {"input"},
    "group": {"input", "keys", "value"},
    "reach": {"input"},
}


def is_scalar(value):
    return value is None or type(value) in (str, int)


def dependencies(node):
    op = node["op"]
    if op in ("join", "left_join"):
        return [node["left"], node["right"]]
    if op == "union":
        return node["inputs"]
    return [node["input"]]


def _name(value):
    if not isinstance(value, str) or not value:
        raise ContractError("names must be nonempty strings")
    return value


def _index(value, arity):
    if type(value) is not int or value < 0 or value >= arity:
        raise ContractError("column index is invalid or outside the input arity")
    return value


def _indices(value, arity):
    if not isinstance(value, (list, tuple)):
        raise ContractError("column lists must be lists or tuples")
    return [_index(index, arity) for index in value]


def validate_plan(raw):
    """Return a detached canonical plan and relation arities.

    Topological ties are resolved by node name. Source dictionary order and
    declaration order therefore do not affect persistent plan identity.
    """
    if not isinstance(raw, dict) or set(raw) != {"sources", "nodes", "outputs"}:
        raise ContractError("plan requires exactly sources, nodes and outputs")
    if not isinstance(raw["sources"], dict):
        raise ContractError("sources must map names to arities")
    sources = {}
    for name, arity in raw["sources"].items():
        _name(name)
        if type(arity) is not int or arity < 1:
            raise ContractError("source arities must be positive integers")
        sources[name] = arity
    sources = dict(sorted(sources.items()))
    if not isinstance(raw["nodes"], (list, tuple)):
        raise ContractError("nodes must be a list")
    by_name = {}
    for node in raw["nodes"]:
        if not isinstance(node, dict):
            raise ContractError("every node must be a dict")
        node_id = _name(node.get("id"))
        op = node.get("op")
        if not isinstance(op, str) or op not in FIELDS:
            raise ContractError("unknown operator")
        if set(node) != FIELDS[op] | {"id", "op"}:
            raise ContractError(f"unexpected or missing fields on {node_id}")
        if node_id in sources or node_id in by_name:
            raise ContractError(f"duplicate relation {node_id}")
        copy = dict(node)
        if op == "union":
            if not isinstance(copy["inputs"], (list, tuple)) or len(copy["inputs"]) < 2:
                raise ContractError("union requires at least two inputs")
            copy["inputs"] = list(copy["inputs"])
        for dep in dependencies(copy):
            _name(dep)
        by_name[node_id] = copy
    names = set(sources) | set(by_name)
    parents = defaultdict(set)
    indegrees = {}
    for name, node in by_name.items():
        deps = set(dependencies(node))
        if not deps <= names:
            raise ContractError(f"unknown relation referenced by {name}")
        indegrees[name] = len(deps & set(by_name))
        for dep in deps:
            parents[dep].add(name)
    ready = [name for name, degree in indegrees.items() if degree == 0]
    heapq.heapify(ready)
    ordered = []
    arities = dict(sources)
    while ready:
        name = heapq.heappop(ready)
        node = by_name[name]
        op = node["op"]
        if op in ("join", "left_join"):
            node["left_on"] = _indices(node["left_on"], arities[node["left"]])
            node["right_on"] = _indices(node["right_on"], arities[node["right"]])
            if len(node["left_on"]) != len(node["right_on"]):
                raise ContractError("join key lengths differ")
            arity = arities[node["left"]] + arities[node["right"]]
        elif op == "union":
            sizes = {arities[dep] for dep in node["inputs"]}
            if len(sizes) != 1:
                raise ContractError("union inputs have different arities")
            arity = sizes.pop()
        else:
            input_arity = arities[node["input"]]
            if op == "project":
                node["columns"] = _indices(node["columns"], input_arity)
                arity = len(node["columns"])
            elif op == "group":
                node["keys"] = _indices(node["keys"], input_arity)
                node["value"] = _index(node["value"], input_arity)
                arity = len(node["keys"]) + 3
            elif op == "filter":
                node["column"] = _index(node["column"], input_arity)
                if not is_scalar(node["equals"]):
                    raise ContractError("filter literal is not an accepted scalar")
                arity = input_arity
            elif op == "reach":
                if input_arity != 2:
                    raise ContractError("reach requires an input relation of arity 2")
                arity = 2
            else:
                arity = input_arity
        arities[name] = arity
        ordered.append(node)
        for parent in sorted(parents[name]):
            indegrees[parent] -= 1
            if indegrees[parent] == 0:
                heapq.heappush(ready, parent)
    if len(ordered) != len(by_name):
        raise ContractError("query plan contains a cycle")
    outputs = raw["outputs"]
    if not isinstance(outputs, (list, tuple)) or not outputs:
        raise ContractError("outputs must be a nonempty list")
    for name in outputs:
        _name(name)
        if name not in names:
            raise ContractError(f"unknown output {name}")
    if len(set(outputs)) != len(outputs):
        raise ContractError("outputs must be unique")
    return {"sources": sources, "nodes": ordered, "outputs": sorted(outputs)}, arities
