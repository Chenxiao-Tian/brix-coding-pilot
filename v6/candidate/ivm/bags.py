"""Small bag helpers; zero and negative Counter entries are not discarded implicitly."""

from collections import Counter

from .errors import ContractError
from .plan import is_scalar


def nonzero(bag):
    return Counter({row: weight for row, weight in bag.items() if weight})


def accumulate(target, changes):
    for row, weight in changes.items():
        updated = target.get(row, 0) + weight
        if updated:
            target[row] = updated
        else:
            target.pop(row, None)


def normalize_changes(changes, sources, states):
    """Consolidate the complete batch, then validate its final source state."""
    result = {}
    try:
        iterator = iter(changes)
    except TypeError as error:
        raise ContractError("changes must be an iterable of triples") from error
    for change in iterator:
        if not isinstance(change, (tuple, list)) or len(change) != 3:
            raise ContractError("each change must be a source, row, weight triple")
        source, row, weight = change
        if not isinstance(source, str) or source not in sources:
            raise ContractError("unknown source")
        if not isinstance(row, (tuple, list)) or len(row) != sources[source]:
            raise ContractError(f"wrong row shape for {source}")
        if any(not is_scalar(value) for value in row):
            raise ContractError("rows must contain only None, strings and integers")
        if type(weight) is not int:
            raise ContractError("change weights must be integers, not booleans")
        target = result.setdefault(source, Counter())
        row = tuple(row)
        target[row] += weight
    result = {name: nonzero(bag) for name, bag in result.items()}
    result = {name: bag for name, bag in result.items() if bag}
    for name, bag in result.items():
        for row, weight in bag.items():
            if states[name].get(row, 0) + weight < 0:
                raise ContractError(f"negative final multiplicity in source {name}")
    return result
