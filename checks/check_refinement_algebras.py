"""Verify the finite multiplicity statement for Boolean algebras of named parts.

The necessity test enumerates fine inventories and projections without using the
witness construction. The sufficiency test builds witnesses for prescribed
counts, then recovers their occupants and cut records from actual unions.
"""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product

from check_pointed import traces
from check_refinement import cut_sides, membership_types, private_sites, unions


def lift(mask, fibres):
    """Inverse image of a site mask, or union of disjoint material supports."""
    return sum(fibre for i, fibre in enumerate(fibres) if mask & (1 << i))


def record_on_fibres(rows, fibres):
    """Read off every occupied saturated region and every successful fine cut."""
    whole = sum(fibres)
    assert all(fibres) and not any(a & b for a, b in combinations(fibres, 2))
    fine = unions(rows)
    assert fine[-1] == whole and len(set(fine)) == len(fine)
    saturated = {}
    for support, region in enumerate(fine):
        coarse = 0
        for i, fibre in enumerate(fibres):
            part = region & fibre
            if part == fibre:
                coarse |= 1 << i
            elif part:
                break
        else:
            saturated[coarse] = support
    return saturated, cut_sides(set(fine), whole)


def check_record(old, rows, fibres):
    saturated, cuts = record_on_fibres(rows, fibres)
    assert saturated.keys() == set(old)
    assert cuts == {lift(side, fibres) for side in cut_sides(set(old), old[-1])}
    return [saturated[extent] for extent in old]


def small_queries(rank):
    for arity in range(3):
        yield from combinations_with_replacement(range(1 << rank), arity)


def coarse_patterns(old, names):
    rank = (len(old) - 1).bit_length()
    required = Counter(membership_types(names, rank))
    site_types = membership_types([old[p] for p in names], old[-1].bit_length())
    return required, site_types


def check_arbitrary_refinements(max_sites):
    """Exhaust projections up to renaming coarse sites, including disconnected cases."""
    coarse_records = {}
    refinements = queries = 0
    saw_optional = saw_repeated_required = False
    for n in range(1, max_sites + 1):
        models = traces((1 << n) - 1)
        for rows in models:
            old = unions(rows)
            coarse_records[n, frozenset(old)] = old
        for fibres in models:
            if any(a & b for a, b in combinations(fibres, 2)):
                continue
            for rows in models:
                saturated, cuts = record_on_fibres(rows, fibres)
                old = coarse_records.get((len(fibres), frozenset(saturated)))
                if old is None:
                    continue
                old_cuts = cut_sides(set(old), old[-1])
                if cuts != {lift(side, fibres) for side in old_cuts}:
                    continue
                rank = (len(old) - 1).bit_length()
                for names in small_queries(rank):
                    required, site_types = coarse_patterns(old, names)
                    supports = [saturated[old[p]] for p in names]
                    actual = Counter(membership_types(supports, len(rows)))
                    assert all(actual[t] >= k for t, k in required.items())
                    assert set(actual) <= set(site_types)
                    saw_optional |= bool(actual.keys() - required.keys())
                    saw_repeated_required |= max(required.values()) >= 2
                    queries += 1
                refinements += 1
    assert saw_optional and saw_repeated_required
    return refinements, queries


def selective_rows(atoms, n, active_sites):
    """Split only the selected sites. Keep each original site as layer zero."""
    fibres = [1 << x for x in range(n)]
    rows = list(atoms)
    for i, x in enumerate(active_sites):
        middle = 1 << (n + 2 * i)
        common = middle << 1
        fibres[x] |= middle | common
        for j, a in enumerate(atoms):
            if a & (1 << x):
                rows[j] |= common
        rows.append(middle | common)
    return rows, fibres


def split_rows(rows, n, ranks):
    """Over a private site put all nonempty subsets of the row's children."""
    fibres = [1 << x for x in range(n)]
    children = []
    supports = []
    next_site = n
    for row, rank, private in zip(rows, ranks, private_sites(rows)):
        assert rank >= 1 and private
        supports.append(((1 << rank) - 1) << len(children))
        # Reuse the old private site for the full subset, seen by every child.
        group = [row] * rank
        for label in range(1, (1 << rank) - 1):
            site = 1 << next_site
            next_site += 1
            fibres[private[0]] |= site
            for j in range(rank):
                if label & (1 << j):
                    group[j] |= site
        children.extend(group)
    return children, fibres, supports


def check_witness(atoms, names, target, active_sites, use_last_row=False):
    old = unions(atoms)
    n = old[-1].bit_length()
    rows, fibres = selective_rows(atoms, n, active_sites)
    named_lift = check_record(old, rows, fibres)
    # Read each named occupant by its exact location, then check every incidence.
    for p in names:
        expected = p | sum(1 << (len(atoms) + i) for i, x in enumerate(active_sites)
                           if old[p] & (1 << x))
        assert named_lift[p] == expected

    types = membership_types([named_lift[p] for p in names], len(rows))
    ranks = [1] * len(rows)
    assert set(types) == target.keys()
    for t, count in Counter(types).items():
        candidates = [i for i, pattern in enumerate(types) if pattern == t]
        i = candidates[-1] if use_last_row else candidates[0]
        ranks[i] += target[t] - count
    children, split_fibres, child_supports = split_rows(rows, n + 2 * len(active_sites), ranks)
    intermediate = check_record(unions(rows), children, split_fibres)
    assert intermediate == unions(child_supports)

    composite = [lift(fibre, split_fibres) for fibre in fibres]
    final = check_record(old, children, composite)
    assert final == [intermediate[s] for s in named_lift]
    actual = Counter(membership_types([final[p] for p in names], len(children)))
    assert actual == target


def check_bounded_witnesses():
    checked = 0
    for n in range(1, 4):
        for atoms in traces((1 << n) - 1):
            for names in small_queries(len(atoms)):
                required, site_types = coarse_patterns(unions(atoms), names)
                patterns = sorted(set(site_types))
                # Required counts take their minimum or one more. Optional
                # types may be omitted, witnessed once, or split into two.
                ranges = [range(required[t], required[t] + 2) if t in required
                          else range(3) for t in patterns]
                for counts in product(*ranges):
                    target = {t: k for t, k in zip(patterns, counts) if k}
                    active = [site_types.index(t) for t in target if t not in required]
                    check_witness(atoms, names, target, active)
                    checked += 1
    return checked


def check_shared_type_example():
    # A and A' both belong only to P. A meets B twice, B meets C once,
    # and A' is a separate cut block. The names are P = A | A', Q = B, R = C.
    atoms = (0b0110001, 0b0000010, 0b1110100, 0b1001000)
    names = (0b0011, 0b0100, 0b1000)
    old = unions(atoms)
    required, sites = coarse_patterns(old, names)
    assert required == {1: 2, 2: 1, 4: 1}
    assert sites == [1, 1, 2, 4, 3, 3, 6]
    assert cut_sides(set(old), old[-1]) == {0, 2, old[-1] ^ 2, old[-1]}
    checked = 0
    for pq, qr in product(range(3), repeat=2):
        target = {1: 3, 2: 1, 4: 1}
        if pq:
            target[3] = pq
        if qr:
            target[6] = qr
        # Either of the two shared P,Q sites can supply the one initial witness.
        for shared in ((4,), (5,)) if pq else ((),):
            active = shared + ((6,) if qr else ())
            for use_last_row in (False, True):
                check_witness(atoms, names, target, active, use_last_row)
                checked += 1
    return checked


if __name__ == "__main__":
    refinements, queries = check_arbitrary_refinements(5)
    print(f"Verified the necessary type bounds in {queries} named records "
          f"across all {refinements} agreeing projections through five fine sites.")
    count = check_bounded_witnesses()
    print(f"Verified {count} prescribed finite multiplicities through three coarse sites.")
    count = check_shared_type_example()
    print(f"Verified {count} seven-site witnesses with a repeated old type and two optional types.")
