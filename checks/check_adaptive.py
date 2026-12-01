#!/usr/bin/env python3
"""Build and replay optimal adaptive decision trees on one block (Python 3.8+).

The analytic first-probe lower bound is checked on the actual two-atom covers.
At each branch the tree asks only whether one named region is occupied.
Run without arguments for 3–6 sites. Pass --max-sites 7 to include seven.
"""

import argparse
from functools import lru_cache
from check_queries import connected_records, size


count_bits = getattr(int, "bit_count", size)


def probe_columns(records, regions):
    nbytes = (len(records) + 7) // 8
    buffers = [bytearray(nbytes) for _ in regions]
    for i, record in enumerate(records):
        byte, bit = divmod(i, 8)
        for region, buf in zip(regions, buffers):
            if record & (1 << region):
                buf[byte] |= 1 << bit
    return [int.from_bytes(buf, 'little') for buf in buffers]


def check_family(n, records):
    whole = (1 << n) - 1
    regions = [u for u in range(1, whole) if count_bits(u) >= 2]
    columns = probe_columns(records, regions)
    star_size = (1 << (n - 1)) - 2
    two_atoms = sum(1 << i for i, record in enumerate(records) if count_bits(record) == 4)
    stars = [columns[regions.index(whole ^ (1 << a))] & two_atoms for a in range(n)]
    # Whichever probe is asked first, an entire fixed-partner family of this
    # size receives the same answer. On that family each further informative
    # probe is an equality test on the other atom, hence costs size - 1.
    for column in columns:
        assert any(count_bits(star) == star_size and column & star in (0, star)
                   for star in stars)
    for star in stars:
        assert all(count_bits(column & star) in (0, 1, star_size) for column in columns)

    def construct(version, depth, available):
        count = count_bits(version)
        if count == 1:
            return version.bit_length() - 1
        if count > 1 << depth:
            return None
        if any(count_bits(star & version) > depth + 1 for star in stars):
            return None
        splits = []
        for index in available:
            yes = columns[index] & version
            no = version ^ yes
            if yes and no:
                large, small = sorted((yes, no), key=count_bits, reverse=True)
                splits.append((count_bits(large), large, small, index, yes == large))
        # A query constant at this node is constant throughout its descendants.
        useful = [s[3] for s in splits]
        for _, large, small, index, yes_large in sorted(splits):
            left = construct(large, depth - 1, useful)
            if left is not None:
                right = construct(small, depth - 1, useful)
                if right is not None:
                    yes, no = (left, right) if yes_large else (right, left)
                    return regions[index], yes, no
        return None

    path_limit = star_size
    tree = construct((1 << len(records)) - 1, path_limit, range(len(regions)))
    assert tree is not None
    max_depth = 0
    for i, record in enumerate(records):
        node, depth = tree, 0
        while isinstance(node, tuple):
            region, yes, no = node
            node = yes if record & (1 << region) else no
            depth += 1
        assert node == i
        max_depth = max(max_depth, depth)
    assert max_depth == path_limit
    return max_depth


def check_two_blocks(a, b, separate_cost):
    """Test every choice of first and subsequent pure or mixed occupancy probe.

    Independent block trees give the upper bound. Excluding all trees one
    question shallower therefore proves the direct sum in these small cases.
    """
    left, right = connected_records(a), connected_records(b)
    models = [(x, y) for x in left for y in right]
    local = []
    for n in (a, b):
        whole = (1 << n) - 1
        # Empty and full traces are both constant-yes factors.
        local.append([whole] + [u for u in range(whole) if count_bits(u) >= 2])
    columns = []
    for u in local[0]:
        for v in local[1]:
            column = sum(1 << i for i, (x, y) in enumerate(models)
                         if x & (1 << u) and y & (1 << v))
            columns.append(column)

    @lru_cache(maxsize=100000)
    def feasible(version, depth):
        count = count_bits(version)
        if count <= 1:
            return True
        if count > 1 << depth:
            return False
        partitions = set()
        for column in columns:
            yes = column & version
            no = version ^ yes
            if yes and no:
                large, small = sorted((yes, no), key=count_bits, reverse=True)
                if count_bits(large) <= 1 << (depth - 1):
                    partitions.add((count_bits(large), large, small))
        return any(feasible(large, depth - 1) and feasible(small, depth - 1)
                   for _, large, small in sorted(partitions))

    assert not feasible((1 << len(models)) - 1, separate_cost - 1)
    print(f'{a}+{b} sites: {len(models)} records, joint depth {separate_cost}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-sites', type=int, choices=range(3, 8), default=6)
    args = parser.parse_args()
    depths = {}
    for n in range(3, args.max_sites + 1):
        records = connected_records(n)
        restricted = [record for record in records if count_bits(record) <= 4]
        sparse = check_family(n, restricted)
        full = check_family(n, records)
        depths[n] = full
        print(f'{n} sites: {len(restricted)} simple/two-atom records, depth {sparse}; '
              f'{len(records)} connected records, depth {full}', flush=True)

    for a, b in ((3, 3), (3, 4), (4, 4)):
        if b in depths:
            check_two_blocks(a, b, depths[a] + depths[b])


if __name__ == '__main__':
    main()
