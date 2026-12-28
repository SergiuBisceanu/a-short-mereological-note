"""Verify the topological one-side theorem on all spaces with 1–5 named points.

A finite topology is specified by the specialization preorder. A set of points
and a set of material atoms are represented by separate bit masks. The observed
spectra are computed from exact unions, without using the component bounds.
We compare exact atom counts. Fusing atoms within either material side realizes
the smaller partition counts without changing its extent or the shared trace.
Compare failure of the specified cut alone with failure of every nontrivial cut.
"""

from collections import Counter, defaultdict
from functools import lru_cache, reduce
from itertools import combinations, product
from operator import or_

from check_pointed import components, submasks
from check_queries import size
from check_refinement import cut_sides, unions


def finite_topologies(n):
    """Enumerate reflexive transitive relations, including non-T0 topologies."""
    pairs = tuple(combinations(range(n), 2))
    for directions in product(range(4), repeat=len(pairs)):
        upsets = [1 << x for x in range(n)]
        for (x, y), direction in zip(pairs, directions):
            if direction & 1:
                upsets[x] |= 1 << y
            if direction & 2:
                upsets[y] |= 1 << x
        # If y is in the least neighbourhood of x, its own must be inside it.
        if all(not (upsets[y] & ~up) for up in upsets
               for y in range(n) if up & (1 << y)):
            yield upsets


@lru_cache(None)
def observed_spectra(clopens):
    """Enumerate all injective fusion-by-union inventories on these clopens."""
    whole = clopens[-1]
    by_region = defaultdict(set)
    by_trace = defaultdict(set)
    one_cut = defaultdict(set)
    inventories = failures_only = 0
    for rank in range(1, len(clopens).bit_length()):
        # A rank-r inventory needs 2**r distinct clopen locations.
        for atoms in combinations(clopens[1:], rank):
            if reduce(or_, atoms, 0) != whole:
                continue
            extents = unions(atoms)
            occupied = set(extents)
            if len(occupied) != 1 << rank:
                continue
            inventories += 1
            all_fail = cut_sides(occupied, whole) == {0, whole}
            failures_only += int(all_fail)
            full_support = len(extents) - 1
            for support in range(1, full_support):
                region = extents[support]
                if (whole ^ region) in occupied:
                    continue
                trace = region & extents[full_support ^ support]
                atom_counts = (size(support), rank - size(support))
                one_cut[region, trace].add(atom_counts)
                if all_fail:
                    by_region[region].add(atom_counts)
                    by_trace[region, trace].add(atom_counts)
    assert one_cut == by_trace, clopens
    return inventories, failures_only, by_region, by_trace


def rectangle(inside, outside):
    return {(i, j) for i in range(1, inside + 1) for j in range(1, outside + 1)}


def check_space(upsets):
    n = len(upsets)
    whole = (1 << n) - 1
    opens = {r for r in range(whole + 1)
             if all(not (up & ~r) for x, up in enumerate(upsets) if r & (1 << x))}
    clopens = tuple(sorted(r for r in opens if whole ^ r in opens))
    inventories, failures_only, by_region, by_trace = observed_spectra(clopens)
    counts = Counter(spaces=1, inventories=inventories, failures_only=failures_only,
                     nondiscrete=int(len(opens) < 1 << n))

    # Intersecting least neighbourhoods join their points through a common
    # upper bound. These chains are the components of the finite space.
    blocks = components(upsets)
    component_count = {r: sum(bool(block & r) for block in blocks) for r in clopens}
    for region in clopens[1:-1]:
        outside = component_count[whole ^ region]
        actual = by_region.get(region, set())
        assert actual == rectangle(component_count[region] - 1, outside), (upsets, region)
        forced_simple = bool(actual) and all(i == 1 for i, _ in actual)
        assert forced_simple == (component_count[region] == 2), (upsets, region)
        counts["regions"] += 1

        # Include the empty, full, and nonclopen choices as impossible traces.
        for trace in (0, *submasks(region)):
            expected = set()
            if trace in component_count and trace not in (0, region):
                expected = rectangle(component_count[region ^ trace], outside)
            assert by_trace.get((region, trace), set()) == expected, (upsets, region, trace)
            counts["traces"] += 1
    return counts


if __name__ == "__main__":
    total = Counter()
    for n, expected_spaces in enumerate((1, 4, 29, 355, 6942), 1):
        counts = Counter()
        for upsets in finite_topologies(n):
            counts.update(check_space(upsets))
        assert counts["spaces"] == expected_spaces
        total.update(counts)
    print(f"Clopen spectrum: {total['spaces']} labelled spaces through five points "
          f"({total['nondiscrete']} nondiscrete), {total['inventories']} inventories, "
          f"{total['regions']} regions, {total['traces']} region/overlap tests.")

    # Four isolated points plus a connected two-point space. Both examples
    # allow two inside and two outside atoms despite having a nondiscrete topology.
    for least_neighbourhoods in ([3, 2, 4, 8, 16, 32], [3, 3, 4, 8, 16, 32]):
        counts = check_space(least_neighbourhoods)
        assert counts["regions"] == 30 and counts["failures_only"] == 241
    print("Both six-point examples with five components passed.")
