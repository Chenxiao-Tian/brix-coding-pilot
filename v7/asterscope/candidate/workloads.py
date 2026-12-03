"""Public deterministic workload constructors; no implementation prescription."""
import random


class Circuit:
    def __init__(self, bits):
        self.bits, self.nodes, self.serial = bits, {}, 0
        self.put("T",kind="const",value=True)
        self.put("F",kind="const",value=False)
        for i in range(bits):
            self.put(f"x{i}",kind="state",index=i)
            self.put(f"y{i}",kind="next",index=i)

    def put(self, name=None, **gate):
        if name is None:
            name = f"g{self.serial}"
            self.serial += 1
        self.nodes[name] = gate
        return name

    def unary(self, op, arg):
        return self.put(kind=op,arg=arg)

    def binary(self, op, left, right):
        return self.put(kind=op,left=left,right=right)

    def both(self, terms):
        out = "T"
        for term in terms:
            out = self.binary("and",out,term)
        return out

    def either(self, terms):
        out = "F"
        for term in terms:
            out = self.binary("or",out,term)
        return out

    def equal(self, a, b):
        return self.unary("not",self.binary("xor",a,b))

    def cube(self, terms, value):
        return self.both([v if (value >> (len(terms)-1-i)) & 1 else self.unary("not",v)
                          for i,v in enumerate(terms)])


def counter(bits=80, tags=3, seed=0, revision="base"):
    """Frozen tags + long data counter, with a seeded coordinate encoding.

    The data counter wraps only for selected tag values. All Boolean gate
    definitions and formulas are public; seeds vary constants and rewrites.
    Return (create command, mathematical metadata).
    """
    assert 0 <= tags <= 4 and bits-tags >= 2
    rng = random.Random(seed)
    c = Circuit(bits)
    # Only permutations within adjacent groups of four. This is an explicit
    # workload-family bound, not a promise for arbitrary circuit permutations.
    perm = list(range(bits))
    for start in range(0,bits,4):
        block = perm[start:start+4]
        rng.shuffle(block)
        perm[start:start+4] = block
    flips = [rng.randrange(2) for _ in range(bits)]
    xs = [c.binary("xor",f"x{p}","T" if flip else "F") for p,flip in zip(perm,flips)]
    ys = [c.binary("xor",f"y{p}","T" if flip else "F") for p,flip in zip(perm,flips)]
    tagx, tagy, datax, datay = xs[:tags],ys[:tags],xs[tags:],ys[tags:]
    wrap_tags = {v for v in range(1 << tags) if rng.randrange(2)}
    # Make mixed tags available on every multi-component case.
    if tags:
        wrap_tags.add(0)
        wrap_tags.discard((1 << tags)-1)
    wrap_expr = c.either([c.cube(tagx,v) for v in sorted(wrap_tags)])
    c.put("wrap",kind="and",left=wrap_expr,right="T")
    carry, constraints = "T", []
    for x,y in reversed(list(zip(datax,datay))):
        constraints.append(c.equal(y,c.binary("xor",x,carry)))
        carry = c.binary("and",carry,x)
    constraints.extend(c.equal(x,y) for x,y in zip(tagx,tagy))
    constraints.append(c.binary("or",c.unary("not",carry),"wrap"))
    relation = c.both(constraints)
    # Seeded neutral rewrites are part of the public circuit family.
    for _ in range(12):
        if rng.randrange(2):
            relation = c.put(kind="ite",**{"if":"T","then":relation,"else":"F"})
        else:
            relation = c.binary("xor",relation,"F")
    c.put("R",kind="and",left=relation,right="T")
    last, first = c.cube(datax,(1 << len(datax))-1), c.cube(datax,0)
    c.put("justice_gate",kind="and",left=datax[0],right="T")
    formulas = {
        "all":{"kind":"pred","node":"T"},
        "none":{"kind":"pred","node":"F"},
        "hi":{"kind":"pred","node":datax[0]},
        "lo":{"kind":"not","arg":"hi"},
        "last":{"kind":"pred","node":last},
        "first":{"kind":"pred","node":first},
        "justice":{"kind":"pred","node":"justice_gate"},
        "reach":{"kind":"eu","stay":"all","goal":"last"},
        "loop":{"kind":"eg","arg":"all"},
        "fair":{"kind":"feg","stay":"all","justice":["justice","lo"]},
        "empty_fair":{"kind":"feg","stay":"all","justice":[]},
        "impossible":{"kind":"feg","stay":"all","justice":["hi","none"]},
        "half_until":{"kind":"eu","stay":"hi","goal":"last"},
        "half_forever":{"kind":"eg","arg":"hi"},
        "dead":{"kind":"ax","arg":"none"},
        "prelast":{"kind":"ex","arg":"last"},
        "prefirst":{"kind":"ex","arg":"first"},
        "allnext":{"kind":"ax","arg":"all"},
        "nested":{"kind":"eu","stay":"all","goal":"loop"},
        "predead":{"kind":"ex","arg":"dead"},
        "notdead":{"kind":"not","arg":"dead"},
        "nestedfair":{"kind":"feg","stay":"notdead","justice":["prelast","lo"]},
        "noloop":{"kind":"not","arg":"loop"},
        "both":{"kind":"and","left":"loop","right":"hi"},
        "either":{"kind":"or","left":"loop","right":"hi"},
    }
    if tags:
        formulas.update({
            "taghi":{"kind":"pred","node":tagx[0]},
            "taglo":{"kind":"not","arg":"taghi"},
            "separate_justices":{"kind":"feg","stay":"all","justice":["taghi","taglo"]},
        })
    cmd = {"op":"create","revision":revision,"bits":bits,"nodes":c.nodes,"formulas":formulas,"transition":"R"}
    meta = {"bits":bits,"tags":tags,"perm":perm,"flips":flips,"wrap_tags":sorted(wrap_tags)}
    return cmd, meta


def random_model(seed, revision="random"):
    rng = random.Random(seed)
    bits = rng.randrange(1,6)
    c = Circuit(bits)
    state_pool = ["T","F"]+[f"x{i}" for i in range(bits)]
    for _ in range(18):
        a,b = rng.choices(state_pool,k=2)
        node = c.unary("not",a) if rng.randrange(5) == 0 else c.binary(rng.choice(["and","or","xor"]),a,b)
        state_pool.append(node)
    pool = list(c.nodes)
    for _ in range(35):
        a,b = rng.choices(pool,k=2)
        if rng.randrange(4) == 0:
            node = c.put(kind="ite",**{"if":a,"then":b,"else":rng.choice(pool)})
        else:
            node = c.binary(rng.choice(["and","or","xor"]),a,b)
        pool.append(node)
    transition = rng.choice(pool)
    formulas = {f"p{i}":{"kind":"pred","node":node} for i,node in enumerate(rng.sample(state_pool,8))}
    names = list(formulas)
    operators = ["not","and","or","ex","ax","eu","eg","feg"]*2
    rng.shuffle(operators)
    for i,kind in enumerate(operators):
        a,b = rng.choices(names,k=2)
        if kind in ("not","ex","ax","eg"):
            expr = {"kind":kind,"arg":a}
        elif kind in ("and","or"):
            expr = {"kind":kind,"left":a,"right":b}
        elif kind == "eu":
            expr = {"kind":kind,"stay":a,"goal":b}
        else:
            expr = {"kind":kind,"stay":a,"justice":rng.choices(names,k=rng.randrange(4))}
        name = f"f{i}"
        formulas[name] = expr
        names.append(name)
    return {"op":"create","revision":revision,"bits":bits,"nodes":c.nodes,"formulas":formulas,"transition":transition}


def probes(bits, seed=0):
    rng = random.Random(seed)
    states = ["0"*bits,"1"*bits,"".join(rng.choice("01") for _ in range(bits))]
    requests = [{"kind":"count"}, {"kind":"prefix","prefix":""},
                {"kind":"select","index":"0"}, {"kind":"select","index":str(1 << bits)},
                {"kind":"select","index":str((1 << bits)//3)}]
    for state in states:
        requests.extend([{"kind":"contains","state":state},{"kind":"rank","state":state}])
    for length in [1,bits//2,bits]:
        requests.append({"kind":"prefix","prefix":states[-1][:length]})
    return requests


def scramble(command,seed):
    """Public bijective ID renaming, map shuffling, and equivalent wrappers.

    Return transformed create command plus old-to-new gate/formula name maps.
    Semantic state coordinates and transition meaning do not change.
    """
    rng = random.Random(seed)
    keys = list(command["nodes"])
    rng.shuffle(keys)
    gates = {key:f"node_{i:04x}" for i,key in enumerate(keys)}
    keys = list(command["formulas"])
    rng.shuffle(keys)
    formulas = {key:f"expr_{i:04x}" for i,key in enumerate(keys)}
    nodes = {}
    for key,gate in command["nodes"].items():
        out = {field:(gates[value] if field in ("arg","left","right","if","then","else") else value)
               for field,value in gate.items()}
        target = gates[key]
        if gate["kind"] != "const" and rng.randrange(4) == 0:
            inner = target+"_inner"
            nodes[inner] = out
            out = ({"kind":"and","left":inner,"right":gates["T"]} if rng.randrange(2)
                   else {"kind":"ite","if":gates["T"],"then":inner,"else":gates["F"]})
        nodes[target] = out
    expressions = {}
    for key,expr in command["formulas"].items():
        out = {}
        for field,value in expr.items():
            if field == "node":
                value = gates[value]
            elif field in ("arg","left","right","stay","goal"):
                value = formulas[value]
            elif field == "justice":
                value = [formulas[v] for v in value]
            out[field] = value
        target = formulas[key]
        if rng.randrange(2):
            expressions[target+"_inner"] = out
            expressions[target+"_neg"] = {"kind":"not","arg":target+"_inner"}
            out = {"kind":"not","arg":target+"_neg"}
        expressions[target] = out
    node_items,formula_items = list(nodes.items()),list(expressions.items())
    rng.shuffle(node_items)
    rng.shuffle(formula_items)
    transformed = {**command,"nodes":dict(node_items),"formulas":dict(formula_items),"transition":gates[command["transition"]]}
    return transformed,gates,formulas


if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument("--bits",type=int,default=80)
    parser.add_argument("--tags",type=int,default=3)
    parser.add_argument("--seed",type=int,default=0)
    parser.add_argument("--scramble",action="store_true")
    args = parser.parse_args()
    command, _ = counter(args.bits,args.tags,args.seed)
    query_names = list(command["formulas"])
    if args.scramble:
        command,_,mapping = scramble(command,args.seed+100003)
        query_names = [mapping[name] for name in query_names]
    print(json.dumps(command))
    for formula in query_names:
        print(json.dumps({"op":"query","revision":"base","formula":formula,"requests":probes(args.bits,args.seed)}))
