#!/usr/bin/env python3
"""Check the inverse construction for a specified occupied region on one block.

Run with Python 3.8 or later, from any working directory. check_queries.py
supplies an independent enumeration using exact unions and complementary cuts.
All sites are named. Atom names carry no information.
"""

from collections import Counter
from functools import lru_cache, reduce
from itertools import combinations, product
from math import comb, factorial
from operator import or_

from check_queries import connected_records, size


def submasks(mask):
    value = mask
    while value:
        yield value
        value = (value - 1) & mask


@lru_cache(None)
def traces(ground):
    """All irredundant covers of a named set, including disconnected covers."""
    regions = tuple(submasks(ground))
    covers = []
    for m in range(1, size(ground) + 1):
        for atoms in combinations(regions, m):
            if reduce(or_, atoms, 0) != ground:
                continue
            if all(reduce(or_, atoms[:i] + atoms[i+1:], 0) != ground for i in range(m)):
                covers.append(atoms)
    return covers


def components(atoms):
    """Partition atom indices by chains of intersecting locations."""
    todo = set(range(len(atoms)))
    blocks = []
    while todo:
        reached = {todo.pop()}
        frontier = list(reached)
        while frontier:
            i = frontier.pop()
            neighbors = {j for j in todo if atoms[i] & atoms[j]}
            todo -= neighbors
            reached.update(neighbors)
            frontier.extend(neighbors)
        blocks.append(sum(1 << i for i in reached))
    return blocks


def record(atoms):
    unions = {0}
    for atom in atoms:
        unions.update({u | atom for u in unions})
    assert len(unions) == 1 << len(atoms)
    return sum(1 << u for u in unions)


def pair_records(n):
    pair = 3
    rest = ((1 << n) - 1) ^ pair
    generated = set()
    predicted = Counter()
    neighbors = Counter()
    for atoms in traces(rest):
        blocks = components(atoms)
        choices = [tuple(submasks(block)) for block in blocks]
        ways = 1
        for block in blocks:
            ways *= 2 ** size(block) - 1
        predicted[len(atoms) + 1] += 2 * ways
        for picked in product(*choices):
            selected = reduce(or_, picked, 0)
            for shared in (1, 2):
                extended = [atom | shared if selected & (1 << i) else atom
                            for i, atom in enumerate(atoms)]
                result = record([pair] + extended)
                assert result not in generated
                generated.add(result)
                neighbors[len(atoms) + 1, size(selected)] += 1
    return generated, predicted, neighbors


def region_records(whole, region):
    """Take both traces and attach each overlap site on both sides."""
    generated = set()
    for overlap in submasks(region):
        if overlap == region:
            continue
        shared = [1 << i for i in range(whole.bit_length()) if overlap & (1 << i)]
        for marked, unmarked in product(traces(region ^ overlap), traces(whole ^ region)):
            left = (1 << len(marked)) - 1
            right = ((1 << len(unmarked)) - 1) << len(marked)
            choices = [m | u for m in submasks(left) for u in submasks(right)]
            for attachments in product(choices, repeat=len(shared)):
                extended = list(marked + unmarked)
                for site, incident in zip(shared, attachments):
                    for i in range(len(extended)):
                        if incident & (1 << i):
                            extended[i] |= site
                if len(components(extended)) == 1:
                    result = record(extended)
                    assert result not in generated
                    generated.add(result)
    return generated


@lru_cache(None)
def pure_count(sites, rank):
    """Labelled sites, unlabelled atoms, all private singleton types present."""
    types = 2 ** rank - 1
    labelled = sum((-1) ** i * comb(rank, i) * (types - i) ** sites
                   for i in range(rank + 1))
    assert labelled % factorial(rank) == 0
    return labelled // factorial(rank)


@lru_cache(None)
def all_profiles(d, e):
    """Coefficients of the full two-colour EGF, multiplied by d! e!."""
    counts = Counter()
    for t in range(d + 1):
        for r in range(d - t + 1):
            for q in range(e + 1):
                mixed = (2 ** r - 1) * (2 ** q - 1)
                count = comb(d, t) * pure_count(d - t, r) * pure_count(e, q) * mixed ** t
                if count:
                    counts[r, q, t] = count
    return counts


@lru_cache(None)
def connected_profiles(d, e):
    """Compute log W by splitting off the component of a distinguished site."""
    if d == e == 0:
        return Counter()
    counts = all_profiles(d, e).copy()
    # Distinguish an inside site when there is one, otherwise an outside site.
    for i in range(1 if d else 0, d + 1):
        for j in range(0 if d else 1, e + 1):
            if (i, j) == (d, e):
                continue
            names = comb(d - 1, i - 1) * comb(e, j) if d else comb(e - 1, j - 1)
            for (r, q, t), c in connected_profiles(i, j).items():
                for (u, v, h), a in all_profiles(d - i, e - j).items():
                    counts[r + u, q + v, t + h] -= names * c * a
    assert min(counts.values(), default=0) >= 0
    return +counts


@lru_cache(None)
def pair_ratio(sites, rank, touching):
    """Coefficient of A(x,(1+y)z)/A(x,z), including the power of y."""
    if touching > rank:
        return 0
    answer = comb(rank, touching) * pure_count(sites, rank)
    for i in range(1, sites + 1):
        for j in range(1, min(i, rank) + 1):
            answer -= comb(sites, i) * pure_count(i, j) * pair_ratio(sites - i, rank - j, touching)
    return answer


def check_profile_counts(n, models):
    whole = (1 << n) - 1
    observed = [Counter() for _ in range(n + 1)]
    for model in models:
        atoms = []
        for u in range(1, whole + 1):
            if model & (1 << u) and not any((old & u) == old for old in atoms):
                atoms.append(u)
        for d in range(n + 1):
            region = (1 << d) - 1
            if model & (1 << region):
                outside = [a for a in atoms if a & (whole ^ region)]
                shared = region & reduce(or_, outside, 0)
                observed[d][len(atoms) - len(outside), len(outside), size(shared)] += 1
    for d, counts in enumerate(observed):
        assert counts == connected_profiles(d, n - d), (n, d)
    print(f'  log W matches all marked/unmarked ranks and overlap sizes for d=0..{n}')


def check(n):
    whole = (1 << n) - 1
    models = connected_records(n)
    pairs, predicted, neighbors = pair_records(n)
    expected = {model for model in models if model & (1 << 3)}
    assert pairs == expected
    ranks = Counter(size(model).bit_length() - 1 for model in expected)
    assert ranks == predicted
    for j in range(2, n):
        for t in range(j):
            assert neighbors[j, t] == 2 * pair_ratio(n - 2, j - 1, t)
            assert bool(neighbors[j, t]) == (t > 0 and (j < n - 1 or t == j - 1))
        assert ranks[j] == sum(neighbors[j, t] for t in range(j))
    print(f'{n} sites: {len(expected)} inventories occupy a fixed pair; '
          f'counts by total rank {dict(sorted(ranks.items()))}')
    if n <= 5:
        observations = 0
        for region in range(1, whole):
            expected = {model for model in models if model & (1 << region)}
            assert region_records(whole, region) == expected
            observations += len(expected)
        print(f'  All {whole - 1} nonempty proper regions, {observations} occupied cases, '
              'each generated exactly once')
    if n <= 6:
        check_profile_counts(n, models)


if __name__ == '__main__':
    for n in (1, 2):
        check_profile_counts(n, connected_records(n))
    for n in range(3, 8):
        check(n)
