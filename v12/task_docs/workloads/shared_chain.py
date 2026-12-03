"""Public workload input builder; this is not a Let implementation."""
def shared_chain(sp, length, nested=False):
    if length not in (16, 32, 64, 128):
        raise ValueError('Use one of the declared public lengths')
    x, y = sp.symbols('x y')
    values = sp.symbols('u0:%s' % (length + 1))
    bindings = [(values[0], x + y/7)]
    for i in range(1, length + 1):
        previous = values[i-1]
        rhs = (sp.sin(previous) + sp.cos(previous))/2 + x/(i+3) + y/(i+5)
        if nested and i % 7 == 0:
            rhs = sp.Let(((x, rhs),), x + y/97)
        bindings.append((values[i], rhs))
    return (x, y), sp.Let(bindings, values[-1] + x*y)
