"""Check exact-location predictions and overlapping covers on 1–5 sites.

Site names are fixed. Each inventory includes the formal empty entry. All
occupancy and cut answers below come directly from the unions of its atoms.
"""

from collections import Counter, defaultdict
from math import prod

from itertools import combinations, product


def subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        for group in combinations(items, size):
            yield frozenset(group)


def models(sites):
    regions = [region for region in subsets(sites) if region]
    for size in range(1, len(sites) + 1):
        for atoms in combinations(regions, size):
            unions = {frozenset().union(*group) for group in subsets(atoms)}
            if sites in unions and len(unions) == 2 ** size:
                yield atoms


def records_on(sites):
    """Group inventories by every answer to a complementary pair of regions."""
    records = defaultdict(list)
    for atoms in models(sites):
        inventory = frozenset(frozenset().union(*family) for family in subsets(atoms))
        record = frozenset(region for region in inventory if sites - region in inventory)
        records[record].append(inventory)
    return records


def omission_answers(sites, inventory):
    """Can any nonzero part fit entirely outside the omitted site?"""
    return {s: any(s not in part for part in inventory if part) for s in sites}


def cut_blocks(record):
    return [r for r in record if r and not any(s and s < r for s in record)]


def check_omission_queries(sites, records):
    """Count compatible inventories for every choice of queried sites and every observed answer."""
    observations = 0
    for record, inventories in records.items():
        blocks = cut_blocks(record)
        cuts_suffice = all(len(block) <= 2 for block in blocks)
        no_sites = []
        for inventory in inventories:
            answers = omission_answers(sites, inventory)
            no_sites.append(frozenset(s for s, yes in answers.items() if not yes))
        for queried in subsets(sites):
            # At fixed queried sites the observed no's determine the entire transcript.
            compatible = Counter(queried & negatives for negatives in no_sites)
            observations += len(compatible)
            for negatives, count in compatible.items():
                if len(blocks) > 1 or len(sites) <= 2:
                    unique = cuts_suffice
                elif len(sites) == 3:
                    unique = len(queried) >= 2
                elif negatives == queried:
                    unique = len(sites - queried) <= 1
                else:
                    unique = len(sites - negatives) == 2
                assert (count == 1) == unique, (record, queried, negatives, count)
    return observations


def check_disjoint_cuts(record, inventory, atoms):
    """Compare the cut record with atom disjointness and preservation of meets."""
    extent = {support: frozenset().union(*support) for support in subsets(atoms)}
    assert set(extent.values()) == inventory
    every_part_visible = record == inventory
    disjoint_atom_locations = all(a.isdisjoint(b) for a, b in combinations(atoms, 2))

    # A material meet retains the atoms common to the two supports. Its
    # location can thus be computed before intersecting the spatial regions.
    preserves_meets = all(
        extent[left & right] == left_extent & right_extent
        for left, left_extent in extent.items()
        for right, right_extent in extent.items()
    )
    assert every_part_visible == disjoint_atom_locations == preserves_meets
    return disjoint_atom_locations


def check_overlapping_covers(sites, inventory, atoms):
    """Return the exhibition budget and the least cost of exhibiting each proper part."""
    proper = set(inventory) - {frozenset(), sites}
    partners = defaultdict(set)
    sides_by_overlap = [set() for _ in range(len(sites) + 1)]
    for region in proper:
        for other in proper:
            if region | other == sites:
                partners[region].add(other)
                sides_by_overlap[len(region & other)].add(region)
    assert set(partners) == proper
    first_appearance = {}
    for region, companions in partners.items():
        complement = frozenset().union(*(a for a in atoms if not a <= region))
        least = {t for t in companions if all(t <= u for u in companions)}
        assert least == {complement}
        first_appearance[region] = min(len(region & t) for t in companions)
        assert first_appearance[region] == len(region & complement)
        cheapest = {t for t in companions if len(region & t) == first_appearance[region]}
        assert cheapest == {complement}
    seen = set()
    for budget, new_sides in enumerate(sides_by_overlap):
        seen.update(new_sides)
        assert seen == {r for r, cost in first_appearance.items() if cost <= budget}
        if seen == proper:
            return budget, first_appearance
    raise AssertionError('The unrestricted covers failed to exhibit a proper part')


def check_regions(sites, records):
    regions = frozenset(subsets(sites))
    for record, inventories in records.items():
        # The intersection and union look directly at every compatible inventory.
        forced = frozenset.intersection(*inventories)
        possible = frozenset.union(*inventories)
        blocks = cut_blocks(record)
        assert forced == record
        assert (len(inventories) == 1) == all(len(block) <= 2 for block in blocks)
        observed_counts = defaultdict(set)
        repair_budgets = []
        separated_inventories = []
        minimum_overlap = {}
        for inventory in inventories:
            atoms = [p for p in inventory if p and not any(q and q < p for q in inventory)]
            omitted = omission_answers(sites, inventory)
            assert {s for s, yes in omitted.items() if not yes} == frozenset.intersection(*atoms)
            if check_disjoint_cuts(record, inventory, atoms):
                separated_inventories.append(inventory)
            budget, first_appearance = check_overlapping_covers(sites, inventory, atoms)
            repair_budgets.append(budget)
            for part, cost in first_appearance.items():
                separated_from_complement = all(
                    inside.isdisjoint(outside)
                    for inside in atoms if inside <= part
                    for outside in atoms if not outside <= part
                )
                assert separated_from_complement == (cost == 0) == (part in record)
                minimum_overlap[part] = min(cost, minimum_overlap.get(part, cost))
            for part in inventory:
                observed_counts[part].add(sum(atom <= part for atom in atoms))
        assert separated_inventories == [record]
        assert (len(separated_inventories) == len(inventories)) == all(
            len(block) <= 2 for block in blocks
        )
        assert max(repair_budgets) == sum(max(0, len(b) - 2) for b in blocks)
        assert set(minimum_overlap) == possible - {frozenset(), sites}
        for region in regions:
            sections = [region & block for block in blocks]
            whole_blocks = all(not s or s == b for s, b in zip(sections, blocks))
            singleton_slice = any(len(s) == 1 and s != b for s, b in zip(sections, blocks))
            assert (region in forced) == whole_blocks, (sites, record, region)
            assert (region not in possible) == singleton_slice, (sites, record, region)
            touched = sum(bool(s) for s in sections)
            nonsingle = sum(len(s) >= 2 for s in sections)
            predicted = set() if singleton_slice else set(range(touched, len(region) - nonsingle + 1))
            assert observed_counts[region] == predicted, (sites, record, region)
            if region in minimum_overlap:
                partial_blocks = sum(bool(s) and s != b for s, b in zip(sections, blocks))
                assert minimum_overlap[region] == partial_blocks, (sites, record, region)
        assert len(forced) == 2 ** len(blocks)
        assert len(possible) == prod(
            2 if len(b) == 1 else 2 ** len(b) - len(b) for b in blocks
        )


def check_two_partial_blocks():
    """Six sites first allow an occupant to take only part of two different blocks."""
    left, right = frozenset('abc'), frozenset('def')
    sites = left | right
    record = frozenset((frozenset(), left, right, sites))
    local = [records_on(block)[frozenset((frozenset(), block))] for block in (left, right)]
    inventories = [frozenset(a | b for a in first for b in second)
                   for first, second in product(*local)]
    assert len(set(inventories)) == 16
    check_regions(sites, {record: inventories})


def check_two_questions(sites, records):
    """Read off both answers from each of the four one-block inventories."""
    inventories = records[frozenset((frozenset(), sites))]
    ab = frozenset(('a', 'b'))
    bc = frozenset(('b', 'c'))
    observed = {}
    for inventory in inventories:
        proper = [part for part in inventory if part and part != sites]
        if not proper:
            description = 'simple'
        else:
            assert len(proper) == 2
            common = frozenset.intersection(*proper)
            assert len(common) == 1
            description = next(iter(common))
        answers = omission_answers(sites, inventory)
        observed[description] = answers['c'], answers['a']
        assert observed[description] == (ab in inventory, bc in inventory)
    expected = {
        'simple': (False, False),
        'a': (True, False),
        'b': (True, True),
        'c': (False, True),
    }
    assert observed == expected
    # One yes/no question has at most two outcomes. These two realize all four.
    assert 2 < len(inventories) == len(set(observed.values())) == 4
    print('Two anonymous pair tests on three sites:', expected)


def check_same_omissions(sites, records):
    """Two or three atoms can give identical cut records and all four omission bits."""
    one_block = records[frozenset((frozenset(), sites))]
    answers = {'a': True, 'b': False, 'c': True, 'd': True}
    compatible = [inventory for inventory in one_block
                  if omission_answers(sites, inventory) == answers]
    # A k-atom inventory has exactly 2**k extents, including the empty one.
    assert Counter(map(len, compatible)) == {4: 3, 8: 1}
    for atom_names in [('ab', 'bcd'), ('ab', 'bc', 'bd')]:
        atoms = tuple(map(frozenset, atom_names))
        inventory = frozenset(frozenset().union(*family) for family in subsets(atoms))
        assert len(inventory) == 2 ** len(atoms)
        assert inventory in compatible


if __name__ == '__main__':
    total_inventories = total_records = total_predictions = 0
    total_omission_records = 0
    for n in range(1, 6):
        sites = frozenset('abcde'[:n])
        records = records_on(sites)
        check_regions(sites, records)
        total_omission_records += check_omission_queries(sites, records)
        if n == 3:
            check_two_questions(sites, records)
        if n == 4:
            check_same_omissions(sites, records)
        inventory_count = sum(map(len, records.values()))
        predictions = len(records) * 2 ** n
        print(f'{n} sites: {inventory_count} inventories, {len(records)} cut records, '
              f'{predictions} region classifications and atom-count spectra')
        total_inventories += inventory_count
        total_records += len(records)
        total_predictions += predictions
    check_two_partial_blocks()
    print(f'Total: {total_inventories} inventories, {total_records} cut records, '
          f'{total_predictions} region classifications and atom-count spectra')
    print(f'Unique identification checked for all {total_omission_records} observed combinations '
          'of cut record, queried sites, and omission answers.')
    print('Anonymous omission tests recover the sites common to all atoms in every inventory. '
          'The four-site example has the same answers with two and with three atoms.')
    print(f'Full visibility by disjoint cuts, disjoint atom locations and preservation '
          f'of meets are equivalent in all {total_inventories} inventories.')
    print(f'Least covering partners and minimum overlap verified in all {total_inventories} '
          f'inventories; sharp universal repair budgets verified for all {total_records} records.')
    print('Per-region minimum overlap and the separation criterion verified for every record, '
          'including the 16 inventories on two three-site blocks.')
