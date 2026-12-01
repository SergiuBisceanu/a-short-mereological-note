"""Verify finite material algebras on a prescribed map of fine sites to old sites.

The decision procedure uses only fibre sizes and coarse atom incidences. The
independent enumeration constructs irredundant covers of the fine sheet and
reads their saturated regions and successful cuts directly from all row unions.
"""

from itertools import combinations, combinations_with_replacement
from functools import reduce
from operator import or_

from check_pointed import traces
from check_refinement import cut_sides, membership_types, unions
from check_refinement_algebras import lift, record_on_fibres, small_queries


def fine_support(old_part, types):
    """Fine atoms below the lifted occupant of an old part."""
    return sum(1 << j for j, t in enumerate(types) if t & old_part)


def menu_effects(allowed, capacity, rank, goals):
    """Witnesses supplied by columns in one fibre, up to repetition."""
    if not allowed:
        return set()
    supports = range(1 << rank)
    all_supports = (1 << len(supports)) - 1
    effects = {}
    for column in allowed:
        private = column if column & (column - 1) == 0 else 0
        hit = sum(1 << q for q in supports if column & q)
        cross = sum(1 << q for q in supports if column & q and column & ~q)
        effects[column] = (private, hit, all_supports ^ hit, cross)
    result = set()
    # All three witness conditions are monotone on inserting a legal column.
    for menu in combinations(allowed, min(capacity, len(allowed))):
        private = hit = miss = cross = 0
        for column in menu:
            p, h, m, c = effects[column]
            private |= p
            hit |= h
            miss |= m
            cross |= c
        result.add((private, hit & miss & goals[1], cross & goals[2]))
    return result


def fits_types(atoms, sizes, types):
    """Decide for a multiset of fine-atom types against all coarse atoms."""
    rank = len(types)
    if not rank or rank > sum(sizes):
        return False
    old = unions(atoms)
    if any(size < 1 for size in sizes) or old[-1] != (1 << len(sizes)) - 1:
        raise ValueError("the fibre sizes must describe a surjection onto the coarse sites")
    designated = [fine_support(p, types) for p in range(len(old))]
    if len(set(designated)) != len(designated):
        return False
    old_cuts = cut_sides(set(old), old[-1])
    cut_supports = {designated[p] for p, region in enumerate(old) if region in old_cuts}
    supports = range(1 << rank)
    extra = sum(1 << q for q in supports if q not in designated)
    crossing = sum(1 << q for q in supports if q not in cut_supports)
    goals = ((1 << rank) - 1, extra, crossing)

    column_types = unions(types)
    states = {(0, 0, 0)}
    for signature, capacity in zip(membership_types(atoms, len(sizes)), sizes):
        allowed = [c for c in range(1, 1 << rank) if column_types[c] == signature]
        effects = menu_effects(allowed, capacity, rank, goals)
        states = {(p | new_p, mixed | new_mixed, crossed | new_crossed)
                  for p, mixed, crossed in states
                  for new_p, new_mixed, new_crossed in effects}
        if not states:
            return False
    return goals in states


def predicted_profiles(atoms, sizes):
    """All full type multisets, with fine atom names forgotten."""
    allowed = sorted(set(membership_types(atoms, len(sizes))))
    required = {1 << i for i in range(len(atoms))}
    result = set()
    for rank in range(len(atoms), sum(sizes) + 1):
        for types in combinations_with_replacement(allowed, rank):
            if required.issubset(types) and fits_types(atoms, sizes, types):
                result.add(types)
    return result


def localized_occupants(families, rank):
    """Apply the inside-atom test to every coarse region, including empty ones."""
    whole = (1 << len(families)) - 1
    atoms = (1 << rank) - 1
    touching = unions([reduce(or_, menu) for menu in families])
    occupants = {}
    for region in range(whole + 1):
        inside = atoms ^ touching[whole ^ region]
        if all(column & inside for x, menu in enumerate(families)
               if region & (1 << x) for column in menu):
            occupants[region] = inside
    return occupants


def graph_blocks(families, rank):
    """Project the column graph components. Split fibres give no coarse partition."""
    columns = set().union(*families)
    remaining = (1 << rank) - 1
    assigned = 0
    blocks = set()
    while remaining:
        group = remaining & -remaining
        while True:
            neighbors = reduce(or_, (c for c in columns if c & group), group)
            if neighbors == group:
                break
            group = neighbors
        block = sum(1 << x for x, menu in enumerate(families) if any(c & group for c in menu))
        if assigned & block:
            return None
        assigned |= block
        blocks.add(block)
        remaining &= ~group
    return frozenset(blocks)


def direct_inventories(sizes):
    """Compare local tests with exact unions for every candidate, then index successes."""
    fibres = []
    start = 0
    for size in sizes:
        fibres.append(((1 << size) - 1) << start)
        start += size
    coarse_records = []
    for rows in traces((1 << len(sizes)) - 1):
        old = frozenset(unions(rows))
        cuts = cut_sides(old, (1 << len(sizes)) - 1)
        blocks = frozenset(u for u in cuts if u and not any(v and v != u and v & u == v
                                                            for v in cuts))
        coarse_records.append((old, blocks, {lift(side, fibres) for side in cuts}))
    indexed = {}
    compared = accepted = 0
    for rows in traces((1 << start) - 1):
        saturated, cuts = record_on_fibres(rows, fibres)
        columns = membership_types(rows, start)
        families = [set(c for y, c in enumerate(columns) if fibre & (1 << y)) for fibre in fibres]
        local = localized_occupants(families, len(rows))
        projected = graph_blocks(families, len(rows))
        assert local == saturated  # including the proposed support for every exact occupant
        for old, blocks, expected_cuts in coarse_records:
            assert (projected == blocks) == (cuts == expected_cuts), (rows, sizes, old)
            compared += 1
            if saturated.keys() == old and cuts == expected_cuts:
                indexed.setdefault(old, []).append((len(rows), saturated))
                accepted += 1
    return indexed, compared, accepted


def check_private_columns():
    """Include covers with redundant or repeated rows in the first column test."""
    checked = 0
    for n in range(1, 5):
        for rank in range(1, n + 1):
            for rows in combinations_with_replacement(range(1, 1 << n), rank):
                if reduce(or_, rows) != (1 << n) - 1:
                    continue
                cols = set(membership_types(rows, n))
                private = all(1 << j in cols for j in range(rank))
                assert private == (len(set(unions(rows))) == 1 << rank)
                checked += 1
    return checked


def overlap_profiles(atoms, sizes):
    """Closed formula for P at ab and T at bc, in the coarse row order."""
    p_type = 1 << atoms.index(0b011)
    t_type = 1 << atoms.index(0b110)
    a, b, c = sizes
    return {tuple(sorted((p_type,) * p + (t_type,) * t + (3,) * common))
            for p in range(1, a + 1) for t in range(1, c + 1)
            for common in range(max(0, b - 2) + 1)}


def check_map(sizes):
    actual, compared, accepted = direct_inventories(sizes)
    inventories = queries = 0
    for atoms in traces((1 << len(sizes)) - 1):
        old = unions(atoms)
        matches = actual.get(frozenset(old), [])
        profiles = predicted_profiles(atoms, sizes)
        observed = {tuple(sorted(membership_types([saturated[a] for a in atoms], rank)))
                    for rank, saturated in matches}
        assert profiles == observed, (atoms, sizes, profiles ^ observed)
        if set(atoms) == {0b011, 0b110}:
            assert observed == overlap_profiles(atoms, sizes)
        for names in small_queries(len(atoms)):
            predicted = {tuple(sorted(sum(1 << i for i, p in enumerate(names) if p & t)
                                      for t in types)) for types in profiles}
            found = {tuple(sorted(membership_types([saturated[old[p]] for p in names], rank)))
                     for rank, saturated in matches}
            assert predicted == found, (atoms, sizes, names)
            queries += 1
        inventories += 1
    return inventories, queries, compared, accepted


def fibre_sizes(total):
    """All ordered positive fibre sizes, without renaming coarse sites."""
    for n in range(1, total + 1):
        for cuts in combinations(range(1, total), n - 1):
            endpoints = (0,) + cuts + (total,)
            yield tuple(b - a for a, b in zip(endpoints, endpoints[1:]))


if __name__ == "__main__":
    maps = inventories = queries = compared = accepted = 0
    for total in range(1, 6):
        for sizes in fibre_sizes(total):
            count, named, tested, passed = check_map(sizes)
            maps += 1
            inventories += count
            queries += named
            compared += tested
            accepted += passed
    print(f"All finite type multisets agree for {inventories} inventories on {maps} "
          f"fibre-size vectors through five fine sites, including {queries} named cases.")
    print(f"The inside-atom and graph-block tests match exact unions on all {compared} "
          f"coarse and fine inventory pairs, of which {accepted} agree on the record.")
    print(f"The private-column test agrees with injectivity on {check_private_columns()} "
          f"covers through four sites, allowing redundant and repeated rows.")

    # The same five-site budget permits the common part only when the shared
    # old site b has three places to separate and connect its material rows.
    for sizes, expected in (((1, 3, 1), True), ((2, 1, 2), False), ((2, 2, 1), False)):
        assert fits_types((0b011, 0b110), sizes, (1, 2, 3)) == expected

    # Two distinct common atoms each need a private point above b.
    atoms = (0b011, 0b110)
    types = (1, 1, 2, 3, 3)
    for sizes in ((2, 4, 1), (2, 3, 2), (1, 4, 2)):
        assert fits_types(atoms, sizes, types) == (types in overlap_profiles(atoms, sizes))

    # On a single old site r>1 fine atoms need r private places and one shared one.
    for rank in (2, 3):
        for capacity in (rank, rank + 1):
            assert fits_types((1,), (capacity,), (1,) * rank) == (capacity > rank)
    print("Verified the one-site threshold and the fixed-fibre spectrum for atoms at ab,bc, "
          "including placements with two common atoms.")
