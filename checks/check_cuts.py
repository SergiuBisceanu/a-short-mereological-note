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


def exact_deletions_identify_block(block, queried, positives):
    size = len(block)
    questions = len(block & queried)
    yes = len(block & positives)
    if size <= 2:
        return True
    if size == 3:
        return questions >= 2
    if size == 4:
        return yes == 3 or (questions == 4 and yes in (0, 2))
    return yes == size - 1


def check_exact_deletions(sites, records):
    """Group inventories by observed exact extents, then test the block criterion."""
    observations = 0
    for record, inventories in records.items():
        blocks = cut_blocks(record)
        full_answers = []
        for inventory in inventories:
            yes = frozenset(s for s in sites if sites - {s} in inventory)
            atoms = [p for p in inventory if p and not any(q and q < p for q in inventory)]
            private = [atom - frozenset().union(*(a for a in atoms if a != atom))
                       for atom in atoms]
            assert yes == frozenset().union(*(p for p in private if len(p) == 1))
            full_answers.append(yes)
        for queried in subsets(sites):
            compatible = Counter(queried & yes for yes in full_answers)
            observations += len(compatible)
            for positives, count in compatible.items():
                unique = all(exact_deletions_identify_block(block, queried, positives)
                             for block in blocks)
                assert (count == 1) == unique, (record, queried, positives, count)
    return observations


def exact_pairs_identify_block(block, queried, positives):
    """Test identifiability from the graph of positive edges and the queried negatives."""
    if len(block) <= 2:
        return True
    local = {edge for edge in queried if edge <= block}
    if len(block) == 3:
        return len(local) >= 2
    degree = Counter(s for edge in local & positives for s in edge)
    centres = {s for s, count in degree.items() if count >= 2}
    if not centres or any(edge.isdisjoint(centres) for edge in local & positives):
        return False
    uncovered = block - degree.keys()
    if len(uncovered) <= 1:
        return True
    if len(uncovered) != 2 or len(centres) != 1:
        return False
    centre = next(iter(centres))
    negatives = local - positives
    return any(frozenset((centre, s)) in negatives for s in uncovered)


def check_exact_pairs(sites, records):
    """Group inventories by answers to all choices of exact two-site questions."""
    pairs = frozenset(frozenset(pair) for pair in combinations(sites, 2))
    observations = 0
    for record, inventories in records.items():
        blocks = cut_blocks(record)
        ledgers = Counter(inventory & pairs for inventory in inventories)
        if len(sites) == 4 and len(blocks) == 1:
            expected = {frozenset(): 7}
            expected.update({frozenset((pair,)): 2 for pair in pairs})
            expected.update({frozenset(pair for pair in pairs if s in pair): 1 for s in sites})
            assert ledgers == expected
        for queried in subsets(pairs):
            compatible = Counter()
            for ledger, multiplicity in ledgers.items():
                compatible[ledger & queried] += multiplicity
            observations += len(compatible)
            for positives, count in compatible.items():
                unique = all(exact_pairs_identify_block(block, queried, positives)
                             for block in blocks)
                assert (count == 1) == unique, (record, queried, positives, count)
    return observations


def check_size_layers(sites, records):
    """Compare injectivity at every choice of region sizes with padding by whole blocks."""
    tested = 0
    for record, inventories in records.items():
        blocks = cut_blocks(record)
        required = []
        for block in blocks:
            other_sizes = [len(other) for other in blocks if other != block]
            offsets = {0}
            for size in other_sizes:
                offsets |= {offset + size for offset in offsets}
            for local_size in range(2, len(block)):
                required.append({local_size + offset for offset in offsets})
        # Empty and full regions are known in every inventory.
        for sizes in subsets(range(1, len(sites))):
            answers = {frozenset(r for r in inventory if len(r) in sizes)
                       for inventory in inventories}
            separates = len(answers) == len(inventories)
            assert separates == all(sizes & options for options in required), (record, sizes)
            tested += 1
    return tested


def check_five_sites_without_cuts(sites, fibres):
    """Verify the cut-free criterion and every ambiguous family, with site names fixed."""
    assert Counter(map(len, fibres.values())) == {1: 371, 4: 10, 7: 5, 16: 1}
    for answers, inventories in fibres.items():
        has_pair = any(len(region) == 2 for region in answers)
        marked = frozenset(s for s in sites if sites - {s} in answers)
        assert (len(inventories) == 1) == (has_pair or len(marked) == 2)
        if len(inventories) == 1:
            continue

        # Predict the actual atom locations in each ambiguous inventory.
        expected = set()
        if not marked:
            expected.add(frozenset((sites,)))
            for shared in sites:
                private = sites - {shared}
                for group in combinations(private, 2):
                    pair = frozenset(group)
                    expected.add(frozenset((pair | {shared}, (private - pair) | {shared})))
        elif len(marked) == 1:
            outside = sites - marked
            for shared in subsets(outside):
                if len(shared) in (0, 2):
                    expected.add(frozenset((outside, marked | shared)))
        else:
            assert len(marked) == 3
            common = sites - marked
            for singletons in subsets(marked):
                if len(singletons) <= 1:
                    expected.add(frozenset(frozenset((s,)) if s in singletons else common | {s}
                                           for s in marked))
        # Finite Boolean inventories are exactly the subfamily unions of their atoms.
        predicted = {frozenset(frozenset().union(*subfamily) for subfamily in subsets(atoms))
                     for atoms in expected}
        assert set(inventories) == predicted, (answers, inventories)
        restored = Counter(frozenset(r for r in inventory if sites - r in inventory)
                           for inventory in inventories)
        expected_cut_fibres = {0: [16], 1: [1, 6], 3: [1, 1, 1, 1]}
        assert sorted(restored.values()) == expected_cut_fibres[len(marked)]
    print('Without cuts: 371 of 387 five-site records determine the inventory. '
          'All 16 ambiguous records match the predicted atom locations.')


def check_joint_answers(sites, records):
    """Keep both exact size layers and count inventories giving each complete answer sheet."""
    sizes = {2, len(sites) - 1}
    histogram = Counter()
    without_cuts = defaultdict(list)
    for record, inventories in records.items():
        compatible = defaultdict(list)
        for inventory in inventories:
            answers = frozenset(r for r in inventory if len(r) in sizes)
            compatible[answers].append(inventory)
        counts = Counter(map(len, compatible.values()))
        all_unique = all(len(block) <= 4 for block in cut_blocks(record))
        assert (max(counts) == 1) == all_unique
        histogram.update(counts)
        if len(sites) in (4, 5):
            for answers, fibre in compatible.items():
                without_cuts[answers].extend(fibre)
        if len(sites) == 5 and len(record) == 2:
            assert counts == {1: 195, 6: 5, 16: 1}
            for answers, fibre in compatible.items():
                has_pair = any(len(r) == 2 for r in answers)
                positive_deletions = sum(len(r) == 4 for r in answers)
                assert (len(fibre) == 1) == (has_pair or positive_deletions >= 2)
            # In the blank record the simple and fifteen two-atom inventories agree.
            blank = compatible[frozenset()]
            assert Counter(map(len, blank)) == {2: 1, 4: 15}
            triples = frozenset((frozenset('abc'), frozenset('cde')))
            assert triples | {frozenset(), sites} in blank
    if len(sites) == 4:
        assert len(without_cuts) == 49 and all(len(fibre) == 1 for fibre in without_cuts.values())
    if len(sites) == 5:
        check_five_sites_without_cuts(sites, without_cuts)
    return histogram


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


def check_singleton_parity(sites, inventory):
    """Recover singletons from all occupied nonsingletons, including the whole."""
    nonsingletons = {region for region in inventory if len(region) >= 2}
    for site in sites:
        count = sum(site in region for region in nonsingletons)
        occupied = sites - {site} in nonsingletons and count % 2 == 1
        assert occupied == (frozenset((site,)) in inventory), (sites, inventory, site)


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
            if len(sites) >= 3:
                check_singleton_parity(sites, inventory)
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


def check_shared_site_spectra():
    """Read all three answer sets from fusions as successive private pairs split off."""
    for p, h in ((1, 3), (2, 3), (3, 4)):
        leaves = frozenset(range(1, p + 1))
        rest = list(range(p + 1, p + 2 * h + 1))
        sites = leaves | {0} | frozenset(rest)
        pair_atoms = {frozenset((0, leaf)) for leaf in leaves}
        observed_counts = set()
        for split in range(h):
            groups = [rest[2*i:2*i+2] for i in range(split)] + [rest[2*split:]]
            atoms = pair_atoms | {frozenset(group) | {0} for group in groups}
            inventory = {frozenset().union(*family) for family in subsets(atoms)}
            assert len(inventory) == 2 ** len(atoms)
            assert {r for r in inventory if sites - r in inventory} == {frozenset(), sites}
            assert {r for r in inventory if len(r) == 2} == pair_atoms
            assert {s for s in sites if sites - {s} in inventory} == leaves
            observed_counts.add(len(atoms))
        assert observed_counts == set(range(p + 1, p + h + 1))
    print('Shared-site constructions realize every predicted atom count for (p,h) = '
          '(1,3), (2,3), (3,4) with identical cut, pair and deletion answers per case.')


def check_two_partial_blocks():
    """Six sites first allow an occupant to take only part of two different blocks."""
    left, right = frozenset('abc'), frozenset('def')
    sites = left | right
    record = frozenset((frozenset(), left, right, sites))
    local = [records_on(block)[frozenset((frozenset(), block))] for block in (left, right)]
    inventories = [frozenset(a | b for a in first for b in second)
                   for first, second in product(*local)]
    assert len(set(inventories)) == 16
    product_record = {record: inventories}
    check_regions(sites, product_record)
    check_size_layers(sites, product_record)
    assert check_joint_answers(sites, product_record) == {1: 16}
    exact_records = check_exact_deletions(sites, product_record)
    pair_records = check_exact_pairs(sites, product_record)
    print(f'Two three-site blocks: {exact_records} partial exact-deletion records '
          f'and {pair_records} partial exact-pair records checked.')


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
    total_exact_records = 0
    total_pair_records = 0
    total_layer_tests = 0
    for n in range(1, 6):
        sites = frozenset('abcde'[:n])
        records = records_on(sites)
        check_regions(sites, records)
        total_layer_tests += check_size_layers(sites, records)
        joint = check_joint_answers(sites, records)
        print(f'{n} sites: complete joint pair/deletion records by fibre size {dict(sorted(joint.items()))}')
        total_omission_records += check_omission_queries(sites, records)
        total_exact_records += check_exact_deletions(sites, records)
        total_pair_records += check_exact_pairs(sites, records)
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
    check_shared_site_spectra()
    print(f'Total: {total_inventories} inventories, {total_records} cut records, '
          f'{total_predictions} region classifications and atom-count spectra')
    print(f'Unique identification checked for all {total_omission_records} observed combinations '
          'of cut record, queried sites, and omission answers.')
    print(f'Exact single-deletion criterion checked for all {total_exact_records} '
          'observed combinations of cut record, queried sites, and exact answers.')
    print(f'Exact pair criterion checked for all {total_pair_records} '
          'observed combinations of cut record, queried pairs, and exact answers.')
    print(f'Size-layer criterion checked for all {total_layer_tests} choices of cut record '
          'and nontrivial queried sizes through five sites, plus the two-block product.')
    print('Anonymous omission tests recover the sites common to all atoms in every inventory. '
          'The four-site example has the same answers with two and with three atoms.')
    print(f'Full visibility by disjoint cuts, disjoint atom locations and preservation '
          f'of meets are equivalent in all {total_inventories} inventories.')
    print(f'Least covering partners and minimum overlap verified in all {total_inventories} '
          f'inventories; sharp universal repair budgets verified for all {total_records} records.')
    print('Per-region minimum overlap and the separation criterion verified for every record, '
          'including the 16 inventories on two three-site blocks.')
