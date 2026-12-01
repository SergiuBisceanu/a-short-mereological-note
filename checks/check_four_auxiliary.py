"""Finite lower-bound replay on a label and two four-site inventories.

A free three-valued label, even with arbitrary subset tests, adds two questions.
A binary label, forbidden to have its first value with one prescribed positive
in the first block, still adds one. Every query may test all three factors.
"""
from functools import lru_cache, reduce
from itertools import combinations, permutations, product
from operator import or_

from check_adaptive import count_bits
from check_adaptive_triple import (
    COLUMNS, FULL, PAIR, PAIR_COLUMNS, STARS, STAR_COLUMNS, WIDTH,
    canonical_column, grid_lower, grid_shape, local_depth, members, next_traces, pair_lower,
)

# Independently verified on the 448 surviving pairs in check_negative_deletion_pair.py.
DELETIONS = tuple(q for q in COLUMNS if count_bits(q) == 3)
NEGATIVE_PAIRS = tuple(PAIR ^ PAIR_COLUMNS[q] for q in product(DELETIONS, repeat=2))


@lru_cache(None)
def negatives(records):
    """Worst guaranteed number of negative answers, ignoring positive answers.

    On an independent product, each negative veto uses one global question.
    On a positive the adversary passes that question to the other factors.
    """
    if count_bits(records) < 2:
        return 0
    splits = {records & col for col in COLUMNS.values()} - {0, records}
    return min(max(negatives(yes), 1 + negatives(records ^ yes)) for yes in splits)


@lru_cache(None)
def masks(rows):
    return range(1, 1 << rows)


def nominal_depth(k):
    """All subsets of these labels can be named in one question."""
    return (k - 1).bit_length()


@lru_cache(120000)
def label_block(boards, target, remaining):
    """A label and one inventory, with an explicit row of candidates per label."""
    boards = tuple(s for s in boards if s)
    cells = sum(map(count_bits, boards))
    if not cells:
        return False
    if target <= 0 or cells > 1 << (target - 1):
        return True
    if len(boards) == 1:
        return local_depth(boards[0]) >= target
    # The companion proves a three-choice label costs two with a free block,
    # even with all subset tests. Its K_2 lemma covers the binary restriction.
    if len(boards) == 3 and all(s == FULL for s in boards) and target <= 8:
        return True
    if FULL in boards and target <= 7:
        for i, row in enumerate(boards):
            if FULL in boards[:i] + boards[i + 1:] and any(
                    (FULL ^ COLUMNS[q]) & row == (FULL ^ COLUMNS[q]) for q in DELETIONS):
                return True
    costs = tuple(map(local_depth, boards))
    if nominal_depth(len(boards)) + max(costs) < target:
        return False
    for ids in masks(len(boards)):
        common = FULL
        for i in members(ids):
            common &= boards[i]
        if common and (local_depth(common) + (count_bits(ids) >= 2) >= target or
                       negatives(common) + nominal_depth(count_bits(ids)) >= target):
            return True
    if not remaining:
        return False
    for ids in masks(len(boards)):
        for col in COLUMNS.values():
            yes = tuple(s & col if ids >> i & 1 else 0 for i, s in enumerate(boards))
            if not any(yes) or yes == boards:
                continue
            no = tuple(s ^ a for s, a in zip(boards, yes))
            if not (label_block(tuple(sorted(no)), target - 1, remaining - 1) or
                    label_block(tuple(sorted(yes)), target - 1, remaining - 1)):
                return False
    return True


def transpose(row):
    """Transpose a 23-by-23 matrix of allowed pairs into an array of rows."""
    result = [0] * WIDTH
    for i, val in enumerate(row):
        for j in members(val):
            result[j] |= 1 << i
    return result


def rectangular(boards, target):
    """Fix a hard experiment on one coordinate and a common outside experiment."""
    # Every collection of at least two labels contains an independent binary choice.
    for mask in masks(len(boards)):
        outer = PAIR
        for i in members(mask):
            outer &= boards[i]
        need = target - int(count_bits(mask) >= 2)
        if outer:
            if need <= 12 and any(outer & h == h for h in NEGATIVE_PAIRS):
                return True
            if pair_lower(outer, need, 2):
                return True
    rowsets = [[(matrix >> (i * WIDTH)) & FULL for i in range(WIDTH)] for matrix in boards]
    for side in range(2):
        if side:
            rowsets = [transpose(x) for x in rowsets]
        rows = [sum(row[i] << (j * WIDTH) for j, row in enumerate(rowsets)) for i in range(WIDTH)]
        allcols = (1 << (len(boards) * WIDTH)) - 1
        # Each maximal rectangle has a column set given by an intersection of rows.
        inter = {allcols}
        for s in set(rows) - {0}:
            inter |= {d & s for d in inter}
        opts = []
        for cols in inter - {0}:
            support = sum(1 << i for i, r in enumerate(rows) if r & cols == cols)
            if not support:
                continue
            need = target - negatives(support)
            if count_bits(cols) < 2 and need > 0:
                continue
            sets = tuple(sorted((cols >> (i * WIDTH)) & FULL for i in range(len(boards))))
            opts.append((need, sets))
        for need, sets in sorted(opts):
            if label_block(sets, need, 3):
                return True
    return False


def three_selected_pairs(boards, target):
    """Collapse interchangeable star letters, then select at most three pairs."""
    rowsets = [[(matrix >> (i * WIDTH)) & FULL for i in range(WIDTH)] for matrix in boards]
    for side in range(2):
        if side:
            rowsets = [transpose(x) for x in rowsets]
        for star in STARS:
            allowed = [tuple(row[i] for row in rowsets) for i in members(star)]
            allowed = [a for a in allowed if any(a)]
            if not allowed:
                continue
            # A letter allowing the whole outside experiment is interchangeable
            # with every other such letter. Each extra copy pays one question.
            outer = tuple(reduce(or_, col) for col in zip(*allowed))
            ordinary = allowed.count(outer)
            cost = target - max(0, ordinary - 1)
            if cost > 8:
                continue
            outside = [a for a in allowed if a != outer] + ([outer] if ordinary else [])
            rows = tuple(r for group in outside for r in group if r)
            if cost <= 0:
                return True
            # Grant every subset test on the selected pairs. A lower bound in
            # that stronger query language also holds in the actual game.
            for labels in combinations(rows, min(len(rows), 3)):
                if label_block(tuple(sorted(labels)), cost, 3):
                    return True
    return False


def binary_grids(history, target):
    """Keep the binary label and restrict both inventories to deletion stars."""
    if target > 11:
        return False
    for left, right in product(STAR_COLUMNS, repeat=2):
        domains = [3, 63, 63]
        excluded = []
        for (u, b, c), yes in history:
            trace = (u, left[b], right[c])
            if yes:
                domains = [a & v for a, v in zip(domains, trace)]
            else:
                excluded.append(trace)
        sizes = tuple(map(count_bits, domains))
        if not min(sizes) or sum(n - 1 for n in sizes) < target:
            continue
        holes = []
        for test in excluded:
            cols = [a & v for a, v in zip(domains, test)]
            if all(cols):
                holes.append(tuple(0 if col == dom else col.bit_length()
                                   for col, dom in zip(cols, domains)))
        if grid_lower(grid_shape(sizes, tuple(holes)), target):
            return True
    return False


def prove(k, start, target, limit=4):
    """Replay all query types up to site, block and label permutations."""
    universe = tuple(PAIR for _ in range(k))
    label_perms = [tuple(sum(1 << perm[i] for i in range(k) if u >> i & 1)
                         for u in range(1 << k)) for perm in permutations(range(k))]
    memo = {}

    def visit(history, boards, t, remaining):
        if t <= 0:
            return any(boards)
        cols = tuple(zip(*(q for q, yes in history))) if history else ((), (), ())
        labels = min(tuple(p[u] for u in cols[0]) for p in label_perms)
        coords = tuple(sorted(canonical_column(col) for col in cols[1:]))
        key = labels, coords, tuple(yes for q, yes in history)
        if key in memo:
            return memo[key]
        cert = sum(map(count_bits, boards)) > 1 << (t - 1) or rectangular(boards, t)
        if not cert and k == 2:
            cert = three_selected_pairs(boards, t) or binary_grids(history, t)
        if not cert and remaining:
            st = [p for p in label_perms if all(p[u] == u for u in cols[0])]
            local = [u for u in masks(k) if min(p[u] for p in st) == u]
            cert = True
            for u, b, c in product(local, next_traces(cols[1]), next_traces(cols[2])):
                q = u, b, c
                yes = tuple(v & PAIR_COLUMNS[b, c] if u >> i & 1 else 0 for i, v in enumerate(boards))
                if not any(yes) or yes == boards:
                    continue
                no = tuple(v ^ w for v, w in zip(boards, yes))
                if not (visit(history + ((q, False),), no, t - 1, remaining - 1) or
                        visit(history + ((q, True),), yes, t - 1, remaining - 1)):
                    cert = False
                    break
        memo[key] = cert
        return cert

    boards = universe
    for (u, b, c), yes in start:
        match = tuple(v & PAIR_COLUMNS[b, c] if u >> i & 1 else 0 for i, v in enumerate(boards))
        boards = match if yes else tuple(v ^ w for v, w in zip(boards, match))
    assert visit(start, boards, target, limit)
    print(f'{k} labels and two four-site blocks: depth {target}. '
          f'Verified {len(memo):,} transcript classes.')


if __name__ == '__main__':
    # The binary record forbids label 0 together with an occupant at region 7.
    # Region 15 is the whole four-site block and always answers yes.
    prove(3, (), 14)
    prove(2, (((1, 7, 15), False),), 13)
