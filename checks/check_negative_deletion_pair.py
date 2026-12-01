"""Certify that a joint deletion negative still costs 12 on two four-site blocks.

The 448 candidates are enumerated directly. A lower bound may stop a branch
at a common-row rectangle, and a sequential local search gives an upper bound.
Every other case uses the ordinary binary minimax recurrence.
"""

from itertools import product

from check_adaptive_triple import (
    PAIR, PAIR_COLUMNS, canonical_column, count_bits, next_traces, pair_bounds,
)


def certify_joint_negative():
    first = (14, 14)  # omit the first named site in either block
    initial = PAIR & ~PAIR_COLUMNS[first]
    assert count_bits(initial) == 448
    known = {}
    symmetric = {}

    def requires(records, depth, columns, answers):
        lower, upper = pair_bounds(records)
        if lower >= depth:
            return True
        if upper < depth:
            return False
        state = (records, depth)
        if state in known:
            return known[state]
        # Independent site relabelling and exchanging the two blocks preserve
        # both the inventory set and the permissible next questions.
        orbit = (tuple(sorted(map(canonical_column, columns))), answers)
        if orbit in symmetric:
            return symmetric[orbit]
        result = True
        for question in product(*(next_traces(col) for col in columns)):
            yes = records & PAIR_COLUMNS[question]
            if not yes or yes == records:
                continue
            extended = tuple(col + (trace,) for col, trace in zip(columns, question))
            if not requires(records ^ yes, depth - 1, extended, answers + (False,)):
                if not requires(yes, depth - 1, extended, answers + (True,)):
                    result = False
                    break
        known[state] = result
        symmetric[orbit] = result
        return result

    assert requires(initial, 12, tuple((trace,) for trace in first), (False,))
    return len(known)


if __name__ == '__main__':
    states = certify_joint_negative()
    print(f'4+4 after a joint deletion negative: 448 inventories still cost 12. '
          f'Examined {states} unresolved minimax states.')
