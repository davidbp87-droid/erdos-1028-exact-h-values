#!/usr/bin/env python3
"""Second implementation for publish-1028.

Full-subset MILP encoding: one pair of inequalities for EVERY subset
X (no cutting planes), no symmetry-class splitting (only row 0
sorted descending + f(0,1)=+1, valid by permutation/global flip).
Re-derives: T=2 infeasible for n=6 (so H(6)>=3), T=3 feasible for
n=9, T=5 feasible for n=10.  The n=10, T=4 infeasibility (the one
solver-trusted step for H(10)=5) is NOT re-derived here: the
full-subset encoding did not close it within 120s in piloting,
whereas solve.py's cutting-plane + symmetry-class version did.
That limitation is declared in README/ADVERSARIAL.md.
"""
import itertools

import numpy as np
from scipy import sparse
from scipy.optimize import Bounds, LinearConstraint, milp


def feasible_full(n, T, tl=300):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {p: t for t, p in enumerate(pairs)}
    P = len(pairs)
    rows, lb, ub = [], [], []
    for sz in range(2, n + 1):
        for X in itertools.combinations(range(n), sz):
            ps = [idx[p] for p in itertools.combinations(X, 2)]
            r = np.zeros(P)
            for p in ps:
                r[p] = 2.0
            rows.append(r); lb.append(-np.inf); ub.append(T + len(ps))
            rows.append(-r); lb.append(-np.inf); ub.append(T - len(ps))
    for j in range(1, n - 1):  # row 0 descending
        r = np.zeros(P)
        r[idx[(0, j)]] = 1; r[idx[(0, j + 1)]] = -1
        rows.append(r); lb.append(0); ub.append(np.inf)
    lo = np.zeros(P); hi = np.ones(P)
    lo[idx[(0, 1)]] = 1
    res = milp(np.zeros(P), constraints=LinearConstraint(
        sparse.csr_matrix(rows), lb, ub),
        integrality=np.ones(P), bounds=Bounds(lo, hi),
        options={"time_limit": tl, "mip_rel_gap": 0.0})
    return res.status  # 0 feasible, 2 infeasible


def main():
    assert feasible_full(6, 2) == 2
    print("alt: n=6 T=2 infeasible (full-subset encoding)")
    assert feasible_full(9, 3) == 0
    print("alt: n=9 T=3 feasible (full-subset encoding)")
    assert feasible_full(10, 5) == 0
    print("alt: n=10 T=5 feasible (full-subset encoding)")
    print("ALT CHECKS PASS")


if __name__ == "__main__":
    main()
