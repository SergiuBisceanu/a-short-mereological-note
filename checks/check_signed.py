"""Count labelled inventories consistent with signed exact-occupancy observations.

    from check_signed import count_inventories, conditional_counts
    counts = count_inventories(["abcde"], ["abc", "abd"], ["ab"])
    split = conditional_counts(["abcde"], ["abc", "abd"], ["ab"], "abe")

Blocks and regions are iterables of hashable site names. A string such as "abc"
denotes three one-character names. Results are dictionaries from atom count to
number of inventories. Zero coefficients are omitted. conditional_counts returns
(counts when occupied, counts when unoccupied). All counts are exact integers.
The enumerations are intended for small blocks and short lists of negative tests.

Running this file prints a worked example. For a custom instance with single-
character names, run

    python3 check_signed.py --blocks abcde --yes abc abd --no ab --probe abe

Passing --verify also checks the results against an independent direct inventory
enumerator in the accompanying check_profiles.py.
"""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from math import comb


def _subsets(mask):
    part = mask
    while part:
        yield part
        part = (part - 1) & mask


def _site_numbers(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _partitions(sites, signature):
    """Partition the private sites, requiring each group to have constant type."""
    if not sites:
        yield ()
        return
    bit = sites & -sites
    value = signature[bit.bit_length() - 1]
    for groups in _partitions(sites ^ bit, signature):
        yield (bit,) + groups
        for i, group in enumerate(groups):
            member = (group & -group).bit_length() - 1
            if signature[member] == value:
                yield groups[:i] + (group | bit,) + groups[i + 1:]


@lru_cache(maxsize=16384)
def _shared_choices(group_types, target):
    """Count subsets of at least two labelled groups with the given union."""
    ways = Counter({0: 1})
    for value in group_types:
        if value & target == value:
            include = Counter()
            for existing, count in ways.items():
                include[existing | value] += count
            ways.update(include)
    return ways[target] - int(target == 0) - group_types.count(target)


def _multiply(left, right):
    result = Counter()
    for i, left_count in left.items():
        for j, right_count in right.items():
            result[i + j] += left_count * right_count
    return result


@lru_cache(maxsize=16384)
def _connected(n, queries):
    """Rank polynomial of connected inventories satisfying positive local tests."""
    whole = (1 << n) - 1
    signature = tuple(
        sum(1 << i for i, u in enumerate(queries) if u & (1 << x))
        for x in range(n)
    )

    @lru_cache(maxsize=None)
    def unrestricted(sites):
        if not sites:
            return Counter({0: 1})
        result = Counter()
        for private in _subsets(sites):
            shared = tuple(_site_numbers(sites ^ private))
            for groups in _partitions(private, signature):
                group_types = tuple(sorted(
                    signature[(g & -g).bit_length() - 1] for g in groups
                ))
                count = 1
                for x in shared:
                    count *= _shared_choices(group_types, signature[x])
                    if not count:
                        break
                if count:
                    result[len(groups)] += count
        return result

    @lru_cache(maxsize=None)
    def component(sites):
        result = unrestricted(sites).copy()
        distinguished = sites & -sites
        for sub in _subsets(sites):
            if sub != sites and sub & distinguished:
                result.subtract(_multiply(component(sub), unrestricted(sites ^ sub)))
        if any(c < 0 for c in result.values()):
            raise ArithmeticError("A connected inventory coefficient is negative.")
        return +result

    return tuple(sorted(component(whole).items()))


def _encode(blocks, occupied, unoccupied):
    coordinates = {}
    sizes = []
    for block in blocks:
        entries = tuple(dict.fromkeys(block))
        if not entries:
            raise ValueError("A cut block must be nonempty.")
        if any(s in coordinates for s in entries):
            raise ValueError("Cut blocks must be disjoint.")
        for s in entries:
            coordinates[s] = len(coordinates)
        sizes.append(len(entries))
    if not sizes:
        raise ValueError("Supply the cut blocks of a nonempty whole.")

    def region_mask(region):
        code = 0
        for site in region:
            if site not in coordinates:
                raise ValueError(f"Unknown site {site!r}.")
            code |= 1 << coordinates[site]
        return code

    yes = frozenset(region_mask(u) for u in occupied)
    no = frozenset(region_mask(u) for u in unoccupied)
    return tuple(sizes), yes, no


def _positive_count(sizes, yes):
    result = Counter({0: 1})
    offset = 0
    for n in sizes:
        whole = (1 << n) - 1
        local = {(u >> offset) & whole for u in yes} - {0, whole}
        factor = dict(_connected(n, tuple(sorted(local))))
        result = _multiply(result, factor)
        if not result:
            break
        offset += n
    return result


def count_inventories(blocks, occupied=(), unoccupied=()):
    """Return {atom count: number of compatible inventories} on the named sites."""
    sizes, yes, no = _encode(blocks, occupied, unoccupied)
    if yes & no:
        return {}
    result = Counter()
    for r in range(len(no) + 1):
        for added in combinations(no, r):
            term = _positive_count(sizes, yes.union(added))
            if r % 2:
                result.subtract(term)
            else:
                result.update(term)
    return dict(sorted((i, c) for i, c in result.items() if c))


def conditional_counts(blocks, occupied, unoccupied, probe):
    """Split the rank counts according to the answer for one further region."""
    blocks = tuple(tuple(b) for b in blocks)
    yes, no = tuple(tuple(u) for u in occupied), tuple(tuple(u) for u in unoccupied)
    probe = tuple(probe)
    return (
        count_inventories(blocks, yes + (probe,), no),
        count_inventories(blocks, yes, no + (probe,)),
    )


def cnf_record(variable_count, clauses):
    """Convert a CNF into one cut block, positive pairs, and negative regions.

    Literals are signed integers in ±1, ..., ±variable_count. In the central
    atom, the chosen endpoint (i, True/False) is the corresponding truth value.
    """
    if variable_count < 1:
        raise ValueError("Supply at least one Boolean variable.")
    pairs = [((i, False), (i, True)) for i in range(1, variable_count + 1)]
    sites = (0,) + tuple(x for pair in pairs for x in pair)
    negative = []
    for clause in clauses:
        literals = set(clause)
        if any(lit == 0 or abs(lit) > variable_count for lit in literals):
            raise ValueError("A literal lies outside the variable range.")
        if any(-lit in literals for lit in literals):
            continue
        # A falsifying assignment omits the endpoint that would make each
        # literal true. Every unmentioned variable contributes both endpoints.
        omit = {(abs(lit), lit > 0) for lit in literals}
        negative.append(tuple(x for x in sites if x not in omit))
    return [sites], pairs, negative


def _verify():
    from check_profiles import inventory_table, multiplicities

    for n in range(1, 5):
        whole = (1 << n) - 1
        records = inventory_table(n)
        cap = whole - 1 if n <= 3 else 3
        checks = 0
        for part, inventories in records.items():
            blocks = [tuple(_site_numbers(b)) for b in part]
            for k in range(min(cap, whole - 1) + 1):
                for tests in combinations(range(1, whole), k):
                    for answers in product((False, True), repeat=k):
                        yes = [u for u, answer in zip(tests, answers) if answer]
                        no = [u for u, answer in zip(tests, answers) if not answer]
                        required = sum(1 << u for u in yes)
                        excluded = sum(1 << u for u in no)
                        expected = Counter(
                            len(witnesses) for occ, witnesses in inventories
                            if occ & required == required and not (occ & excluded)
                        )
                        actual = count_inventories(
                            blocks, [tuple(_site_numbers(u)) for u in yes],
                            [tuple(_site_numbers(u)) for u in no],
                        )
                        if actual != expected:
                            raise AssertionError((n, part, yes, no, expected, actual))
                        if len(part) == 1 and actual:
                            box = multiplicities(n, tuple(yes))
                            low = tuple(lo for _, lo, _ in box)
                            signature = [
                                sum(1 << i for i, u in enumerate(yes) if u & (1 << x))
                                for x in range(n)
                            ]
                            vectors = {
                                tuple(sum(signature[x] == s for x in witnesses)
                                      for s, _, _ in box)
                                for occ, witnesses in inventories
                                if occ & required == required and not (occ & excluded)
                            }
                            assert low in vectors, (n, yes, no, low)
                            for vector in vectors:
                                for i, coordinate in enumerate(vector):
                                    if coordinate > low[i]:
                                        smaller = vector[:i] + (coordinate - 1,) + vector[i + 1:]
                                        assert smaller in vectors, (n, yes, no, vector, smaller)
                        checks += 1
        expected_checks = len(records) * sum(
            comb(whole - 1, k) * (2 ** k) for k in range(min(cap, whole - 1) + 1)
        )
        assert checks == expected_checks
        print(f"Verified {checks:,} signed records on {n} named sites.", flush=True)

    table = inventory_table(5)
    yes = ((1 << 0) | (1 << 1) | (1 << 2), (1 << 0) | (1 << 1) | (1 << 3))
    no = (1 << 0) | (1 << 1)
    probe = no | (1 << 4)
    expected = [Counter(), Counter()]
    for occ, witnesses in table[(31,)]:
        if all(occ & (1 << u) for u in yes) and not (occ & (1 << no)):
            expected[0 if occ & (1 << probe) else 1][len(witnesses)] += 1
    assert conditional_counts(["abcde"], ["abc", "abd"], ["ab"], "abe") == tuple(expected)
    print("Verified the five-site conditional counts by direct enumeration.")
    # Positive abc with ab, cd forbidden gives two incomparable maximal vectors.
    inside = 7
    absent = (1 << 3) | (1 << 12)
    tradeoff = set()
    for occ, witnesses in table[(31,)]:
        if (occ & (1 << inside)) and not (occ & absent):
            marked = sum(1 for x in witnesses if inside & (1 << x))
            tradeoff.add((marked, len(witnesses) - marked))
    assert tradeoff == {(1, 1), (2, 1), (1, 2)}
    print("Verified the five-site trade-off and the signed down-set property.")

    # All CNFs consisting of any selection of the four possible binary clauses
    # on two variables, together with every subset of their four unit clauses.
    two = [(1,), (-1,), (2,), (-2,)] + list(product((1, -1), (2, -2)))
    three = [(1,), (-2,), (1, 2), (-1, 3), (1, 2, 3),
             (-1, 2, -3), (1, -2, -3), (-1, -2, 3)]
    for variable_count, clauses in [(2, two), (3, three)]:
        for selected in range(1 << len(clauses)):
            cnf = [clause for j, clause in enumerate(clauses) if selected & (1 << j)]
            solutions = sum(
                all(any(assignment[abs(lit) - 1] == (lit > 0) for lit in clause)
                    for clause in cnf)
                for assignment in product((False, True), repeat=variable_count)
            )
            blocks, required, prohibited = cnf_record(variable_count, cnf)
            counts = count_inventories(blocks, required, prohibited)
            assert counts == ({variable_count + 1: solutions} if solutions else {})
        print(f"Verified the reduction on 256 CNFs with {variable_count} variables.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blocks", nargs="+", help="cut blocks, e.g. abc def")
    parser.add_argument("--yes", nargs="*", default=[], help="required occupied regions")
    parser.add_argument("--no", nargs="*", default=[], help="required unoccupied regions")
    parser.add_argument("--probe", help="split the count by this region's occupancy")
    parser.add_argument("--verify", action="store_true", help="run exhaustive small checks")
    args = parser.parse_args()
    if args.blocks:
        print("Inventories by atom count:", count_inventories(args.blocks, args.yes, args.no))
        if args.probe is not None:
            print("Probe counts (yes, no):",
                  conditional_counts(args.blocks, args.yes, args.no, args.probe))
    elif args.yes or args.no or args.probe is not None:
        parser.error("Supply --blocks for a custom instance.")
    else:
        print("Positive abc, abd:", count_inventories(["abcde"], ["abc", "abd"]))
        print("Also negative ab:", count_inventories(["abcde"], ["abc", "abd"], ["ab"]))
        print("Further probe abe (yes, no):",
              conditional_counts(["abcde"], ["abc", "abd"], ["ab"], "abe"))
    if args.verify:
        _verify()
