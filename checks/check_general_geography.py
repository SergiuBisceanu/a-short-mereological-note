"""Check the unrestricted allocation theorem independently on finite algebras.

A group records the positive and negative requests accumulated at one site.
The search assigns requests, never atom columns. Its oracle instead enumerates
fine inventories and reads the actual occupancies and complementary cuts.
"""

from functools import lru_cache, reduce
from itertools import combinations_with_replacement
from operator import or_

from check_fixed_geography import fibre_sizes
from check_pointed import traces
from check_refinement import cut_sides, membership_types, unions
from check_refinement_algebras import lift, record_on_fibres


def add_requests(group, positives=(), negative=0):
    """Apply the Boolean compatibility test, keeping only minimal positive parts."""
    excluded, required = group
    excluded |= negative
    needed = {p & ~excluded for p in (*required, *positives)}
    if 0 in needed:
        return None
    minimal = tuple(sorted(p for p in needed if not any(q != p and q & p == q for q in needed)))
    return excluded, minimal


def change_group(fibres, x, positives=(), negative=0):
    """Place requests in one group over x; groups in a fibre are interchangeable."""
    groups = fibres[x]
    for i, group in enumerate(groups):
        if i and group == groups[i - 1]:
            continue
        changed = add_requests(group, positives, negative)
        if changed is not None:
            revised = tuple(sorted(groups[:i] + (changed,) + groups[i + 1:]))
            yield fibres[:x] + (revised,) + fibres[x + 1:]


def allocate(old_regions, images, sizes, paired=True, require_cross=True):
    """Allocate mixed pairs and simultaneous positives with no injectivity tests."""
    whole = images[-1]
    image = set(images)
    outside = [b for b in range(whole + 1) if b not in image]
    requirements = [('mix', b) for b in outside]
    if require_cross:
        requirements += [('cross', b) for b in outside if b < whole ^ b and whole ^ b not in image]

    fibres = []
    for x, size in enumerate(sizes):
        positive = [b for region, b in zip(old_regions, images) if region & (1 << x)]
        missing = reduce(or_, (b for region, b in zip(old_regions, images)
                               if not region & (1 << x)), 0)
        initial = add_requests((0, ()), positive, missing)
        if initial is None:
            return False
        fibres.append((initial,) * size)

    def options(state, kind, b):
        for x in range(len(state)):
            if kind == 'cross':
                yield from change_group(state, x, (b, whole ^ b))
            else:
                for after_miss in change_group(state, x, negative=b):
                    for z in ((x,) if paired else range(len(state))):
                        yield from change_group(after_miss, z, (b,))

    @lru_cache(None)
    def search(state, i):
        if i == len(requirements):
            return True
        kind, b = requirements[i]
        return any(search(option, i + 1) for option in options(state, kind, b))

    return search(tuple(fibres), 0)


def embeddings(old_rank, fine_rank):
    """All bounded join embeddings up to permutation of the fine atoms."""
    for types in combinations_with_replacement(range(1, 1 << old_rank), fine_rank):
        images_of_atoms = [sum(1 << j for j, t in enumerate(types) if t & (1 << i))
                           for i in range(old_rank)]
        images = unions(images_of_atoms)
        if len(set(images)) == len(images):
            yield types, images


def check_map(sizes, rank_limit):
    total = sum(sizes)
    fibres = []
    offset = 0
    for size in sizes:
        fibres.append(((1 << size) - 1) << offset)
        offset += size

    # No witness allocations in the oracle. Read complete labelled records
    # directly from all atom rows, remembering the lifts of every old part.
    records = {}
    for rows in traces((1 << total) - 1):
        if len(rows) > rank_limit:
            continue
        saturated, cuts = record_on_fibres(rows, fibres)
        regions = frozenset(saturated)
        coarse_cuts = cut_sides(regions, (1 << len(sizes)) - 1)
        if cuts == {lift(side, fibres) for side in coarse_cuts}:
            records.setdefault(regions, []).append((len(rows), saturated))

    tested = fitted = 0
    for atoms in traces((1 << len(sizes)) - 1):
        old = unions(atoms)
        observed = {tuple(sorted(membership_types([occupants[a] for a in atoms], rank)))
                    for rank, occupants in records.get(frozenset(old), [])}
        for rank in range(len(atoms), rank_limit + 1):
            for types, images in embeddings(len(atoms), rank):
                result = allocate(old, images, sizes)
                assert result == (types in observed), (atoms, sizes, types)
                tested += 1
                fitted += int(result)
    return tested, fitted


def check_local_compatibility():
    # The binary test is p ≰ join(negatives). The all-fusions test asks for
    # a nonzero h below p disjoint from every negative part. Check these by
    # separate calculations for every signed request family on three atoms.
    regions = range(8)
    tested = 0
    for absent in range(1 << len(regions)):
        negatives = [n for n in regions if absent & (1 << n)]
        excluded = reduce(or_, negatives, 0)
        possible = {p for p in regions if any(h & p == h and
                    all(not h & n for n in negatives) for h in range(1, 8))}
        for present in range(1 << len(regions)):
            positives = [p for p in regions if present & (1 << p)]
            binary = add_requests((0, ()), positives, excluded) is not None
            assert binary == all(p in possible for p in positives)
            tested += 1
    return tested


if __name__ == '__main__':
    tested = fitted = 0
    projections = [sizes for total in range(1, 6) for sizes in fibre_sizes(total)]
    for sizes in projections:
        seen, allowed = check_map(sizes, 4)
        tested += seen
        fitted += allowed

    # If two private places exhaust one fibre, a new cut separates them.
    assert allocate([0, 1], [0, 3], (2,), require_cross=False)
    assert not allocate([0, 1], [0, 3], (2,))
    # Two distinct singleton fibres could supply separate positive and negative
    # requests, but no nonold part can ever partly fill either singleton.
    assert allocate([0, 7], [0, 3], (1, 1, 1), paired=False)
    assert not allocate([0, 7], [0, 3], (1, 1, 1))
    print(f"Signed witness allocations match exact locations and cuts for {tested} anchored "
          f"join embeddings on {len(projections)} projections through five sites, with at most "
          f"four fine atoms ({fitted} realizable).")
    print(f"Compared both fusion laws on {check_local_compatibility()} local sign families; "
          "relaxing either the shared fibre or the simultaneous cut witness gives a false positive.")
