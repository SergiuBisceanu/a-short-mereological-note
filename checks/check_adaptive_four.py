"""Lower-bound replay for four four-site blocks, using the companion's lemmas.

A state is a Cartesian product of inventory lists with several joint-positive
cylinders removed. Each cylinder records a question previously answered no.
The search below proves a lower bound when it returns True. Running out of
allowed lookahead only prevents a proof on that branch. No four-block depth
is assumed. The finite auxiliary games are checked separately.
"""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product

from check_adaptive_triple import (COLUMNS, FULL, RECORDS, SITE_MAPS, STARS, TRACES,
                                   count_bits, local_depth, members)
from check_four_auxiliary import negatives


COLS = tuple(COLUMNS.values())
ANY = TRACES.index(15)
TERNARY = (1 << 0) | (1 << 1) | (1 << 4)
PERMS = tuple(tuple(TRACES.index(mp[q]) for q in TRACES) for mp in SITE_MAPS)
INVENTORY_MAPS = tuple(tuple(RECORDS.index(sum(1 << mp[u] for u in members(r))) for r in RECORDS)
                       for mp in SITE_MAPS)
STAR_TEST = {col & STARS[0]: u for u, col in enumerate(COLS) if count_bits(col & STARS[0]) == 1}
TERNARY_TEST = {col & TERNARY: u for u, col in enumerate(COLS)}
assert set(TERNARY_TEST) | {0} == {s for s in range(32) if s & ~TERNARY == 0}


def omit(items, axis):
    return items[:axis] + items[axis + 1:]


def replace(items, axis, item):
    return items[:axis] + (item,) + items[axis + 1:]


@lru_cache(None)
def equality(domain):
    return any(domain & star == domain for star in STARS)


@lru_cache(None)
def submasks(n):
    return tuple(tuple(members(mask)) for mask in reversed(range(1 << n)))


@lru_cache(None)
def mapped_domain(domain, p):
    return sum(1 << INVENTORY_MAPS[p][i] for i in members(domain))


@lru_cache(None)
def canonical_axis(domain, traces):
    return min((mapped_domain(domain, p), tuple(perm[u] for u in traces))
               for p, perm in enumerate(PERMS))


@lru_cache(None)
def next_tests(domain, traces):
    stabilizer = [perm for p, perm in enumerate(PERMS) if mapped_domain(domain, p) == domain
                  and all(perm[u] == u for u in traces)]
    cols = {}
    for u, col in enumerate(COLS):
        part = col & domain
        if part and (part != domain or u == ANY) and all(perm[u] >= u for perm in stabilizer):
            cols.setdefault(part, u)
    return tuple(cols.values())


def projected(domains, holes, axis):
    return omit(domains, axis), tuple(omit(q, axis) for q in holes)


@lru_cache(maxsize=180000)
def normalize(domains, holes):
    """Remove empty and redundant holes, collapse ordinary letters, quotient by names."""
    if any(d == 0 for d in domains):
        return None
    holes = list(holes)
    while True:
        changed = False
        for k in reversed(range(len(holes))):
            q = holes[k]
            parts = [d & COLS[u] for d, u in zip(domains, q)]
            if 0 in parts:
                holes.pop(k)
                continue
            active = [i for i, (d, a) in enumerate(zip(domains, parts)) if a != d]
            if not active:
                return None
            holes[k] = tuple(u if a != d else ANY for d, a, u in zip(domains, parts, q))
            if len(active) == 1:
                i, = active
                domains = replace(domains, i, domains[i] ^ parts[i])
                holes.pop(k)
                changed = True
        if not changed:
            break
    for k in reversed(range(len(holes))):
        q = holes[k]
        if any(j != k and all(not (d & COLS[u] & ~COLS[v]) for d, u, v in zip(domains, q, other))
               for j, other in enumerate(holes)):
            holes.pop(k)
    credit = 0
    axes = []
    for i, domain in enumerate(domains):
        if count_bits(domain) == 1:
            continue
        trace = tuple(q[i] for q in holes)
        if equality(domain):
            # A letter left unnamed by every nonconstant exclusion has precisely
            # the same outside possibilities as every other such letter.
            labels = {COLS[u] & domain for u in trace} - {domain}
            ordinary = count_bits(domain) - len(labels)
            credit += max(0, ordinary - 1)
            n = len(labels) + int(bool(ordinary))
            if n == 1:
                continue
            standard = tuple(1 << j for j in members(STARS[0]))
            names = {}
            for u in trace:
                cell = COLS[u] & domain
                if cell != domain and cell not in names:
                    names[cell] = standard[len(names)]
            trace = tuple(ANY if COLS[u] & domain == domain else STAR_TEST[names[COLS[u] & domain]]
                          for u in trace)
            domain = sum(standard[:n])
        axes.append(canonical_axis(domain, trace))
    axes.sort()
    domains = tuple(d for d, _ in axes)
    holes = tuple(zip(*(q for _, q in axes))) if axes else ()
    return domains, holes, credit


@lru_cache(maxsize=60000)
def population(domains, holes):
    count = 0
    for js in submasks(len(holes)):
        terms = 1
        for i, d in enumerate(domains):
            for j in js:
                d &= COLS[holes[j][i]]
            terms *= count_bits(d)
        count += -terms if len(js) % 2 else terms
    return count


def prove(domains, holes, target, lookahead):
    state = normalize(domains, holes)
    if state is None:
        return False
    ds, qs, credit = state
    return lower(ds, qs, target - credit, lookahead)


RULES = Counter()


def done(rule):
    RULES[rule] += 1
    return True


@lru_cache(maxsize=250000)
def lower(ds, qs, target, lookahead):
    n = len(ds)
    if target <= 0:
        return population(ds, qs) > 0
    local = tuple(map(local_depth, ds))
    upper = sum(local)
    if upper < target:
        return False
    if n == 1:
        return done('one block')  # normalization consumes every one-coordinate exclusion
    if all(d == FULL for d in ds):
        if not qs:
            # The prior lower bound, a full three-block game and a six-letter star.
            return target <= (23 if n == 4 else 6 * n)
        if n == 2 and len(qs) == 1 and all(count_bits(COLS[u]) == 9 for u in qs[0]):
            return done('negative deletion pair')
    if target < 20 and population(ds, qs) > 1 << (target - 1):
        return done('counting')
    if len(qs) == 1 and all(d == FULL or equality(d) for d in ds):
        free = ds.count(FULL)
        letters = sum(d != FULL and u != ANY for d, u in zip(ds, qs[0]))
        deletions = any(d == FULL and count_bits(COLS[u]) == 9 for d, u in zip(ds, qs[0]))
        if free <= 2 and (letters >= 2 or (letters >= 1 and deletions)):
            # Strengthen the exclusion to a corner or a letter/deletion pair;
            # ignore any other traces. The auxiliary games suffice after collapse.
            return done('one excluded corner')
    if not qs and n <= 3 and ds.count(FULL) == n - 1 and any(count_bits(d) == 3 for d in ds):
        return done('three labels and full blocks')
    # Restore a negative question. If its yes branch is too cheap, its no
    # branch must carry all but one of the restored lower bound.
    for j, q in enumerate(qs):
        if sum(local_depth(d & COLS[u]) for d, u in zip(ds, q)) < target:
            if prove(ds, omit(qs, j), target + 1, lookahead):
                return done('charge a question')
    for i, d in enumerate(ds):
        for assigned in submasks(len(qs)):
            keep = d
            for j in assigned:
                keep &= ~COLS[qs[j][i]]
            if not keep:
                continue
            credit = negatives(keep)
            if upper - local[i] + credit < target:
                continue
            other = tuple(q for j, q in enumerate(qs) if j not in assigned)
            if prove(*projected(ds, other, i), target - credit, 0):
                return done('veto in one block')
    for i, j in combinations(range(n), 2):
        if not (equality(ds[i]) and equality(ds[j])):
            continue
        for assigned in submasks(len(qs)):
            if not assigned:
                continue
            cells = {(ds[i] & COLS[qs[k][i]], ds[j] & COLS[qs[k][j]]) for k in assigned}
            if any(count_bits(a) != 1 or count_bits(b) != 1 for a, b in cells):
                continue
            if len({a for a, b in cells}) != len(cells) or len({b for a, b in cells}) != len(cells):
                continue
            other = tuple(q for k, q in enumerate(qs) if k not in assigned)
            out = projected(*projected(ds, other, j), i)
            rank = count_bits(ds[i]) + count_bits(ds[j]) - 3
            if prove(*out, target - rank, 0):
                return done('matching of excluded cells')
    for q in qs:
        for i, (d, u) in enumerate(zip(ds, q)):
            kept = d & ~COLS[u]
            if kept and upper - local[i] + local_depth(kept) >= target:
                if prove(replace(ds, i, kept), qs, target, lookahead):
                    return done('force a negative locally')
    if qs and target <= 5 * n:
        choices = [tuple({d & s for s in STARS} - {0}) for d in ds]
        for box in product(*choices):
            rank = sum(count_bits(d) - 1 for d in box)
            if rank < target:
                continue
            weight = 0  # sixteenths, since a cylinder fixes at most four letters
            for q in qs:
                cells = tuple(d & COLS[u] for d, u in zip(box, q))
                if all(cells):
                    weight += 16 >> sum(c != d for c, d in zip(cells, box))
            power = 1 << (rank - target + 1)
            if weight * power < 16 * (power - 1):
                return done('sparse excluded cylinders')
    if qs:
        for i, d in enumerate(ds):
            if equality(d):
                continue
            for star in STARS:
                kept = d & star
                if count_bits(kept) >= 2 and upper - local[i] + count_bits(kept) - 1 >= target:
                    if prove(replace(ds, i, kept), qs, target, lookahead):
                        return done('give one atom')
    if n >= 3:
        for i, j in combinations(range(n), 2):
            num = count_bits(ds[i]) * count_bits(ds[j])
            if not 3 <= num <= 9 or upper - local[i] - local[j] + 2 < target:
                continue
            pairs = product(members(ds[i]), members(ds[j]))
            for triple in combinations(pairs, 3):
                # Give the learner every subset test on the three selected pairs.
                holes = []
                for q in qs:
                    part = sum(1 << k for k, (a, b) in zip((0, 1, 4), triple)
                               if COLS[q[i]] >> a & 1 and COLS[q[j]] >> b & 1)
                    if part:
                        holes.append(omit(replace(q, i, TERNARY_TEST[part]), j))
                if prove(omit(replace(ds, i, TERNARY), j), tuple(holes), target, 0):
                    return done('three alternatives')
    if not lookahead:
        return False
    traces = tuple(zip(*qs)) if qs else ((),) * n
    queries = product(*(next_tests(d, tr) for d, tr in zip(ds, traces)))
    for q in queries:
        if all(u == ANY for u in q):
            continue
        if prove(ds, qs + (q,), target - 1, lookahead - 1):
            continue
        yes = tuple(d & COLS[u] for d, u in zip(ds, q))
        if not prove(yes, qs, target - 1, lookahead - 1):
            return False
    return done('every next question')


def verify_four():
    # A pure opening or one with a nonsingleton omission is constant on a
    # full deletion star in one block, leaving three unrestricted blocks.
    deletion = TRACES.index(7)
    for support in (2, 3, 4):
        opening = (deletion,) * support + (ANY,) * (4 - support)
        assert prove((FULL,) * 4, (opening,), 23, 3), support
        print(f'{support}-deletion opening: negative branch requires at least 23 questions.', flush=True)
    print(f'Four four-site blocks: {len(RECORDS) ** 4} inventories, '
          f'{len(COLS) ** 4 - 1} nonconstant questions, depth 24. '
          f'Exhaustive next-question checks: {RULES["every next question"]}.')


if __name__ == '__main__':
    verify_four()
