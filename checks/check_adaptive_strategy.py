#!/usr/bin/env python3
"""Exercise the optimal adaptive algorithm using an exact-occupancy oracle.

Run with Python 3.8 or later alongside check_queries.py. The decoder sees only
the size of the connected block and a yes/no function. It never sees the true
atom locations or their number.
"""

from functools import reduce
from operator import or_

from check_queries import connected_records, size


def submasks(mask):
    value = mask
    while value:
        yield value
        value = (value - 1) & mask
    yield 0


def minimal_members(masks):
    minimal = []
    for mask in sorted(masks, key=size):
        if not any((old & mask) == old for old in minimal):
            minimal.append(mask)
    return minimal


def decode(n, occupied):
    whole = (1 << n) - 1
    if n <= 2:
        return [whole]
    if n == 3:
        yes = [region for region in (3, 5) if occupied(region)]
        if not yes:
            return [whole]
        return yes if len(yes) == 2 else yes + [6]

    def pick(candidates, positive):
        # Exactly one of these candidates is known to satisfy the predicate.
        for candidate in candidates[:-1]:
            if positive(candidate):
                return candidate
        return candidates[-1]

    def positive_omission(p):
        return occupied(whole ^ p)

    def complete_groups(known):
        remaining = whole ^ reduce(or_, known, 0)
        yes = [p for p in submasks(remaining) if p and positive_omission(p)]
        return known + minimal_members(yes)

    singles = [1 << i for i in range(n) if positive_omission(1 << i)]
    if len(singles) >= 2:
        groups = complete_groups(singles)
    elif singles:
        a = singles[0]
        remaining = whole ^ a
        limit = (n - 2) // 2
        for k in range(2, limit + 1):
            yes = [p for p in submasks(remaining) if size(p) == k and positive_omission(p)]
            if yes:
                groups = complete_groups([a, yes[0]])
                break
        else:
            # There is exactly one further group. Smaller omissions are already
            # known negative, and the two private groups leave a shared site.
            candidates = [p for p in submasks(remaining) if max(1, limit) < size(p) < n - 1]
            groups = [a, pick(candidates, positive_omission)]
    else:
        limit = (n - 1) // 2
        for k in range(2, limit + 1):
            layer = [p for p in range(1, whole) if size(p) == k]
            if n % 2 and k == limit:
                # If a compound remains, both groups have this size. One
                # unqueried position can be filled from their known count.
                yes = [p for p in layer[:-1] if positive_omission(p)]
                if not yes:
                    return [whole]
                groups = yes if len(yes) == 2 else yes + [layer[-1]]
                break
            yes = [p for p in layer if positive_omission(p)]
            if not yes:
                continue
            if 3 * k <= n - 1:
                groups = complete_groups([yes[0]])
            elif len(yes) == 2:
                groups = yes
            else:
                remaining = whole ^ yes[0]
                candidates = [p for p in submasks(remaining) if k < size(p) < n - k]
                groups = [yes[0], pick(candidates, positive_omission)]
            break
        else:
            return [whole]
    if len(groups) == 2:
        return [whole ^ group for group in groups]
    shared = whole ^ reduce(or_, groups, 0)
    atoms = []
    for group in groups:
        candidates = [group | extra for extra in submasks(shared) if size(group | extra) > 1]
        atoms.append(pick(candidates, occupied))
    return atoms


def check(n):
    models = connected_records(n)
    whole = (1 << n) - 1
    worst = 0
    for model in models:
        queried = set()

        def oracle(region):
            if region not in (0, whole) and size(region) >= 2:
                queried.add(region)
            return bool(model & (1 << region))

        atoms = decode(n, oracle)
        unions = {0}
        for atom in atoms:
            unions.update({u | atom for u in unions})
        assert sum(1 << u for u in unions) == model
        worst = max(worst, len(queried))
    assert worst == (0 if n <= 2 else 2 ** (n - 1) - 2)
    print(f'{n} sites: recovered all {len(models)} connected inventories, '
          f'at most {worst} distinct nontrivial questions')


if __name__ == '__main__':
    for n in range(1, 8):
        check(n)
