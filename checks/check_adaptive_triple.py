"""Certify the adaptive depth for three four-site blocks (Python 3.8+).

Each True result proves a lower bound. False may mean only that the bounded
search did not find a witness. The search uses the two-block theorem and the
fact that adjoining an independent equality search on s labels costs s - 1.
No three-block lower bound is supplied as input.
"""

from collections import Counter
from functools import lru_cache
from itertools import permutations, product

from check_adaptive import count_bits
from check_adaptive_product import local_data


RECORDS, COLUMNS, STARS = local_data(4)
TRACES = tuple(COLUMNS)
WHOLE = 15
WIDTH = len(RECORDS)
FULL = (1 << WIDTH) - 1
SITE_MAPS = tuple(tuple(sum(1 << perm[i] for i in range(4) if trace & (1 << i))
                        for trace in range(16)) for perm in permutations(range(4)))


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def rectangle(left, right):
    return sum(right << (i * WIDTH) for i in members(left))


PAIR = rectangle(FULL, FULL)
PAIR_COLUMNS = {q: rectangle(COLUMNS[q[0]], COLUMNS[q[1]]) for q in product(TRACES, repeat=2)}
STAR_COLUMNS = [{q: sum(1 << j for j, i in enumerate(members(star)) if col & (1 << i))
                 for q, col in COLUMNS.items()} for star in STARS]


@lru_cache(None)
def local_depth(records):
    """Ordinary exact minimax on at most 23 possibilities and ten tests."""
    if count_bits(records) <= 1:
        return 0
    splits = {records & col for col in COLUMNS.values()} - {0, records}
    return 1 + min(max(local_depth(yes), local_depth(records ^ yes)) for yes in splits)


@lru_cache(maxsize=60000)
def pair_bounds(records):
    """Lower by common star rectangles, upper by reading the two blocks in turn."""
    if not records:
        return -1, -1
    if records == PAIR:
        return 12, 12  # the two-block theorem for 4 + 4
    lower = (count_bits(records) - 1).bit_length()
    upper = 12
    forward = [(records >> (i * WIDTH)) & FULL for i in range(WIDTH)]
    backward = [0] * WIDTH
    for i, row in enumerate(forward):
        for j in members(row):
            backward[j] |= 1 << i
    for rows in (forward, backward):
        projection = sum(1 << i for i, row in enumerate(rows) if row)
        upper = min(upper, local_depth(projection) + max(map(local_depth, rows)))
        for star in STARS:
            # For each intersection of nonempty rows in this star, keep the
            # largest number of rows sharing it. These are actual rectangles.
            common = {FULL: 0}
            for i in members(star):
                if rows[i]:
                    for old, labels in list(common.items()):
                        overlap = old & rows[i]
                        if overlap:
                            common[overlap] = max(common.get(overlap, 0), labels + 1)
            for overlap, labels in common.items():
                if labels:
                    lower = max(lower, labels - 1 + local_depth(overlap))
    return lower, upper


@lru_cache(maxsize=90000)
def pair_lower(records, target, remaining):
    lower, upper = pair_bounds(records)
    if lower >= target:
        return True
    if upper < target or not remaining:
        return False
    for col in PAIR_COLUMNS.values():
        yes = records & col
        if not yes or yes == records:
            continue
        branches = sorted((yes, records ^ yes), key=count_bits, reverse=True)
        if not any(pair_lower(b, target - 1, remaining - 1) for b in branches):
            return False
    return True


def star_rectangles(history, target):
    """One equality coordinate times a restricted joint game on the other two."""
    for axis in range(3):
        for columns in STAR_COLUMNS:
            available = 63
            required = PAIR
            exclusions = []
            for q, yes in history:
                col = columns[q[axis]]
                pair = PAIR_COLUMNS[q[:axis] + q[axis + 1:]]
                if yes:
                    available &= col
                    required &= pair
                elif col:
                    exclusions.append((col, pair))
            # Group equal outer restrictions before asking the pair verifier.
            rectangles = {}
            subset = available
            while subset:
                labels = count_bits(subset)
                if labels - 1 + 12 >= target:
                    outer = required
                    for col, pair in exclusions:
                        if col & subset:
                            outer &= ~pair
                    if outer:
                        rectangles[outer] = max(labels, rectangles.get(outer, 0))
                subset = (subset - 1) & available
            for outer, labels in sorted(rectangles.items(), key=lambda item: -item[1]):
                if pair_lower(outer, target - labels + 1, 2):
                    return True
    return False


@lru_cache(maxsize=60000)
def grid_shape(sizes, forbidden):
    """Canonical equality grid minus cylinders. Zero denotes a wildcard."""
    if 0 in sizes or any(not any(clause) for clause in forbidden):
        return None
    clauses = set(forbidden)
    clauses = {c for c in clauses if not any(d != c and all(a == 0 or a == b
               for a, b in zip(d, c)) for d in clauses)}
    # A forbidden hyperplane simply removes a label from one axis.
    for clause in clauses:
        if sum(bool(v) for v in clause) == 1:
            i = next(i for i, v in enumerate(clause) if v)
            new_sizes = sizes[:i] + (sizes[i] - 1,) + sizes[i + 1:]
            return grid_shape(new_sizes, tuple(sorted(c for c in clauses if c[i] != clause[i])))
    if 1 in sizes:
        keep = [i for i, n in enumerate(sizes) if n > 1]
        return grid_shape(tuple(sizes[i] for i in keep),
                          tuple(sorted(tuple(c[i] for i in keep) for c in clauses)))
    # Ignore axis names, label names and the order in which holes were made.
    def signature(ordered):
        axes = []
        for i, n in enumerate(sizes):
            labels = {0: 0}
            renamed = tuple(labels.setdefault(c[i], len(labels)) for c in ordered)
            axes.append((n, renamed))
        return tuple(sorted(axes))
    return min(signature(order) for order in permutations(clauses))


@lru_cache(maxsize=60000)
def grid_lower(shape, target):
    """Try a monochromatic subbox for every possible conjunction of equalities."""
    if shape is None:
        return False
    if target <= 0:
        return True
    sizes = tuple(n for n, col in shape)
    if sum(n - 1 for n in sizes) < target:
        return False
    clauses = tuple(zip(*(col for n, col in shape)))
    if not clauses:
        return True  # independent equality searches
    # Inclusion-exclusion counts the points outside all forbidden cylinders.
    cells = 0
    for selection in range(1 << len(clauses)):
        count = 1
        for i, n in enumerate(sizes):
            fixed = {clauses[j][i] for j in members(selection)} - {0}
            count *= n if not fixed else int(len(fixed) == 1)
        cells += (-1 if count_bits(selection) % 2 else 1) * count
    if cells > 1 << (target - 1):
        return True
    # All labels absent from the clauses are interchangeable on their axis.
    choices = [range(1 + min(n, 1 + max(col))) for n, col in shape]
    for query in product(*choices):
        if not any(query):
            continue
        for i, label in enumerate(query):
            if label:
                smaller = sizes[:i] + (sizes[i] - 1,) + sizes[i + 1:]
                survivors = tuple(c for c in clauses if c[i] != label)
                if grid_lower(grid_shape(smaller, survivors), target - 1):
                    break
        else:
            keep = [i for i, v in enumerate(query) if not v]
            smaller = tuple(sizes[i] for i in keep)
            survivors = tuple(tuple(c[i] for i in keep) for c in clauses
                              if all(not q or not v or q == v for q, v in zip(query, c)))
            if not grid_lower(grid_shape(smaller, survivors), target - 1):
                return False
    return True


def star_grids(history, target):
    if target > 15:
        return False
    for columns in product(STAR_COLUMNS, repeat=3):
        domains = [63, 63, 63]
        negatives = []
        for q, yes in history:
            trace = tuple(col[u] for col, u in zip(columns, q))
            if yes:
                domains = [a & b for a, b in zip(domains, trace)]
            else:
                negatives.append(trace)
        sizes = tuple(map(count_bits, domains))
        if not min(sizes) or sum(n - 1 for n in sizes) < target:
            continue
        forbidden = []
        for trace in negatives:
            active = [a & b for a, b in zip(domains, trace)]
            if all(active):
                forbidden.append(tuple(0 if col == dom else col.bit_length()
                                       for col, dom in zip(active, domains)))
        if grid_lower(grid_shape(sizes, tuple(forbidden)), target):
            return True
    return False


@lru_cache(None)
def canonical_column(column):
    return min(tuple(mp[u] for u in column) for mp in SITE_MAPS)


@lru_cache(None)
def next_traces(column):
    stabilizer = [mp for mp in SITE_MAPS if all(mp[u] == u for u in column)]
    return tuple(u for u in TRACES if min(mp[u] for mp in stabilizer) == u)


cache = {}
visited = Counter()


def three_lower(history):
    columns = tuple(zip(*(q for q, yes in history))) if history else ((), (), ())
    key = tuple(sorted(canonical_column(col) for col in columns)), tuple(yes for q, yes in history)
    if key in cache:
        return cache[key]
    k = len(history)
    visited[k] += 1
    target = 18 - k
    certified = star_rectangles(history, target) or star_grids(history, target)
    if not certified and k < 4:
        certified = True
        for query in product(*(next_traces(col) for col in columns)):
            if query == (WHOLE, WHOLE, WHOLE):
                continue
            if not any(three_lower(history + ((query, yes),)) for yes in (False, True)):
                certified = False
                break
    cache[key] = certified
    return certified


def three_punctured_squares():
    """Direct minimax for the auxiliary example of three missing corners."""
    square = ((0, 1), (1, 0), (1, 1))
    local = {frozenset(i for i, point in enumerate(square)
                       if all(v is None or v == x for v, x in zip(test, point)))
             for test in product((None, 0, 1), repeat=2)}
    cells = tuple(product(range(3), repeat=3))
    questions = {sum(1 << i for i, cell in enumerate(cells)
                     if all(x in letters for x, letters in zip(cell, test)))
                 for test in product(local, repeat=3)}

    @lru_cache(None)
    def solves(records, budget):
        if count_bits(records) <= 1:
            return True
        if count_bits(records) > 1 << budget:
            return False
        splits = {records & col for col in questions} - {0, records}
        return any(solves(yes, budget - 1) and solves(records ^ yes, budget - 1)
                   for yes in splits)

    assert 2 ** 4 < len(cells) and solves((1 << len(cells)) - 1, 5)
    print('Three punctured squares: 27 tuples, joint depth 5.')


if __name__ == '__main__':
    assert WIDTH == 23 and len(COLUMNS) == 11 and local_depth(FULL) == 6
    assert three_lower(())
    print(f'4+4+4: {WIDTH ** 3} inventories, {len(TRACES) ** 3 - 1} nonconstant probes. '
          f'Certified depth 18. Prefix classes checked at lengths 0 to 4: '
          f'{[visited[i] for i in range(5)]}.')
    three_punctured_squares()
