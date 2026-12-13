#!/usr/bin/env python3
"""Check restricted-cut reconstruction independently on all covers through 5 sites.

The qualitative cells specify which regions may be cut. Atom locations are
arbitrary subsets, not necessarily unions of qualitative cells. Direct union
tables determine every observed answer and every occupant's actual atom count.
The predicted spectra and the partition-inversion count are computed separately.
Only the Python standard library is needed.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import factorial

from check_signed import _partitions, _shared_choices


@lru_cache(None)
def partitions(items):
    """Set partitions, with each cell represented by the union of its items."""
    if not items:
        return ((),)
    first, rest = items[0], items[1:]
    result = []
    for cells in partitions(rest):
        result.append(tuple(sorted((first,) + cells)))
        for i, cell in enumerate(cells):
            result.append(tuple(sorted(cells[:i] + (first | cell,) + cells[i + 1:])))
    return tuple(result)


def unions(atoms):
    values = [0]
    for atom in atoms:
        values += [region | atom for region in values]
    return values


def inventories(n):
    """Enumerate all injective fusion-by-union maps without a connectivity test."""
    whole = (1 << n) - 1
    found = []

    def extend(atoms, values, start):
        if whole in values:
            found.append((atoms, tuple(values)))
            return
        for atom in range(start, whole + 1):
            additions = [region | atom for region in values]
            if len(set(additions)) == len(values) and set(additions).isdisjoint(values):
                extend(atoms + (atom,), values + additions, atom + 1)

    extend((), [0], 1)
    return found


def graph_blocks(atoms, qualitative, n):
    """Components of the union of the material and qualitative equivalences."""
    remaining = set(range(n))
    blocks = []
    while remaining:
        reached = 1 << remaining.pop()
        while True:
            enlarged = reached
            for edge in atoms + qualitative:
                if edge & reached:
                    enlarged |= edge
            if enlarged == reached:
                break
            reached = enlarged
        remaining.difference_update(x for x in range(n) if reached & (1 << x))
        blocks.append(reached)
    return tuple(sorted(blocks))


def multiply(left, right):
    result = Counter()
    for i, a in left.items():
        for j, b in right.items():
            result[i + j] += a * b
    return result


@lru_cache(None)
def unrestricted(sites, positive):
    """H_Q from the private-site formula, independently of union enumeration."""
    if not sites:
        return Counter({0: 1})
    signature = tuple(sum(1 << i for i, u in enumerate(positive) if u & (1 << x))
                      for x in range(sites.bit_length()))
    result = Counter()
    private = sites
    while private:
        shared = sites ^ private
        for groups in _partitions(private, signature):
            types = tuple(sorted(signature[(g & -g).bit_length() - 1] for g in groups))
            ways = 1
            for x in range(sites.bit_length()):
                if shared & (1 << x):
                    ways *= _shared_choices(types, signature[x])
            result[len(groups)] += ways
        private = (private - 1) & sites
    return +result


@lru_cache(None)
def connected_count(qualitative, positive):
    """Möbius inversion on partitions of the qualitative cells."""
    result = Counter()
    for partition in partitions(qualitative):
        term = Counter({0: 1})
        for region in partition:
            term = multiply(term, unrestricted(region, positive))
        coefficient = (-1) ** (len(partition) - 1) * factorial(len(partition) - 1)
        result.update({rank: coefficient * count for rank, count in term.items()})
    assert all(value >= 0 for value in result.values()), (qualitative, positive, result)
    return +result


def positive_count(qualitative, observed, positive):
    result = Counter({0: 1})
    for block in observed:
        cells = tuple(q for q in qualitative if q & block)
        result = multiply(result, connected_count(cells, positive))
    return result


def check(n):
    whole = (1 << n) - 1
    models = inventories(n)
    totals = Counter(inventories=len(models))
    for qualitative in partitions(tuple(1 << x for x in range(n))):
        totals['qualitative_partitions'] += 1
        admissible = set(unions(qualitative))
        grouped = defaultdict(list)
        for atoms, values in models:
            occupied = set(values)
            successful = {u for u in admissible if u in occupied and whole ^ u in occupied}
            observed = tuple(sorted(u for u in successful if u and
                                    not any(v and v != u and v & u == v for v in successful)))
            assert observed == graph_blocks(atoms, qualitative, n)
            assert set(unions(observed)) == successful
            grouped[observed].append((atoms, values))
            # A finite partition has exact occupants on all sides iff each
            # side succeeds as a binary cut. Extra labels add no information.
            for panel in partitions(qualitative):
                assert all(u in occupied for u in panel) == all(u in successful for u in panel)
                totals['labelled_partitions'] += 1
            totals['models_with_access'] += 1

        # Every coarsening is realizable, including one atom per observed block.
        assert set(grouped) == set(partitions(qualitative))
        for observed, candidates in grouped.items():
            totals['observed_records'] += 1
            rank_counts = Counter(len(atoms) for atoms, _ in candidates)
            merges = sum(sum(bool(q & block) for q in qualitative) > 1 for block in observed)
            assert set(rank_counts) == set(range(len(observed), n - merges + 1))
            assert positive_count(qualitative, observed, ()) == rank_counts
            spectra = defaultdict(set)
            counts_by_region = defaultdict(Counter)
            for atoms, values in candidates:
                for support, region in enumerate(values):
                    counts_by_region[region][len(atoms)] += 1
                    local = tuple(sum(1 for i, atom in enumerate(atoms)
                                      if support & (1 << i) and atom & block)
                                  for block in observed if block & region)
                    spectra[region].add(local)
            for region in range(1, whole + 1):
                ranges = []
                for block in observed:
                    inside = block & region
                    if not inside:
                        continue
                    epsilon = any(q != block and q & block == q and q & inside == q
                                  for q in qualitative)
                    ranges.append(range(1, bin(inside).count('1') - int(epsilon) + 1))
                predicted = set(product(*ranges))
                assert spectra[region] == predicted, (n, qualitative, observed, region,
                                                      spectra[region], predicted)
                forced = sum(counts_by_region[region].values()) == len(candidates)
                assert forced == (region in set(unions(observed)))
                assert positive_count(qualitative, observed, (region,)) == counts_by_region[region]
                totals['region_spectra'] += 1

            if n <= 4:
                # All ordered one-positive/one-negative records, including
                # contradictory or constant answers and non-admissible regions.
                for yes, no in product(range(whole + 1), repeat=2):
                    predicted = positive_count(qualitative, observed, (yes,)).copy()
                    predicted.subtract(positive_count(qualitative, observed, tuple(sorted({yes, no}))))
                    assert all(value >= 0 for value in predicted.values())
                    predicted = +predicted
                    actual = Counter(len(atoms) for atoms, values in candidates
                                     if yes in values and no not in values)
                    assert predicted == actual, (qualitative, observed, yes, no)
                    totals['signed_records'] += 1
    return totals


if __name__ == '__main__':
    total = Counter()
    for n in range(1, 6):
        counts = check(n)
        total.update(counts)
        print(f"{n} sites: {counts['inventories']} inventories, "
              f"{counts['qualitative_partitions']} access partitions, "
              f"{counts['region_spectra']} exact spectra", flush=True)
    print('Restricted-cut checks passed: ' + ', '.join(f'{key}={value}' for key, value in total.items()))
