"""Correct small-state starter. Replace or extend this implementation.

The explicit truth table and graph cannot scale beyond small models. The
E_UNSUPPORTED result is a known starter limitation, not an accepted task result.
"""
from bisect import bisect_left
from protocol import TaskError


class Backend:
    def compile(self, model):
        if model.bits > 9:
            raise TaskError("E_UNSUPPORTED")
        if "explicit" in model.cache:
            return model.cache["explicit"]
        n, size = model.bits, 1 << model.bits
        assignments = size*size
        universe_table = (1 << assignments)-1
        tables = {}
        for key in model.node_order:
            gate = model.nodes[key]
            kind = gate["kind"]
            if kind == "const":
                value = universe_table if gate["value"] else 0
            elif kind in ("state", "next"):
                bit = (2*n if kind == "state" else n)-1-gate["index"]
                run = 1 << bit
                value = (universe_table // ((1 << (2*run))-1)) * (((1 << run)-1) << run)
            elif kind == "not":
                value = universe_table ^ tables[gate["arg"]]
            elif kind in ("and", "or", "xor"):
                x, y = tables[gate["left"]], tables[gate["right"]]
                value = (x & y) if kind == "and" else ((x | y) if kind == "or" else (x ^ y))
            else:
                c, t, e = (tables[gate[k]] for k in ("if", "then", "else"))
                value = (c & t) | ((universe_table ^ c) & e)
            tables[key] = value
        relation, rowmask = tables[model.transition], (1 << size)-1
        edges = [{t for t in range(size) if (relation >> (s*size+t)) & 1} for s in range(size)]
        atoms = {}
        for key, formula in model.formulas.items():
            if formula["kind"] == "pred":
                table = tables[formula["node"]]
                atoms[key] = frozenset(s for s in range(size) if (table >> (s*size)) & 1)
        compiled = (edges, atoms, {}, frozenset(range(size)))
        model.cache["explicit"] = compiled
        return compiled

    def fair(self, edges, allowed, justices):
        index, low, stack, active, accepting = {}, {}, [], set(), set()
        serial = 0
        def visit(u):
            nonlocal serial
            index[u] = low[u] = serial
            serial += 1
            stack.append(u)
            active.add(u)
            for v in edges[u] & allowed:
                if v not in index:
                    visit(v)
                    low[u] = min(low[u], low[v])
                elif v in active:
                    low[u] = min(low[u], index[v])
            if low[u] == index[u]:
                component = set()
                while True:
                    v = stack.pop()
                    active.remove(v)
                    component.add(v)
                    if v == u:
                        break
                if (len(component) > 1 or u in edges[u]) and all(component & justice for justice in justices):
                    accepting.update(component)
        for u in allowed:
            if u not in index:
                visit(u)
        reverse = {u:set() for u in allowed}
        for u in allowed:
            for v in edges[u] & allowed:
                reverse[v].add(u)
        work = list(accepting)
        while work:
            u = work.pop()
            for v in reverse[u]-accepting:
                accepting.add(v)
                work.append(v)
        return frozenset(accepting)

    def solve(self, model, key):
        edges, atoms, cache, universe = self.compile(model)
        if key in cache:
            return cache[key]
        expr = model.formulas[key]
        kind = expr["kind"]
        rec = lambda child: self.solve(model, child)
        if kind == "pred":
            result = atoms[key]
        elif kind == "not":
            result = universe-rec(expr["arg"])
        elif kind in ("and", "or"):
            x, y = rec(expr["left"]), rec(expr["right"])
            result = x & y if kind == "and" else x | y
        elif kind in ("ex", "ax"):
            child = rec(expr["arg"])
            result = frozenset(s for s in universe if (bool(edges[s] & child) if kind == "ex" else edges[s] <= child))
        elif kind == "eu":
            stay, value = rec(expr["stay"]), rec(expr["goal"])
            while True:
                new = value | frozenset(s for s in stay if edges[s] & value)
                if new == value:
                    break
                value = new
            result = value
        elif kind == "eg":
            result = self.fair(edges, rec(expr["arg"]), [])
        else:
            result = self.fair(edges, rec(expr["stay"]), [rec(j) for j in expr["justice"]])
        cache[key] = result
        return result

    def query(self, model, formula, requests):
        values = sorted(self.solve(model, formula))
        result = []
        for request in requests:
            kind = request["kind"]
            if kind == "count":
                value = str(len(values))
            elif kind == "select":
                k = int(request["index"])
                value = format(values[k], f"0{model.bits}b") if k < len(values) else None
            elif kind == "rank":
                value = str(bisect_left(values, int(request["state"],2)))
            elif kind == "contains":
                value = int(request["state"],2) in values
            else:
                prefix = request["prefix"]
                lo = int(prefix or "0",2) << (model.bits-len(prefix))
                hi = lo + (1 << (model.bits-len(prefix)))
                value = str(bisect_left(values,hi)-bisect_left(values,lo))
            result.append(value)
        return result

