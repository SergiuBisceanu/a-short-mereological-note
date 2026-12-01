#!/usr/bin/env python3
"""Check fixed exact-region tests against independently enumerated inventories.

Run with Python 3.8 or later. A region is a bit mask on the named sites.
Each answer record is itself a bit mask, with bit r set for occupied region r.
Only the Python standard library is needed.
"""

from itertools import combinations


def size(mask):
    return bin(mask).count('1')


def connected_records(n):
    """Enumerate increasing tuples of nonempty atom locations directly."""
    whole = (1 << n) - 1
    found = []

    def extend(unions, first):
        if whole in unions:
            # A proper occupied region with occupied complement is a cut.
            if all((whole ^ u) not in unions for u in unions if u not in (0, whole)):
                found.append(sum(1 << u for u in unions))
            return  # A further atom could have no private site.
        for atom in range(first, whole + 1):
            new_unions = {u | atom for u in unions}
            # All subfamilies must have distinct unions. A collision now
            # remains a collision after appending any further locations.
            if len(new_unions) == len(unions) and new_unions.isdisjoint(unions):
                extend(unions | new_unions, atom + 1)

    extend({0}, 1)
    assert len(set(found)) == len(found)
    return found


def disjoint_omissions(eligible, used_sites=0, start=0, omitted=0):
    yield omitted
    for i in range(start, len(eligible)):
        region = eligible[i]
        if not (region & used_sites):
            yield from disjoint_omissions(eligible, used_sites | region, i + 1,
                                         omitted | (1 << region))


def identifies(records, queried):
    return len({record & queried for record in records}) == len(records)


def check_one_block(n):
    whole = (1 << n) - 1
    records = connected_records(n)
    eligible = [r for r in range(whole) if size(r) >= 2]
    complete = sum(1 << r for r in eligible)
    good = set(disjoint_omissions(eligible))
    if n <= 4:
        # Compare *every* query family with its observed partition of models.
        for choice in range(1 << len(eligible)):
            omitted = sum(1 << r for i, r in enumerate(eligible) if choice & (1 << i))
            assert identifies(records, complete ^ omitted) == (omitted in good)
    else:
        # Project every O(disjoint) omission family. Any other family contains
        # an intersecting pair, so checking every such pair covers the rest by
        # monotonicity of information, without enumerating 2^56 panels at n=6.
        for omitted in good:
            assert identifies(records, complete ^ omitted)
    obstructions = 0
    for u, v in combinations(eligible, 2):
        if u & v:
            omitted = (1 << u) | (1 << v)
            assert not identifies(records, complete ^ omitted)
            obstructions += 1
    minimum = len(eligible) - max(size(mask) for mask in good)
    expected = 0 if n <= 2 else 2 ** n - n - 2 - n // 2
    assert minimum == expected
    print(f'{n} sites: {len(records)} connected inventories, {len(good)} identifying '
          f'panels, {obstructions} minimal obstructions, minimum {minimum} tests')
    return records


def check_two_blocks():
    # On a 3+3 split, try all 64 choices of locally accessible traces, each
    # with and without all nine questions that cut both blocks. Alternate the
    # padded form and the unpadded form of queries to test their equivalence.
    local = connected_records(3)
    whole = 7
    pairs = (3, 5, 6)
    records = []
    for left in local:
        for right in local:
            regions = (u | (v << 3) for u in range(8) if left & (1 << u)
                       for v in range(8) if right & (1 << v))
            records.append(sum(1 << r for r in regions))
    joint = sum(1 << (u | (v << 3)) for u in pairs for v in pairs)
    for choice in range(64):
        queried = 0
        for i, pair in enumerate(pairs):
            if choice & (1 << i):
                queried |= 1 << (pair | ((whole << 3) if i % 2 else 0))
            if choice & (1 << (i + 3)):
                queried |= 1 << ((pair << 3) | (whole if i % 2 else 0))
        expected = size(choice & 7) >= 2 and size(choice >> 3) >= 2
        assert identifies(records, queried) == expected
        assert identifies(records, queried | joint) == expected
    print('3+3 sites: all 64 local trace selections, with and without nine joint tests, agree')


if __name__ == '__main__':
    for n in range(1, 7):
        check_one_block(n)
    check_two_blocks()
