"""Verify the four- and five-site lower bound on enumerated inventories.

Try all nonconstant first probes and, wherever a full local star cannot be
preserved on the first answer, all nonconstant second probes. Check witnesses
against the exact answer columns, independently of the case split in the proof.
"""
from functools import reduce
from itertools import product
from operator import or_

from check_adaptive import probe_columns
from check_queries import connected_records, size


def local_data(n):
    whole = (1 << n) - 1
    regions = [u for u in range(whole + 1) if size(u) >= 2]
    records = connected_records(n)
    columns = dict(zip(regions, probe_columns(records, regions)))
    compound = sum(1 << i for i, record in enumerate(records) if size(record) == 4)
    stars = [columns[whole ^ (1 << a)] & compound for a in range(n)]
    for star in stars:
        assert size(star) == (1 << (n - 1)) - 2
        assert all(size(star & col) in (0, 1, size(star)) for col in columns.values())
    return records, columns, stars


def punctured_grid(left, right):
    """Check the row/column induction on equality grids with ≤1 missing pair."""
    verified = {}
    for rows in range(1, left + 1):
        for cols in range(1, right + 1):
            cells = frozenset(product(range(rows), range(cols)))
            lines = [frozenset((i, j) for j in range(cols)) for i in range(rows)]
            lines += [frozenset((i, j) for i in range(rows)) for j in range(cols)]
            tests = lines + [frozenset([cell]) for cell in cells]
            for missing in (0, 1):
                grid = cells - ({(0, 0)} if missing else set())
                if min(rows, cols) == 1:
                    # An ordinary equality search on the surviving coordinates.
                    verified[rows, cols, missing] = max(0, len(grid) - 1)
                    continue
                target = rows + cols - 2
                if len(grid) > 2 ** (target - 1):
                    verified[rows, cols, missing] = target
                    continue
                witnesses = []
                for i, line in enumerate(lines):
                    subgrid = grid - line
                    shape = (rows - 1, cols) if i < rows else (rows, cols - 1)
                    holes = shape[0] * shape[1] - len(subgrid)
                    if verified[shape + (holes,)] >= target - 1:
                        witnesses.append(subgrid)
                for test in tests:
                    assert any(w <= test or w.isdisjoint(test) for w in witnesses)
                verified[rows, cols, missing] = target
    return verified[left, right, 1]


def verify_two_blocks(n, m):
    records_a, columns_a, stars_a = local_data(n)
    records_b, columns_b, stars_b = local_data(m)
    len_b = len(records_b)
    full_a, full_b = (1 << len(records_a)) - 1, (1 << len_b) - 1

    def rectangle(a, b):
        return reduce(or_, (b << (i * len_b) for i in range(len(records_a)) if a >> i & 1), 0)

    universe = rectangle(full_a, full_b)
    questions = [rectangle(a, b) for a, b in product(columns_a.values(), columns_b.values())
                 if a != full_a or b != full_b]
    stars = [rectangle(a, full_b) for a in stars_a] + [rectangle(full_a, b) for b in stars_b]
    shortened = [rectangle(a ^ (1 << i), full_b)
                 for a in stars_a for i in range(len(records_a)) if a >> i & 1]
    shortened += [rectangle(full_a, b ^ (1 << i))
                  for b in stars_b for i in range(len_b) if b >> i & 1]
    grids = [rectangle(a, b) for a, b in product(stars_a, stars_b)]

    depth_a = (1 << (n - 1)) - 2
    depth_b = (1 << (m - 1)) - 2
    assert punctured_grid(depth_a, depth_b) == depth_a + depth_b - 2
    joint_first = punctures = 0
    for first in questions:
        if any(star & first in (0, star) for star in stars):
            continue
        joint_first += 1
        after_no = universe ^ first
        for second in questions:
            branches = (after_no & second, after_no & ~second)
            if any(w & branch == w for branch in branches for w in shortened):
                continue
            # This surviving grid still costs depth_a + depth_b - 2. A
            # zero- or one-bit difference means at most one pair is missing.
            assert any((absent := grid & ~branch) & (absent - 1) == 0
                       for branch in branches for grid in grids)
            punctures += 1
    assert joint_first == n * m
    print(f'{n}+{m}: checked {size(universe)} product inventories, {len(questions)} '
          f'first probes and {joint_first * len(questions)} second probes. '
          f'{punctures} branches use the punctured grid. Depth {depth_a + depth_b}.')


if __name__ == '__main__':
    verify_two_blocks(4, 5)
