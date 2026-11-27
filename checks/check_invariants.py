"""Exhaustive checks on labelled finite T0 spaces with one to four sites.

An order is stored as the principal open above each site. Families of facets
and all observed regions use ordinary sets. The standard library suffices.
"""

from collections import Counter
from itertools import combinations, product


def subsets(items):
    items = tuple(items)
    for k in range(len(items) + 1):
        for choice in combinations(items, k):
            yield frozenset(choice)


def union(family):
    return frozenset().union(*family)


def orders(n):
    pairs = list(combinations(range(n), 2))
    for directions in product((0, 1, -1), repeat=len(pairs)):
        up = [{x} for x in range(n)]
        for (x, y), direction in zip(pairs, directions):
            if direction == 1:
                up[x].add(y)
            elif direction == -1:
                up[y].add(x)
        if all(up[y] <= up[x] for x in range(n) for y in up[x]):
            yield tuple(map(frozenset, up))


def components(sites, facets):
    unseen = set(sites)
    while unseen:
        reached = {next(iter(unseen))}
        while True:
            larger = union(f for f in facets if f & reached)
            if larger == reached:
                break
            reached = larger
        unseen.difference_update(reached)
        yield frozenset(reached)


class ProfileSpace:
    def __init__(self, up):
        self.up = up
        self.sites = frozenset(range(len(up)))
        regions = list(subsets(self.sites))
        opens = {a for a in regions if all(up[x] <= a for x in a)}
        self.clopens = {a for a in opens if self.sites - a in opens}
        neg = {a: union(v for v in opens if not v & a) for a in opens}
        self.stable = {a for a in opens if neg[neg[a]] == a}

        # Enumerate the complex directly by existence of a common extension.
        self.faces = {a for a in regions if any(
            all(m in up[x] for x in a) for m in self.sites)}
        self.facets = {f for f in self.faces if not any(f < g for g in self.faces)}
        self.stars = {x: frozenset(f for f in self.facets if x in f)
                      for x in self.sites}
        blocks = tuple(components(self.sites, self.facets))

        facet_sets = list(subsets(self.facets))
        left = {a: union(self.stars[x] for x in a) for a in regions}
        right = {j: self.decode(j) for j in facet_sets}
        for a in regions:
            for j in facet_sets:
                assert (left[a] <= j) == (a <= right[j])
        assert all(left[right[j]] == j for j in facet_sets)
        assert {right[j] for j in facet_sets} == self.stable
        assert all(right[left[u]] == neg[neg[u]] for u in opens)
        assert self.clopens == {union(chosen) for chosen in subsets(blocks)}

        # Identify the Boolean inclusion itself: q^{-1} takes each choice
        # of components to all facets lying in those components.
        for chosen in subsets(blocks):
            region = union(chosen)
            preimage = frozenset(f for f in self.facets if f <= region)
            assert left[region] == preimage and right[preimage] == region

        proper = self.stable - {self.sites}
        coatoms = {a for a in proper if not any(a < b for b in proper)}
        recovered_facets = {self.sites - truth for truth in coatoms}
        assert recovered_facets == self.facets
        recovered_faces = {face for facet in recovered_facets for face in subsets(facet)}
        assert recovered_faces == self.faces
        for j in facet_sets:
            coherent = all(not (j & self.stars[x]) or self.stars[x] <= j
                           for x in self.sites)
            assert (right[j] in self.clopens) == coherent
        self.pair_checks = len(regions) * len(facet_sets)

    def decode(self, chosen_facets):
        return frozenset(x for x in self.sites if self.stars[x] <= chosen_facets)


def inventories(space):
    # Choose all possible nonempty atom extents. Injectivity of the union map
    # forces at most n atoms, since 2^k distinct unions must fit on n sites.
    for k in range(1, len(space.sites) + 1):
        for atoms in combinations(space.clopens - {frozenset()}, k):
            if union(atoms) != space.sites:
                continue
            extents = {union(chosen) for chosen in subsets(atoms)}
            if len(extents) == 2 ** k:
                yield atoms, extents


def check_incidence(space, atoms, extents):
    n = len(space.sites)
    incidence = ProfileSpace(space.up + tuple(
        atom | {n + i} for i, atom in enumerate(atoms)))
    base = space.sites
    facet_traces = [f & base for f in incidence.facets]
    assert Counter(facet_traces) == Counter(space.facets)
    assert {f & base for f in incidence.faces} == space.faces
    assert Counter(u & base for u in incidence.stable) == Counter(space.stable)
    visible = {e for e in extents if base - e in extents}
    assert Counter(u & base for u in incidence.clopens) == Counter(visible)
    assert visible <= space.clopens

    # Recover each marked atom using only incidence-facet membership and
    # restriction of facets to the original sites.
    recovered = []
    for i in range(len(atoms)):
        facets = {f & base for f in incidence.facets if n + i in f}
        recovered.append(space.decode(facets))
    assert tuple(recovered) == atoms
    assert {union(chosen) for chosen in subsets(recovered)} == extents
    return incidence


def check_observations(space, incidence, atoms, extents):
    """Recover material parts from the marked diagonal and from anonymous bits."""
    base = space.sites
    atom_region = dict(enumerate(atoms, start=len(base)))
    counts = Counter()

    # The pair is in the closure of the diagonal if its least open rectangle
    # meets the diagonal. Compare this topological test with the three kinds
    # of incidence, including all ordered pairs and the diagonal itself.
    for v in incidence.sites:
        for w in incidence.sites:
            diagonal = bool(incidence.up[v] & incidence.up[w])
            if v in base and w in base:
                expected = bool(space.up[v] & space.up[w])
            elif v in atom_region and w in atom_region:
                expected = bool(atom_region[v] & atom_region[w])
            else:
                site, atom = (v, w) if v in base else (w, v)
                expected = site in atom_region[atom]
            assert diagonal == expected
            counts["diagonal entries"] += 1

    # Obtain lifts from the separately enumerated regular opens. No atom
    # locations enter either the choice of a lift or the positive bit.
    lift = {u & base: u for u in incidence.stable}
    assert len(lift) == len(incidence.stable) and set(lift) == space.stable
    positive = set()
    for region in space.clopens:
        material = lift[region] - base
        assert material == {a for a, e in atom_region.items() if e <= region}
        if material:
            positive.add(region)
        remainder = base - region
        gap = incidence.sites - (lift[region] | lift[remainder])
        crossing = {a for a, e in atom_region.items() if e & region and e & remainder}
        assert gap == crossing
        assert (not gap) == (region in extents and remainder in extents)
        counts["eligible regions"] += 1
    minimal = {u for u in positive if not any(v < u for v in positive)}
    assert minimal == set(atoms)
    assert {union(parts) for parts in subsets(minimal)} == extents
    counts["bit reconstructions"] = 1
    return counts


def check_three_sites():
    sites = frozenset(range(3))
    tests = ProfileSpace((frozenset({0, 1}), frozenset({1}), frozenset({1, 2})))
    discrete = ProfileSpace(tuple(frozenset({s}) for s in sites))
    assert (len(tests.clopens), len(tests.stable)) == (2, 2)
    assert tests.facets == {sites}
    assert (len(discrete.clopens), len(discrete.stable)) == (8, 8)
    assert discrete.facets == {frozenset({s}) for s in sites}
    a, b, c = range(3)
    w = p = 3
    t = 4
    for atoms, expected, expected_facets in [
        ((sites,), (4, 3, 0), ({a, w}, {b, w}, {c, w})),
        ((frozenset({a, b}), frozenset({b, c})), (5, 5, 1),
         ({a, p}, {b, p, t}, {c, t})),
    ]:
        model = check_incidence(discrete, atoms, {union(a) for a in subsets(atoms)})
        assert (len(model.clopens), len(model.stable)) == (2, 8)
        by_size = Counter(map(len, model.faces))
        assert tuple(by_size[k] for k in (1, 2, 3)) == expected
        # The three coatom choices 011, 101 and 110 omit a, b and c.
        # Determine their truth sets from regular opens before consulting the diagram.
        truth_by_choice = {u & sites: u for u in model.stable}
        for omitted, facet in enumerate(expected_facets):
            choice = sites - {omitted}
            truth = truth_by_choice[choice]
            assert model.decode({f for f in model.facets if f & choice}) == truth
            assert model.sites - truth == facet
            assert truth not in model.clopens


def check_missing_coatom():
    """Change one order relation and compare every stable truth set by its named maxima."""
    for k in range(2, 7):
        maxima = frozenset(range(k))
        z, x = k, k + 1
        # The profile z keeps the space connected whichever relation x loses.
        common_upsets = tuple(frozenset({m}) for m in range(k)) + (maxima | {z},)
        original = ProfileSpace(common_upsets + (maxima | {x},))
        original_truth = {u & maxima: u for u in original.stable}
        assert set(original_truth) == set(subsets(maxima))
        assert original.clopens == {frozenset(), original.sites}
        for omitted in maxima:
            coatom = maxima - {omitted}
            changed = ProfileSpace(common_upsets + (coatom | {x},))
            changed_truth = {u & maxima: u for u in changed.stable}
            assert changed_truth.keys() == original_truth.keys()
            assert changed.clopens == original.clopens
            for choice, truth in original_truth.items():
                expected = truth | {x} if choice == coatom else truth
                assert changed_truth[choice] == expected
            assert x not in original_truth[coatom]
            assert changed.faces < original.faces


if __name__ == "__main__":
    totals = Counter()
    for n in range(1, 5):
        counts = Counter()
        for up in orders(n):
            space = ProfileSpace(up)
            counts["T0 spaces"] += 1
            counts["adjunction pairs"] += space.pair_checks
            for atoms, extents in inventories(space):
                incidence = check_incidence(space, atoms, extents)
                counts["inventories"] += 1
                counts["adjunction pairs"] += incidence.pair_checks
                counts.update(check_observations(space, incidence, atoms, extents))
        assert counts["T0 spaces"] == (1, 3, 19, 219)[n - 1]
        print(f"{n} sites: {dict(counts)}")
        totals.update(counts)
    check_three_sites()
    check_missing_coatom()
    print(f"Total: {dict(totals)}. All three coatom rows passed in both three-site examples.")
    print("Omitting a coatom can change the complex: all choices checked for 2–6 facets.")
