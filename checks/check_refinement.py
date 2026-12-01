"""Verify local Arbitrary Partition and the finite refinement constructions.

Site sets and material supports use separate bit masks. Subsets of sites are
occupied exactly when they occur as unions of the supplied atom locations.
"""

from itertools import combinations, product

from check_pointed import submasks, traces


def unions(regions):
    """Entry I is the union of the regions with indices in the bit mask I."""
    result = [0]
    for region in regions:
        result.extend([prior | region for prior in result])
    return result


def private_sites(atoms):
    choices = []
    for i, atom in enumerate(atoms):
        private = atom
        for other in atoms[:i] + atoms[i + 1:]:
            private &= ~other
        choices.append(tuple(x for x in range(private.bit_length()) if private & (1 << x)))
    return choices


def cut_sides(occupied, whole):
    return {side for side in occupied if whole ^ side in occupied}


def check_local_partition(atoms, extents):
    occupied = set(extents)
    whole = extents[-1]
    cuts = cut_sides(occupied, whole)
    blocks = [r for r in cuts if r and not any(s in cuts for s in submasks(r) if s != r)]
    singles = sum(block for block in blocks if block & (block - 1) == 0)
    for side in range(whole + 1):
        crossing = any(atom & side and atom & (whole ^ side) for atom in atoms)
        assert crossing == (side not in cuts), (atoms, side)
    for region in occupied:
        all_subregions_occupied = all(part in occupied for part in submasks(region))
        assert all_subregions_occupied == (region & ~singles == 0), (atoms, region)


def check_lift(old, fibres, atoms, boolean_embedding):
    """Compare every saturated query and every fine cut with the old record."""
    lift = unions(fibres)
    fine = unions(atoms)
    occupants = {extent: support for support, extent in enumerate(fine)}
    assert len(occupants) == len(fine) and fine[-1] == lift[-1]
    assert {r for r, lifted in enumerate(lift) if lifted in occupants} == set(old)
    old_cuts = cut_sides(set(old), old[-1])
    assert cut_sides(occupants, fine[-1]) == {lift[r] for r in old_cuts}

    named = [occupants[lift[r]] for r in old]
    for i, a in enumerate(named):
        for j, b in enumerate(named):
            assert named[i | j] == a | b
            assert (i & j == i) == (a & b == a)
            if boolean_embedding:
                assert named[i & j] == a & b
    return named


def joint_intersections(*columns):
    """All joint meets of nonempty reports, including the report of the whole."""
    # Families giving the same tuple behave identically under every further
    # intersection. Start at the whole, then include or omit each report.
    states = {tuple(column[-1] for column in columns)}
    for row in zip(*(column[1:] for column in columns)):
        states |= {tuple(a & b for a, b in zip(state, row)) for state in states}
    return states


def membership_types(parts, point_count):
    """One membership mask per site, or per material atom in named supports."""
    return [sum(1 << i for i, member in enumerate(parts) if member & (1 << x))
            for x in range(point_count)]


def check_boolean_types(atoms, old):
    """Realize every claimed type set and both overlap endpoints on three layers."""
    n = old[-1].bit_length()
    fibres = [(1 << x) | (1 << (x + n)) | (1 << (x + 2 * n)) for x in range(n)]
    lower_atoms = [a | (a << (layer * n)) for a in atoms for layer in (1, 2)]
    lower = check_lift(old, fibres, lower_atoms, boolean_embedding=True)
    singleton = {1 << i for i in range(len(atoms))}
    coarse_sites = membership_types(atoms, n)
    lower_parts = [lower[1 << i] for i in range(len(atoms))]
    assert set(membership_types(lower_parts, len(lower_atoms))) == singleton

    optional = sorted(set(coarse_sites) - singleton)
    for selected in range(1 << len(optional)):
        kept = singleton | {t for i, t in enumerate(optional) if selected & (1 << i)}
        active = sum(1 << x for x, t in enumerate(coarse_sites) if t in kept)
        # A site with an active signature gets its own atom on layers 1 and 2.
        # Elsewhere the original coarse rows cover all three layers.
        rows = [a | ((a & ~active) << n) | (a << (2 * n)) for a in atoms]
        rows += [(1 << (x + n)) | (1 << (x + 2 * n)) for x in range(n) if active & (1 << x)]
        named = check_lift(old, fibres, rows, boolean_embedding=False)
        named_atoms = [named[1 << i] for i in range(len(atoms))]
        assert set(membership_types(named_atoms, len(rows))) == kept

    # All site signatures are active in the last iteration.
    upper = named

    for support, place, lo, hi in joint_intersections(range(len(old)), old, lower, upper):
        has_occupied_subregion = any(r and r & place == r for r in old)
        assert bool(lo) == bool(support) == has_occupied_subregion
        assert bool(hi) == bool(place)


def check_private_lift(atoms, old, pivots, ranks):
    """Replace pivot i by the nonzero elements of a rank-r_i Boolean algebra."""
    n = old[-1].bit_length()
    pivot_owner = {site: i for i, site in enumerate(pivots)}
    fibres = []
    fine_atoms = [[] for _ in atoms]
    offset = 0
    for x in range(n):
        if x not in pivot_owner:
            fibres.append(1 << offset)
            offset += 1
            continue
        i = pivot_owner[x]
        # A fine site for d>0 belongs to row j exactly when atom j is in d.
        labels = range(1, 1 << ranks[i])
        fibre = [1 << (offset + d - 1) for d in labels]
        fibres.append(sum(fibre))
        fine_atoms[i] = [sum(bit for d, bit in zip(labels, fibre) if d & (1 << j))
                         for j in range(ranks[i])]
        offset += len(fibre)

    for i, atom in enumerate(atoms):
        unchanged = sum(fibres[x] for x in range(n) if x != pivots[i] and atom & (1 << x))
        fine_atoms[i] = [row | unchanged for row in fine_atoms[i]]
    rows = [row for group in fine_atoms for row in group]
    named = check_lift(old, fibres, rows, boolean_embedding=True)
    first = 0
    for i, rank in enumerate(ranks):
        assert named[1 << i] == ((1 << rank) - 1) << first
        first += rank


def check_arbitrary_refinements(max_sites):
    """Check all inventories and all coarsenings, up to names of coarse sites."""
    checked = 0
    coarse_by_size = {}
    for n in range(1, max_sites + 1):
        models = traces((1 << n) - 1)
        regions = [unions(atoms) for atoms in models]
        coarse_by_size[n] = {frozenset(old): old for old in regions}
        # A site partition is an irredundant cover with pairwise disjoint members.
        for fibres in models:
            if any(a & b for a, b in combinations(fibres, 2)):
                continue
            lift = unions(fibres)
            for fine in regions:
                occupants = {r: i for i, r in enumerate(fine)}
                saturated = frozenset(i for i, r in enumerate(lift) if r in occupants)
                old = coarse_by_size[len(fibres)].get(saturated)
                if old is None:
                    continue
                named = [occupants[lift[r]] for r in old]
                rank = (len(old) - 1).bit_length()
                old_atoms = [old[1 << i] for i in range(rank)]
                named_atoms = [named[1 << i] for i in range(rank)]
                available = set(membership_types(old_atoms, len(fibres)))
                realized = set(membership_types(named_atoms, (len(fine) - 1).bit_length()))
                assert {1 << i for i in range(rank)} <= realized <= available
                for support, place, common in joint_intersections(range(len(old)), old, named):
                    assert not support or common
                    assert not common or place
                checked += 1
    return checked


if __name__ == "__main__":
    inventories = private_lifts = 0
    for n in range(1, 6):
        for atoms in traces((1 << n) - 1):
            old = unions(atoms)
            check_local_partition(atoms, old)
            check_boolean_types(atoms, old)
            for pivots in product(*private_sites(atoms)):
                check_private_lift(atoms, old, pivots, (2,) * len(atoms))
                private_lifts += 1
            inventories += 1
    assert inventories == 522
    print(f"Every cut, local Arbitrary Partition, all Boolean type sets, and both overlap endpoints "
          f"verified in all {inventories} inventories on one through five sites.")
    print(f"Verified all {private_lifts} choices of private pivots with rank-two fibres.")

    # Two shared sites and one unrefined private site, with different fibre ranks.
    sample = (0b000111, 0b011100, 0b110000)
    check_private_lift(sample, unions(sample), (0, 3, 5), (3, 1, 2))
    print("Verified a mixed-rank private refinement including a rank-three fibre.")
    count = check_arbitrary_refinements(5)
    print(f"Checked the common-part bounds in all {count} saturated-record-preserving "
          f"coarsenings of inventories with at most five fine sites.")
