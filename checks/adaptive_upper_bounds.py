#!/usr/bin/env python3
"""Check finite decision-tree depth bounds for the adaptive reconstruction proof.

A rank-m inventory on a connected n-site block has m disjoint private groups
and at least one shared site when m >= 2. B(N,k) is a binomial lower tail.
Each expression below counts distinct queries in the proof, with upper bounds
for the feasible private-group sizes. No inventory data are needed.
"""

from math import comb


def tail(n, k):
    return sum(comb(n, i) for i in range(min(n, k) + 1))


def branch_bounds(n):
    target = 2 ** (n - 1) - 2
    b = (n - 1) // 2
    # When n is odd, at the last layer a rank-two compound has *two* groups
    # of size b, so one omission in that layer can be left unasked.
    yield 'no singleton: simple', tail(n, b) - 1 - (n % 2)
    for k in range(2, b + 1):
        if 3 * k > n - 1:
            if n % 2 and k == b:
                yield 'no singleton: two equal top-layer groups', target
                continue
            # With one minimum group found, the other either was found in the
            # same layer or has size k+1 through n-k-1 in the remaining sites.
            candidates = 2 ** (n - k) - 1 - tail(n - k, k)
            yield f'no singleton: two groups, minimum {k}', (
                tail(n, k) - 1 + max(0, candidates - 1))
        else:
            # The first pass has already tested every omission of size <= k.
            first = tail(n, k) - 1
            group_panel = 2 ** (n - k) - tail(n - k, k)
            for m in range(2, (n - 1) // k + 1):
                # With two groups, each atom is the complement of the other group.
                locate = 0 if m == 2 else m * (2 ** (n - m * k) - 1)
                yield f'no singleton: {m} groups, minimum {k}', first + group_panel + locate

    yield 'one singleton: only one remaining large group', target
    for k in range(2, (n - 2) // 2 + 1):
        # All singleton deletions plus all 2..k omissions avoiding the first
        # singleton. Restrict further omissions to the sites outside both groups.
        first = tail(n - 1, k)
        group_panel = 2 ** (n - 1 - k) - tail(n - 1 - k, k)
        for m in range(2, 1 + (n - 2) // k + 1):
            locate = 0 if m == 2 else m * (2 ** (n - 1 - (m - 1) * k) - 1) - 1
            yield f'one singleton: {m} groups, next minimum {k}', first + group_panel + locate

    for s in range(2, n):
        # Of the n singleton deletions, n-s were already part of the panel
        # containing all s anchors. The full region has a known answer.
        first = s + 2 ** (n - s) - 1
        for m in range(s, s + (n - 1 - s) // 2 + 1):
            h = s + 2 * (m - s)
            # One can leave the last atom candidate unqueried. Its singleton
            # candidate, when present, is also known to be impossible.
            locate = 0 if m == 2 else m * (2 ** (n - h) - 1) - s
            yield f'{s} singleton groups: {m} total', first + locate


if __name__ == '__main__':
    for n in range(4, 65):
        worst_label, worst = max(branch_bounds(n), key=lambda item: item[1])
        target = 2 ** (n - 1) - 2
        assert worst == target, (n, worst_label, worst, target)
        print(f'n={n:2d} bound={worst} target={target} excess={worst - target}  {worst_label}')
