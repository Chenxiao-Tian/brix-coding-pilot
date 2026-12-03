"""Public JSONL protocol and complete validation for AsterScope."""
import json
import re
import sys
from dataclasses import dataclass, field

sys.setrecursionlimit(20000)
NAME = re.compile(r"[A-Za-z_][A-Za-z_0-9]{0,63}\Z")
DECIMAL = re.compile(r"(?:0|[1-9][0-9]*)\Z")
BITS = re.compile(r"[01]*\Z")


class TaskError(Exception):
    pass


def require(condition, code="E_SCHEMA"):
    if not condition:
        raise TaskError(code)


def shape(value, required, optional=()):
    require(type(value) is dict)
    require(set(required) <= value.keys() <= set(required) | set(optional))


def name(value):
    require(type(value) is str and NAME.fullmatch(value) is not None)


def integer(value, lo, hi):
    require(type(value) is int)
    require(lo <= value <= hi, "E_RANGE")


def map_names(value):
    require(type(value) is dict)
    for key in value:
        name(key)


def topo(items, dependencies):
    state, order = {}, []
    def visit(key):
        require(key in items, "E_REFERENCE")
        if state.get(key) == 2:
            return
        require(state.get(key) != 1, "E_CYCLE")
        state[key] = 1
        for child in dependencies[key]:
            visit(child)
        state[key] = 2
        order.append(key)
    for key in sorted(items):
        visit(key)
    return order


@dataclass
class Model:
    bits: int
    nodes: dict
    formulas: dict
    transition: str
    node_order: list
    formula_order: list
    cache: dict = field(default_factory=dict)


def validate_model(bits, nodes, formulas, transition):
    integer(bits, 1, 80)
    map_names(nodes)
    map_names(formulas)
    name(transition)
    require(len(nodes) <= 4096 and len(formulas) <= 256, "E_LIMIT")
    node_deps, uses_next = {}, {}
    for key, node in nodes.items():
        require(type(node) is dict and type(node.get("kind")) is str)
        kind = node["kind"]
        if kind == "const":
            shape(node, ("kind", "value"))
            require(type(node["value"]) is bool)
            node_deps[key] = []
        elif kind in ("state", "next"):
            shape(node, ("kind", "index"))
            integer(node["index"], 0, bits-1)
            node_deps[key] = []
        elif kind == "not":
            shape(node, ("kind", "arg"))
            node_deps[key] = [node["arg"]]
        elif kind in ("and", "or", "xor"):
            shape(node, ("kind", "left", "right"))
            node_deps[key] = [node["left"], node["right"]]
        elif kind == "ite":
            shape(node, ("kind", "if", "then", "else"))
            node_deps[key] = [node["if"], node["then"], node["else"]]
        else:
            raise TaskError("E_SCHEMA")
        for child in node_deps[key]:
            name(child)
    node_order = topo(nodes, node_deps)
    require(transition in nodes, "E_REFERENCE")
    for key in node_order:
        uses_next[key] = nodes[key]["kind"] == "next" or any(uses_next[c] for c in node_deps[key])
    formula_deps = {}
    for key, expr in formulas.items():
        require(type(expr) is dict and type(expr.get("kind")) is str)
        kind = expr["kind"]
        if kind == "pred":
            shape(expr, ("kind", "node"))
            name(expr["node"])
            require(expr["node"] in nodes, "E_REFERENCE")
            require(not uses_next[expr["node"]], "E_STATE")
            formula_deps[key] = []
        elif kind in ("not", "ex", "ax", "eg"):
            shape(expr, ("kind", "arg"))
            formula_deps[key] = [expr["arg"]]
        elif kind in ("and", "or"):
            shape(expr, ("kind", "left", "right"))
            formula_deps[key] = [expr["left"], expr["right"]]
        elif kind == "eu":
            shape(expr, ("kind", "stay", "goal"))
            formula_deps[key] = [expr["stay"], expr["goal"]]
        elif kind == "feg":
            shape(expr, ("kind", "stay", "justice"))
            require(type(expr["justice"]) is list)
            require(len(expr["justice"]) <= 16, "E_LIMIT")
            formula_deps[key] = [expr["stay"], *expr["justice"]]
        else:
            raise TaskError("E_SCHEMA")
        for child in formula_deps[key]:
            name(child)
    formula_order = topo(formulas, formula_deps)
    return Model(bits, dict(nodes), dict(formulas), transition, node_order, formula_order)


class Session:
    def __init__(self, backend):
        self.backend = backend
        self.models = {}

    def apply(self, command):
        require(type(command) is dict and type(command.get("op")) is str)
        op = command["op"]
        if op == "create":
            shape(command, ("op", "revision", "bits", "nodes", "formulas", "transition"))
            rev = command["revision"]
            name(rev)
            require(rev not in self.models, "E_EXISTS")
            require(len(self.models) < 128, "E_LIMIT")
            model = validate_model(command["bits"], command["nodes"], command["formulas"], command["transition"])
            self.models[rev] = model
            return {"ok": True, "revision": rev}
        if op == "derive":
            shape(command, ("op", "revision", "parent", "patch"))
            rev, parent = command["revision"], command["parent"]
            name(rev)
            name(parent)
            require(rev not in self.models, "E_EXISTS")
            require(parent in self.models, "E_MISSING")
            require(len(self.models) < 128, "E_LIMIT")
            patch = command["patch"]
            shape(patch, (), ("nodes", "formulas", "transition"))
            model = self.models[parent]
            updated = []
            for fieldname in ("nodes", "formulas"):
                target = dict(getattr(model, fieldname))
                edits = patch.get(fieldname, {})
                map_names(edits)
                for key, value in edits.items():
                    if value is None:
                        require(key in target, "E_REFERENCE")
                        del target[key]
                    else:
                        target[key] = value
                updated.append(target)
            child = validate_model(model.bits, *updated, patch.get("transition", model.transition))
            self.models[rev] = child
            return {"ok": True, "revision": rev}
        if op == "drop":
            shape(command, ("op", "revision"))
            rev = command["revision"]
            name(rev)
            require(rev in self.models, "E_MISSING")
            del self.models[rev]
            return {"ok": True, "revision": rev}
        if op == "query":
            shape(command, ("op", "revision", "formula", "requests"))
            rev, formula = command["revision"], command["formula"]
            name(rev)
            name(formula)
            require(rev in self.models, "E_MISSING")
            model = self.models[rev]
            require(formula in model.formulas, "E_REFERENCE")
            requests = command["requests"]
            require(type(requests) is list)
            require(1 <= len(requests) <= 64, "E_LIMIT")
            for request in requests:
                require(type(request) is dict and type(request.get("kind")) is str)
                kind = request["kind"]
                if kind == "count":
                    shape(request, ("kind",))
                elif kind in ("contains", "rank"):
                    shape(request, ("kind", "state"))
                    require(type(request["state"]) is str)
                    require(len(request["state"]) == model.bits and BITS.fullmatch(request["state"]) is not None, "E_RANGE")
                elif kind == "prefix":
                    shape(request, ("kind", "prefix"))
                    require(type(request["prefix"]) is str)
                    require(len(request["prefix"]) <= model.bits and BITS.fullmatch(request["prefix"]) is not None, "E_RANGE")
                elif kind == "select":
                    shape(request, ("kind", "index"))
                    require(type(request["index"]) is str)
                    require(len(request["index"]) <= 256 and DECIMAL.fullmatch(request["index"]) is not None, "E_RANGE")
                else:
                    raise TaskError("E_SCHEMA")
            values = self.backend.query(model, formula, requests)
            return {"ok": True, "results": [{"kind":r["kind"], "value":v} for r,v in zip(requests, values)]}
        raise TaskError("E_SCHEMA")


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate object key")
        obj[key] = value
    return obj


def main(backend):
    session = Session(backend)
    for line in sys.stdin:
        try:
            command = json.loads(line, object_pairs_hook=unique_object,
                                 parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
        except (ValueError, RecursionError):
            result = {"ok": False, "error": "E_JSON"}
        else:
            try:
                result = session.apply(command)
            except TaskError as error:
                result = {"ok": False, "error": str(error)}
        print(json.dumps(result, separators=(",", ":"), ensure_ascii=True), flush=True)

