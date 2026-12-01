"""Verify simultaneous exact occupancy and the attainable atom-type counts.

Run with Python 3.8 or later. No third-party packages are needed.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product


def inventory_table(n):
    """Direct enumeration using one chosen private site per atom."""
    inventory = set()
    for rank in range(1, n + 1):
        for private in combinations(range(n), rank):
            rest = sorted(set(range(n)) - set(private))
            for membership in product(range(1, 1 << rank), repeat=len(rest)):
                atoms = [1 << x for x in private]
                for x, code in zip(rest, membership):
                    for j in range(rank):
                        if code & (1 << j):
                            atoms[j] |= 1 << x
                inventory.add(tuple(sorted(atoms)))

    records = defaultdict(list)
    for atoms in inventory:
        blocks = []
        for atom in atoms:
            touching = [b for b in blocks if b & atom]
            blocks = [b for b in blocks if not (b & atom)]
            joined = atom
            for b in touching:
                joined |= b
            blocks.append(joined)
        regions = {0}
        for atom in atoms:
            regions |= {u | atom for u in regions}
        occupancy = sum(1 << u for u in regions)
        # A part contains an atom precisely when it contains its private witness.
        witnesses = []
        for i, atom in enumerate(atoms):
            private = atom
            for other in atoms[:i] + atoms[i + 1:]:
                private &= ~other
            witnesses.append((private & -private).bit_length() - 1)
        records[tuple(sorted(blocks))].append((occupancy, tuple(witnesses)))
    return records


@lru_cache(maxsize=None)
def multiplicities(n, positive_regions):
    """Local (signature, minimum, maximum) triples, or None for impossible."""
    frequencies = Counter(
        sum(1 << i for i, u in enumerate(positive_regions) if u & (1 << x))
        for x in range(n)
    )
    if n == 1:
        return ((next(iter(frequencies)), 1, 1),)
    mandatory = []
    maximal = []
    for signature in frequencies:
        smaller = [s for s in frequencies if s != signature and s & signature == s]
        generated = 0
        for s in smaller:
            generated |= s
        if not smaller or generated != signature:
            mandatory.append(signature)
        if not any(t != signature and t & signature == signature for t in frequencies):
            maximal.append(signature)
    if any(frequencies[s] < 2 for s in set(mandatory) & set(maximal)):
        return None

    # Each maximal signature joins the mandatory signatures below it.
    reached = {mandatory[0]}
    while True:
        old = len(reached)
        for m in maximal:
            below = {s for s in mandatory if s & m == s}
            if reached & below:
                reached.update(below)
        if len(reached) == old:
            break
    if len(reached) != len(mandatory):
        return None
    return tuple(
        (s, int(s in mandatory), frequencies[s] - int(s in maximal))
        for s in sorted(frequencies)
    )


@lru_cache(maxsize=None)
def spectrum(n, positive_regions):
    bounds = multiplicities(n, positive_regions)
    if bounds is None:
        return None
    return sum(low for _, low, _ in bounds), sum(high for _, _, high in bounds)


def local_coordinates(n, block):
    """Relabel the sites of a block consecutively for cache reuse."""
    sites = [x for x in range(n) if block & (1 << x)]
    return len(sites), tuple(
        sum(1 << j for j, x in enumerate(sites) if u & (1 << x))
        for u in range(1 << n)
    )


def check(n, max_positive):
    whole = (1 << n) - 1
    records = inventory_table(n)
    partition_ids = list(records)
    direct = [
        (part, occupancy, witnesses)
        for part, invs in records.items()
        for occupancy, witnesses in invs
    ]
    coordinates = {b: local_coordinates(n, b) for b in range(1, whole + 1)}
    positive_families = 0
    for r in range(min(whole - 1, max_positive) + 1):
        for positive in combinations(range(1, whole), r):
            positive_families += 1
            mask = sum(1 << u for u in positive)
            actual = defaultdict(set)
            connected_types = set()
            signatures = [
                sum(1 << i for i, u in enumerate(positive) if u & (1 << x))
                for x in range(n)
            ]
            for part, occ, witnesses in direct:
                if occ & mask == mask:
                    actual[part].add(len(witnesses))
                    if len(part) == 1:
                        connected_types.add(tuple(sorted(signatures[x] for x in witnesses)))
            box = multiplicities(n, positive)
            predicted_types = set()
            if box is not None:
                ranges = [range(low, high + 1) for _, low, high in box]
                for counts in product(*ranges):
                    predicted_types.add(tuple(
                        s for (s, _, _), count in zip(box, counts) for _ in range(count)
                    ))
            if predicted_types != connected_types:
                raise AssertionError((n, positive, predicted_types, connected_types))
            local = {}
            for b, (size, trace) in coordinates.items():
                # Empty/full/repeated local queries place no further restrictions.
                regions = frozenset(trace[u] for u in positive) - {0, (1 << size) - 1}
                local[b] = spectrum(size, tuple(sorted(regions)))
            for part in partition_ids:
                predicted = set()
                if all(local[b] is not None for b in part):
                    lo = sum(local[b][0] for b in part)
                    hi = sum(local[b][1] for b in part)
                    predicted = set(range(lo, hi + 1))
                if predicted != actual.get(part, set()):
                    raise AssertionError((n, part, positive, predicted, actual.get(part)))
    print(
        f"{n:>5} {len(direct):>11} {len(partition_ids):>10} "
        f"{positive_families:>16} {len(partition_ids) * positive_families:>15}",
        flush=True,
    )


if __name__ == "__main__":
    print("sites inventories partitions positive_families checked_records", flush=True)
    for size in range(1, 6):
        check(size, max_positive=(1 << size) if size <= 4 else 4)
