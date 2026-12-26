#!/usr/bin/env python3
"""Independent verifier for publish-1028 (stdlib only).

Checks witnesses.txt literally: for each n, the signing's worst
subset imbalance (enumerating all subsets) equals the claimed H(n).
Brute-forces H(n) exactly for n<=6 over all signings.  Negative
controls: tampered signings/claims must be rejected.
The only solver-trusted step in the package is the T=4 infeasibility
for n=10 in solve.py (HiGHS); everything checked here is exact
integer arithmetic.
"""
import itertools
import re

CLAIMED = {2: 1, 3: 1, 4: 1, 5: 1, 6: 3, 7: 3, 8: 3, 9: 3,
           10: 5, 11: 5, 12: 5}
LINE = re.compile(r"^n=(\d+) H=(\d+) worst=(\d+) rows:((?: [+-]+)+)$")


def parse_rows(n, rows):
    assert len(rows) == n and all(len(r) == n - 1 for r in rows), rows
    f = {}
    for i in range(n):
        others = [j for j in range(n) if j != i]
        for pos, j in enumerate(others):
            v = 1 if rows[i][pos] == "+" else -1
            if i < j:
                f[(i, j)] = v
            else:
                assert f[(j, i)] == v, ("asymmetric signing", i, j)
    return f


def worst(n, f):
    w = 0
    for sz in range(2, n + 1):
        for X in itertools.combinations(range(n), sz):
            s = sum(f[p] for p in itertools.combinations(X, 2))
            w = max(w, abs(s))
    return w


def brute_H(n):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    best = None
    for mask in range(1 << len(pairs)):
        f = {p: (1 if (mask >> t) & 1 else -1)
             for t, p in enumerate(pairs)}
        w = worst(n, f)
        if best is None or w < best:
            best = w
    return best


def main():
    seen = {}
    with open("witnesses.txt") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            mt = LINE.match(line)
            assert mt, line
            n, H, w = int(mt.group(1)), int(mt.group(2)), int(mt.group(3))
            rows = mt.group(4).split()
            f = parse_rows(n, rows)
            assert worst(n, f) == w == H == CLAIMED[n], (n, H, w)
            seen[n] = rows
            print(f"witness OK H({n})<={H} (worst={w})")
    assert seen.keys() == CLAIMED.keys(), seen.keys()
    for n in range(2, 7):
        b = brute_H(n)
        assert b == CLAIMED[n], (n, b)
        print(f"brute force H({n})={b} OK")
    # monotonicity chain used in the exactness argument
    vals = [CLAIMED[n] for n in range(2, 13)]
    assert vals == sorted(vals)
    # negative controls
    n = 12
    rows = seen[n]
    controls = {
        "all-plus signing": ["+" * (n - 1)] * n,
        "first row flipped": [
            "".join("-" if c == "+" else "+" for c in rows[0])] + rows[1:],
        "truncated witness": rows[:-1],
    }
    for label, rr in controls.items():
        try:
            f = parse_rows(n, rr)
            assert worst(n, f) == CLAIMED[n]
        except AssertionError:
            print(f"negative control rejected: {label}")
        else:
            raise SystemExit(f"negative control NOT rejected: {label}")
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
