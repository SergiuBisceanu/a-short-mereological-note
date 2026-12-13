"""Independent exact checks for the negative-prefix lower bound.

No claimed adaptive depth for four unequal blocks is assumed here.  The
checks reconstruct actual two-atom deletion stars, and independently solve
small alphabet games and minimum cylinder covers.  Fractions and integer
arithmetic are used for every comparison that certifies a bound.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import product


def deletion_stars(n):
    """List the occupied-region records of the actual two-atom inventories."""
    whole = (1 << n) - 1
    result = []
    for centre in range(n):
        distinguished = whole ^ (1 << centre)
        records = []
        for second in range(1, whole):
            if second & (1 << centre) and second.bit_count() >= 2:
                atoms = distinguished, second
                occupied = {0}
                for atom in atoms:
                    occupied |= {region | atom for region in tuple(occupied)}
                assert whole in occupied and len(occupied) == 4
                records.append(frozenset(occupied))
        assert len(records) == 2 ** (n - 1) - 2
        assert len(set(records)) == len(records)
        result.append(tuple(records))
    return tuple(result)


def answer_weight(records, trace):
    """Read a column of an enumerated star, without using the alpha formula."""
    positives = sum(trace in occupied for occupied in records)
    if positives == 0:
        return Fraction(0)
    if positives == len(records):
        return Fraction(1)
    assert positives == 1, (trace, positives, len(records))
    return Fraction(1, 2)


def proposed_alpha(n, trace):
    whole = (1 << n) - 1
    if trace in (0, whole):
        return Fraction(1)
    size = trace.bit_count()
    if size == 1:
        return Fraction(0)
    return Fraction(size, 2 * n) + Fraction(int(size == n - 1), n)


def check_stars():
    checked = 0
    tables = {}
    for n in range(4, 9):
        stars = deletion_stars(n)
        table = tuple(tuple(answer_weight(star, trace)
                            for trace in range(1 << n)) for star in stars)
        for trace in range(1 << n):
            average = sum((row[trace] for row in table), Fraction(0)) / n
            assert average == proposed_alpha(n, trace), (n, trace, average)
            checked += 1
        tables[n] = table
    print(f'Deletion stars: all {checked} trace averages agree on 4--8 sites.')
    return tables


def cylinder_game(sizes):
    """Construct the actual point sets and all conjunctions of equalities."""
    points = tuple(product(*(range(size) for size in sizes)))
    cylinders = {}
    scale = 1 << len(sizes)
    choices = tuple((None,) + tuple(range(size)) for size in sizes)
    for trace in product(*choices):
        mask = sum(1 << i for i, point in enumerate(points)
                   if all(value is None or value == coordinate
                          for value, coordinate in zip(trace, point)))
        fixed = sum(value is not None for value in trace)
        weight = scale >> fixed
        cylinders[mask] = min(weight, cylinders.get(mask, weight))
    return points, tuple(cylinders.items()), scale


def check_grid(sizes):
    points, cylinders, scale = cylinder_game(sizes)
    whole = (1 << len(points)) - 1

    @lru_cache(None)
    def depth(survivors):
        if survivors.bit_count() <= 1:
            return 0
        splits = {survivors & mask for mask, _ in cylinders} - {0, survivors}
        assert splits
        return 1 + min(max(depth(yes), depth(survivors ^ yes)) for yes in splits)

    # Every cylinder cover has a sequence of strict unions.  Increasing
    # cardinality is therefore a topological order for this exact shortest-
    # path calculation.  Overlapping cylinders are allowed, and a cylinder
    # extending outside a target set can never lead to that target.
    infinity = (len(points) + 1) * scale
    minimum_cover = [infinity] * (whole + 1)
    minimum_cover[0] = 0
    for covered in sorted(range(whole + 1), key=int.bit_count):
        assert minimum_cover[covered] < infinity  # singleton cylinders suffice
        for mask, weight in cylinders:
            enlarged = covered | mask
            if enlarged != covered:
                minimum_cover[enlarged] = min(
                    minimum_cover[enlarged], minimum_cover[covered] + weight)

    full_depth = sum(size - 1 for size in sizes)
    assert depth(whole) == full_depth
    assert minimum_cover[whole] >= scale
    for survivors in range(1, whole + 1):
        h = depth(survivors)
        assert h <= full_depth
        holes = whole ^ survivors
        exponent = full_depth - h
        # min_weight >= 1 - 2**(h-full_depth), with no floating arithmetic.
        assert minimum_cover[holes] * (1 << exponent) >= (
            scale * ((1 << exponent) - 1)), (
                sizes, survivors, h, minimum_cover[holes], scale)
    return whole


def check_grids():
    grids = ((2, 2), (2, 3), (3, 3), (2, 2, 2))
    total = sum(check_grid(sizes) for sizes in grids)
    print(f'Alphabet grids: exact minimax and minimum cylinder-cover weights '
          f'verify all {total} nonempty survivor sets on four grids.')


def check_consequences(tables):
    sizes = (4, 4, 4, 5)
    # Five actual fully joint deletion questions, with repeated centres in
    # the four-site blocks.  Enumerate all 320 choices of star centres and
    # read their weights from occupied-region records, not from alpha.
    questions = tuple(tuple(((1 << n) - 1) ^ (1 << (j % n)) for n in sizes)
                      for j in range(5))
    weights = []
    for centres in product(*(range(n) for n in sizes)):
        weight = Fraction(0)
        for question in questions:
            cylinder = Fraction(1)
            for n, centre, trace in zip(sizes, centres, question):
                cylinder *= tables[n][centre][trace]
            weight += cylinder
        weights.append(weight)
    average = sum(weights, Fraction(0)) / len(weights)
    assert len(weights) == 320
    assert average == Fraction(375, 512)
    assert min(weights) <= average < Fraction(3, 4)
    # L=28. A depth-31 strategy leaves at most h=26 after five questions,
    # so the already checked grid inequality requires weight >= 3/4.
    assert 32 - 4 == 28 and 31 - 5 == 26
    assert 1 - Fraction(1, 1 << (28 - 26)) == Fraction(3, 4)

    # Compute floor(log_(8/5)(2r)) by exact integer comparisons.  Its defining
    # inequalities show that making every support larger contradicts the
    # necessary total weight 1/2 at t=r.
    thresholds = {}
    for r in range(1, 129):
        k = 0
        while 8 ** (k + 1) <= 2 * r * 5 ** (k + 1):
            k += 1
        assert r * Fraction(5, 8) ** k >= Fraction(1, 2)
        assert r * Fraction(5, 8) ** (k + 1) < Fraction(1, 2)
        thresholds[r] = k
    assert thresholds[5] == 4
    assert thresholds[100] == 11
    assert 5 * Fraction(5, 8) ** 5 < Fraction(1, 2)
    # The successive ratio is at most 3/4 for r>=5, proving the last
    # inequality persists beyond the finite threshold checks.
    assert Fraction(6, 5) * Fraction(5, 8) == Fraction(3, 4)
    print('Prefix consequences: 320 centre assignments give '
          '375/512 < 3/4; support thresholds verified exactly for r=1--128.')


if __name__ == '__main__':
    tables = check_stars()
    check_grids()
    check_consequences(tables)
    print('Negative-prefix checks passed. The adaptive direct-sum '
          'conjecture and the 31--32 gap remain unresolved.')
