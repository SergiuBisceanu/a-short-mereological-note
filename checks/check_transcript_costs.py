"""Check transcript prices and the paid example on actual three-site inventories."""

from collections import deque
from itertools import product

from check_queries import connected_records


def intersections(universe, columns):
    """Minimum length of a path to each nonempty version space."""
    distances = {universe: 0}
    todo = deque([universe])
    while todo:
        current = todo.popleft()
        for col in columns:
            yes = current & col
            for child in (yes, current ^ yes):
                if child and child not in distances:
                    distances[child] = 1 + distances[current]
                    todo.append(child)
    return distances


def local_certificates(universe, columns):
    costs = {}
    for answers in product((None, False, True), repeat=len(columns)):
        result = universe
        for answer, test in zip(answers, columns):
            if answer is not None:
                result &= test if answer else ~test
        if result:
            costs.setdefault(result, set()).add((answers.count(True), answers.count(False)))
    return costs


def check_product_formula():
    records = connected_records(3)
    regions = (3, 5, 6)
    tests = [sum(1 << i for i, record in enumerate(records) if record & (1 << u)) for u in regions]
    local_full = (1 << len(records)) - 1
    pairs = list(product(range(len(records)), repeat=2))

    def rectangle(a, b):
        return sum(1 << k for k, (i, j) in enumerate(pairs) if a & (1 << i) and b & (1 << j))

    joint = [rectangle(a, b) for a, b in product(tests + [local_full], repeat=2)]
    distances = intersections(rectangle(local_full, local_full), joint)
    costs = local_certificates(local_full, tests)
    for a, b in product(range(1, local_full + 1), repeat=2):
        target = rectangle(a, b)
        candidates = [max(p, s) + q + t for p, q in costs.get(a, []) for s, t in costs.get(b, [])]
        if candidates:
            assert distances[target] == min(candidates)
        else:
            assert target not in distances
    print('Checked minimum transcript lengths and unreachable products for all 225 nonempty rectangles on 3+3 sites.')


def check_paid_corners():
    records = connected_records(3)
    all_states = list(product(records, repeat=6))
    after_yes = [s for s in all_states if all(record & (1 << 3) for record in s)]
    assert len(after_yes) == 64
    survivors = [s for s in after_yes if all(not (s[i] & s[i+1] & (1 << 5)) for i in (0, 2, 4))]
    assert len(survivors) == 27
    # The pair-bit labels read 1 for the absence of the second named region.
    # After the first joint yes this is also a positive query at the third pair.
    seen = set()
    for s in survivors:
        bits = [int(bool(r & (1 << 6))) for r in s]
        assert all(bit == int(not (r & (1 << 5))) for bit, r in zip(bits, s))
        labels = tuple(tuple(bits[i:i+2]) for i in (0, 2, 4))
        seen.add(labels)
    assert seen == set(product(((0, 1), (1, 0), (1, 1)), repeat=3))
    print('Six 3-site blocks: the joint positive retains 64 inventories. Three negatives leave precisely the 27 punctured-square tuples.')


if __name__ == '__main__':
    check_product_formula()
    check_paid_corners()
