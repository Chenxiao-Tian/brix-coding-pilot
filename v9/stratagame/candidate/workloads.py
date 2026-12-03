"""Deterministic circuit arenas, including arbitrary finite control tables."""
import random


class Circuits:
    def __init__(self, bits):
        self.gates = []
        self.unique = {}
        self.zero = self.gate('const', 0)
        self.one = self.gate('const', 1)
        self.variables = [self.gate('var', i) for i in range(bits)]

    def gate(self, op, *xs):
        key = op, *xs
        if key not in self.unique:
            self.unique[key] = len(self.gates)
            self.gates.append(list(key))
        return self.unique[key]

    def neg(self, root):
        if root == self.zero: return self.one
        if root == self.one: return self.zero
        return self.gate('not', root)

    def binary(self, op, a, b):
        if a > b: a, b = b, a
        if op == 'and':
            if a == self.zero or b == self.zero: return self.zero
            if a == self.one: return b
            if b == self.one or a == b: return a
        if op == 'or':
            if a == self.one or b == self.one: return self.one
            if a == self.zero: return b
            if b == self.zero or a == b: return a
        if op == 'xor':
            if a == b: return self.zero
            if a == self.zero: return b
            if b == self.zero: return a
            if a == self.one: return self.neg(b)
            if b == self.one: return self.neg(a)
        return self.gate(op, a, b)

    def ite(self, condition, yes, no):
        if yes == no: return yes
        if condition == self.zero: return no
        if condition == self.one: return yes
        if yes == self.one and no == self.zero: return condition
        if yes == self.zero and no == self.one: return self.neg(condition)
        return self.gate('ite', condition, yes, no)

    def parity(self, roots):
        result = self.zero
        for root in roots: result = self.binary('xor', result, root)
        return result

    def table(self, variables, values):
        if len(values) != 1 << len(variables): raise ValueError('table length')
        if all(value == values[0] for value in values):
            return self.one if values[0] else self.zero
        if not variables: return self.one if values[0] else self.zero
        low = self.table(variables[1:], values[::2])
        high = self.table(variables[1:], values[1::2])
        return self.ite(variables[0], high, low)


def explicit_game(bits, owners, priorities, successors, active=None, queries=None):
    """Compile an arbitrary small table, retaining action slots and dead ends."""
    size = 1 << bits
    if not (len(owners) == len(priorities) == len(successors) == size):
        raise ValueError('table lengths')
    circuit = Circuits(bits)
    variables = circuit.variables
    mask = set(range(size)) if active is None else set(active)
    active_root = circuit.table(variables, [x in mask for x in range(size)])
    owner = circuit.table(variables, owners)
    width = max(1, max(priorities, default=0).bit_length())
    priority = [circuit.table(variables, [(x >> bit) & 1 for x in priorities]) for bit in range(width)]
    actions = []
    for slot in range(max(map(len, successors), default=0)):
        enabled = [slot < len(xs) and xs[slot] is not None for xs in successors]
        targets = [xs[slot] if yes else 0 for xs, yes in zip(successors, enabled)]
        actions.append({'guard': circuit.table(variables, enabled),
                        'next': [circuit.table(variables, [(x >> bit) & 1 for x in targets]) for bit in range(bits)]})
    query_roots = [circuit.one]
    if queries is not None:
        query_roots = [circuit.table(variables, [i in selected for i in range(size)]) for selected in queries]
    return {'schema': 'stratagame/1', 'bits': bits, 'gates': circuit.gates,
            'active': active_root, 'owner': owner, 'priority': priority,
            'actions': actions, 'queries': query_roots}


def make_problem(family='switchyard', seed=0, scale='full'):
    if family == 'coupled_register':
        if scale not in ('small', 'full'): raise ValueError('unknown workload scale')
        return make_coupled_register(1, 2, seed) if scale == 'small' else make_coupled_register(5, 19, seed)
    sizes = {'switchyard': (64, 7, 3, 8),
             'nested_requests': (80, 8, 4, 12),
             'masked_arbitration': (96, 9, 5, 16)}
    if family not in sizes or scale not in ('small', 'full'):
        raise ValueError('unknown workload')
    bits, control_bits, action_count, color_count = sizes[family]
    if scale == 'small': bits, control_bits = 10, 3
    rng = random.Random((seed << 8) + list(sizes).index(family))
    circuit = Circuits(bits)
    paired = [circuit.variables[2 * i + 1] for i in range(control_bits)]
    tail = circuit.variables[2 * control_bits:]
    tail_parity = circuit.parity(tail)
    control = [circuit.binary('xor', circuit.variables[2 * i], circuit.binary('xor', paired[i], tail_parity)) for i in range(control_bits)]
    size = 1 << control_bits
    owners = [rng.randrange(2) for _ in range(size)]
    priorities = [rng.randrange(color_count) for _ in range(size)]
    owners[0], owners[1], priorities[0], priorities[1] = 0, 1, 0, 1
    active = [True] * size
    if family == 'masked_arbitration':
        active = [i < 2 or i % 11 not in (7, 8) for i in range(size)]
    owner_root = circuit.table(control, owners)
    priority_roots = [circuit.table(control, [(p >> bit) & 1 for p in priorities]) for bit in range(max(priorities).bit_length())]
    active_root = circuit.table(control, active)
    actions = []
    for slot in range(action_count):
        destinations, enabled = [], []
        for state in range(size):
            if state < 2:
                target, guard = state, slot == 0
            elif family == 'switchyard':
                target = (state + 1) % size if slot == 0 else (state // 2 if slot == 1 else rng.randrange(size))
                guard = True
            elif family == 'nested_requests':
                block, phase = divmod(state, 8)
                choices = [8 * block + (phase + 1) % 8,
                           8 * (block // 2) + phase,
                           (state + size // 2 + 3) % size,
                           rng.randrange(size)]
                target, guard = choices[slot], slot != 3 or phase in (2, 5, 7)
            else:
                choices = [(state * 5 + 1) % size, state ^ (1 << (slot % control_bits)),
                           (state >> 1), rng.randrange(size), (state + size // 3) % size]
                target = choices[slot]
                guard = (state + slot) % 7 != 3 and state % 31 != 9
            destinations.append(target); enabled.append(guard)
        following = [circuit.table(control, [(state >> bit) & 1 for state in destinations]) for bit in range(control_bits)]
        new_paired = [circuit.binary('xor', paired[(i + slot + 1) % control_bits], control[(i + 2 * slot) % control_bits]) for i in range(control_bits)]
        new_tail = [circuit.binary('xor', tail[(i + slot + 1) % len(tail)], control[(i + slot) % control_bits]) for i in range(len(tail))]
        next_parity = circuit.parity(new_tail)
        next_roots = [0] * bits
        for i in range(control_bits):
            next_roots[2 * i] = circuit.binary('xor', following[i], circuit.binary('xor', new_paired[i], next_parity))
            next_roots[2 * i + 1] = new_paired[i]
        next_roots[2 * control_bits:] = new_tail
        actions.append({'guard': circuit.table(control, enabled), 'next': next_roots})
    queries = [circuit.one, circuit.zero, owner_root, circuit.neg(owner_root), tail_parity]
    queries += [circuit.variables[i] for i in (0, bits // 2, bits - 1)]
    queries.append(circuit.binary('xor', control[0], circuit.parity(circuit.variables[1::3])))
    return {'schema': 'stratagame/1', 'bits': bits, 'gates': circuit.gates,
            'active': active_root, 'owner': owner_root, 'priority': priority_roots,
            'actions': actions, 'queries': queries}


def reencode(problem, permutation=None, xor_mask=0, action_order=None):
    """Conjugate an arena by x_i = y_permutation[i] XOR xor_mask_i.

    This generic transformation preserves the game up to a bijection while
    changing the raw numerical state encoding and (optionally) action slots.
    Query counts are invariant; query minima must be recomputed in y states.
    """
    bits = problem['bits']
    permutation = list(range(bits)) if permutation is None else list(permutation)
    if sorted(permutation) != list(range(bits)) or not 0 <= xor_mask < 1 << bits:
        raise ValueError('invalid state re-encoding')
    count = len(problem['actions'])
    action_order = list(range(count)) if action_order is None else list(action_order)
    if sorted(action_order) != list(range(count)): raise ValueError('invalid action permutation')
    circuit = Circuits(bits)
    raw = [circuit.neg(circuit.variables[permutation[i]]) if xor_mask >> i & 1
           else circuit.variables[permutation[i]] for i in range(bits)]
    translated = []
    for gate in problem['gates']:
        op = gate[0]
        if op == 'var': value = raw[gate[1]]
        elif op == 'const': value = circuit.gate(op, gate[1])
        else: value = circuit.gate(op, *(translated[x] for x in gate[1:]))
        translated.append(value)
    actions = []
    for slot in action_order:
        action = problem['actions'][slot]
        following = [0] * bits
        for i in range(bits):
            value = translated[action['next'][i]]
            following[permutation[i]] = circuit.neg(value) if xor_mask >> i & 1 else value
        actions.append({'guard': translated[action['guard']], 'next': following})
    return {'schema': problem['schema'], 'bits': bits, 'gates': circuit.gates,
            'active': translated[problem['active']], 'owner': translated[problem['owner']],
            'priority': [translated[x] for x in problem['priority']], 'actions': actions,
            'queries': [translated[x] for x in problem['queries']]}


def qualification_cases():
    """Complete high-width performance profile; no hidden workload family."""
    for family in ('switchyard', 'nested_requests', 'masked_arbitration'):
        for seed in (0, 991):
            problem = make_problem(family, seed, 'full')
            if seed == 991:
                rng = random.Random(90210 + problem['bits'])
                order = list(range(problem['bits'])); rng.shuffle(order)
                problem = reencode(problem, order, rng.getrandbits(problem['bits']),
                                   list(reversed(range(len(problem['actions'])))))
            yield f'{family}-s{seed}' + ('-reencoded' if seed == 991 else ''), problem

    moderate = make_coupled_register(4, 16, 27)
    rng = random.Random(41027)
    permutation = list(range(moderate['bits'])); rng.shuffle(permutation)
    moderate = reencode(moderate, permutation, rng.getrandbits(moderate['bits']), [2, 0, 1])
    yield 'coupled_register-20-s27-reencoded', moderate
    yield 'coupled_register-24-s27', make_coupled_register(5, 19, 27)


def make_coupled_register(control_bits=5, flags=19, seed=27):
    """Controller modes observe and rewrite a dynamic request register.

    Request values affect ownership, priority, enabled choices and next mode.
    Each action also rotates and clears, sets or toggles register locations.
    The state dimension is control_bits + flags; no inert tag padding is used.
    """
    if not 1 <= control_bits <= 7 or not 1 <= flags <= 1 << control_bits or control_bits + flags > 96:
        raise ValueError('invalid coupled register dimensions')
    bits=control_bits+flags
    c=Circuits(bits); control=c.variables[:control_bits]; register=c.variables[control_bits:]
    rng=random.Random(seed)
    size=1 << control_bits
    def band(a,b):return c.binary('and',a,b)
    def bxor(a,b):return c.binary('xor',a,b)
    def bor(a,b):return c.binary('or',a,b)
    def mux(table):
        values=list(table)
        # Binary selectors permit arbitrary register lengths by cyclic padding.
        values += [values[i % len(values)] for i in range(size-len(values))]
        for bit in range(control_bits):
            values=[c.ite(control[bit],values[i+1],values[i]) for i in range(0,len(values),2)]
        return values[0]
    observed=mux(register)
    next_observed=mux(register[1:]+register[:1])
    owner=bxor(c.table(control,[rng.randrange(2) for _ in range(size)]),observed)
    colors=[rng.randrange(16) for _ in range(size)]
    priority=[c.table(control,[(color>>i)&1 for color in colors]) for i in range(4)]
    priority[0]=bxor(priority[0],observed)
    priority[1]=bxor(priority[1],next_observed)
    actions=[]
    for slot in range(3):
        table=[rng.randrange(size) for _ in range(size)]
        next_control=[c.table(control,[(target>>i)&1 for target in table]) for i in range(control_bits)]
        next_control[slot % control_bits]=bxor(next_control[slot % control_bits],observed)
        next_control[(slot+1) % control_bits]=bxor(next_control[(slot+1) % control_bits],next_observed)
        rot=slot+1
        following=[register[(i+rot) % flags] for i in range(flags)]
        for i in range(flags):
            selected=c.table(control,[state % flags == i for state in range(size)])
            following[i]=c.ite(selected, c.zero if slot==0 else (c.one if slot==1 else c.neg(following[i])), following[i])
        guard=c.one if slot==0 else (bor(observed,c.neg(next_observed)) if slot==1 else bor(c.neg(observed),next_observed))
        actions.append({'guard':guard,'next':next_control+following})
    queries=[c.one,c.zero,observed,next_observed,c.parity(register),owner]
    return {'schema':'stratagame/1','bits':bits,'gates':c.gates,'active':c.one,
            'owner':owner,'priority':priority,'actions':actions,'queries':queries}

