"""Test the two overlap thresholds on named sites using only successful covers."""

from itertools import combinations, product

if __package__:
    from .check_cuts import records_on
else:
    from check_cuts import records_on


def successful_covers(sites, inventory):
    """Group the observed unordered pairs of proper occupied regions by cost."""
    groups = [set() for _ in range(len(sites) + 1)]
    proper = inventory - {frozenset(), sites}
    for left, right in combinations(proper, 2):
        if left | right == sites:
            groups[len(left & right)].add(frozenset((left, right)))
    return groups


def answers_by_budget(sites, inventories):
    covers = [successful_covers(sites, inventory) for inventory in inventories]
    records = [set() for _ in inventories]
    for budget in range(len(sites) + 1):
        exposed_in_all = True
        for record, groups, inventory in zip(records, covers, inventories):
            record.update(groups[budget])
            exposed = {region for pair in record for region in pair}
            if exposed != inventory - {frozenset(), sites}:
                exposed_in_all = False
        distinct = len({frozenset(record) for record in records})
        yield distinct, exposed_in_all


def check_thresholds(sites, blocks, inventories):
    answers = list(answers_by_budget(sites, inventories))
    inference = next(k for k, (distinct, _) in enumerate(answers)
                     if distinct == len(inventories))
    exhibition = next(k for k, (_, exposed) in enumerate(answers) if exposed)
    costs = [max(0, len(block) - 2) for block in blocks]
    assert (inference, exhibition) == (max(costs), sum(costs)), (blocks, answers)
    return answers


def combine_blocks(blocks):
    """All inventories with the prescribed cut blocks, including mixed fusions."""
    local = [records_on(block)[frozenset((frozenset(), block))] for block in blocks]
    return [frozenset(frozenset.union(*parts) for parts in product(*choice))
            for choice in product(*local)]


def check_two_blocks():
    blocks = (frozenset("abc"), frozenset("def"))
    inventories = combine_blocks(blocks)
    assert len(set(inventories)) == len(inventories) == 16
    answers = check_thresholds(frozenset.union(*blocks), blocks, inventories)
    assert answers[:3] == [(1, False), (16, False), (16, True)]

    # Try each possible shared site with the other block on the partner's side.
    probes = {}
    for block, other in (blocks, blocks[::-1]):
        for shared in block:
            left, right = sorted(block - {shared})
            probes[shared] = (frozenset((left, shared)), other | {shared, right})
    signatures = [frozenset(site for site, (side, partner) in probes.items()
                            if side in inventory and partner in inventory)
                  for inventory in inventories]
    assert len(probes) == 6 and len(set(signatures)) == 16
    pictured, = [inventory for inventory, signature in zip(inventories, signatures)
                 if {"b", "e"} <= signature]
    fusion = frozenset("abde")
    whole = frozenset("abcdef")
    partners = [part for part in pictured if part != whole and part | fusion == whole]
    least = frozenset("bcef")
    assert fusion in pictured and least in partners and all(least <= part for part in partners)
    assert fusion & least == frozenset("be")
    print("Two three-site blocks: budget 1 distinguishes all 16 inventories; "
          "budget 2 first exhibits every proper part in every inventory.")


def check_unequal_blocks():
    # Each cover has a single joint answer. Even allowing questions across
    # both blocks, one shared site cannot resolve the four-site block.
    blocks = (frozenset("abc"), frozenset("defg"))
    inventories = combine_blocks(blocks)
    assert len(set(inventories)) == len(inventories) == 4 * 23
    answers = check_thresholds(frozenset.union(*blocks), blocks, inventories)
    assert answers[:4] == [(1, False), (68, False), (92, False), (92, True)]
    print("Three and four sites: budget 2 identifies all 92 inventories; "
          "budget 3 first exhibits every proper part in every inventory.")


if __name__ == "__main__":
    record_count = inventory_count = 0
    for size in range(1, 6):
        sites = frozenset(range(size))
        for record, inventories in records_on(sites).items():
            blocks = [region for region in record if region
                      and not any(piece and piece < region for piece in record)]
            check_thresholds(sites, blocks, inventories)
            record_count += 1
            inventory_count += len(inventories)
    assert (record_count, inventory_count) == (75, 522)
    print(f"Both sharp thresholds hold for {record_count} cut records "
          f"and {inventory_count} inventories on up to five sites.")
    check_two_blocks()
    check_unequal_blocks()
