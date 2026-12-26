#!/usr/bin/env python3
"""Exact H(n) for 2<=n<=12 (Erdos problem #1028 finite table).

H(n) = min over signings f:{pairs}->{+1,-1} of
       max over subsets X of |sum_{x<y in X} f(x,y)|.

Method: MILP feasibility (HiGHS via SciPy) with cutting planes.
Variables x_pair in {0,1}, f = 2x-1.  For a subset X the constraint
|sum_{pairs in X} f| <= T is two linear inequalities.  We start with
subsets of size >= n-3, solve, evaluate the incumbent on ALL subsets,
add every violated subset as a cut, and repeat.  Feasibility of the
final incumbent is checked on all subsets (unconditional witness).
Infeasibility of the cut-relaxed problem implies infeasibility of the
full problem (fewer constraints), so a HiGHS infeasibility verdict
for T-1 is a valid lower-bound proof modulo trusting HiGHS.

Symmetry breaking for the infeasibility runs: permute vertices so
row 0 has k pluses first then minuses; global flip f -> -f lets us
assume k >= ceil((n-1)/2).  Within each row-0 block, permute to sort
row 1 descending.  Every signing is equivalent under permutation /
global flip to one in exactly one of these classes, and H is
invariant under both, so infeasibility in every class is complete.

Exactness chain (see README):
  H(2..5)=1   witness + H>=1 (a 2-subset has |sum|=1)
  H(6)=3      witness T=3; T=2 infeasible (all classes); also brute
              force in verify.py
  H(7..9)=3   witnesses T=3; monotonicity H(n+1)>=H(n)
  H(10)=5     witness T=5; T=4 infeasible (all classes, solver-trusted)
  H(11)=H(12)=5  witnesses T=5; monotonicity
Monotonicity: restricting a signing on n+1 vertices to n of them
shows H(n) <= H(n+1).

Writes results.json and witnesses.txt.  Run with nice -n 10.
"""
import itertools
import json
import time

import numpy as np
from scipy import sparse
from scipy.optimize import Bounds, LinearConstraint, milp

CLAIMED = {2: 1, 3: 1, 4: 1, 5: 1, 6: 3, 7: 3, 8: 3, 9: 3,
           10: 5, 11: 5, 12: 5}


def worst_imbalance(n, f):
    worst = 0
    for sz in range(2, n + 1):
        for X in itertools.combinations(range(n), sz):
            s = sum(f[p] for p in itertools.combinations(X, 2))
            worst = max(worst, abs(s))
    return worst


def feas(n, T, k=None, tl=600):
    """Return witness dict f, None if infeasible, 'unknown' on timeout.
    k=None: no row-0 fixing (only row 0 sorted descending)."""
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {p: t for t, p in enumerate(pairs)}
    P = len(pairs)
    fixed = {}
    ineq = []
    if k is not None:
        for j in range(1, n):
            fixed[idx[(0, j)]] = 1 if j <= k else 0
        for block in (list(range(2, k + 1)), list(range(k + 1, n))):
            for a, b in zip(block, block[1:]):
                ineq.append((idx[(1, a)], idx[(1, b)]))
    else:
        for j in range(1, n - 1):
            ineq.append((idx[(0, j)], idx[(0, j + 1)]))
        fixed[idx[(0, 1)]] = 1
    subsets = [set(X) for sz in range(n, max(1, n - 3), -1)
               for X in itertools.combinations(range(n), sz)]
    seen = {frozenset(s) for s in subsets}
    t0 = time.time()
    rounds = 0
    while True:
        rounds += 1
        rows, lb, ub = [], [], []
        for X in subsets:
            ps = [idx[p] for p in itertools.combinations(sorted(X), 2)]
            r = np.zeros(P)
            for p in ps:
                r[p] = 2.0
            rows.append(r); lb.append(-np.inf); ub.append(T + len(ps))
            rows.append(-r); lb.append(-np.inf); ub.append(T - len(ps))
        for a, b in ineq:
            r = np.zeros(P); r[a] = 1; r[b] = -1
            rows.append(r); lb.append(0); ub.append(np.inf)
        lo = np.zeros(P); hi = np.ones(P)
        for p, v in fixed.items():
            lo[p] = hi[p] = v
        res = milp(np.zeros(P),
                   constraints=LinearConstraint(
                       sparse.csr_matrix(rows), lb, ub),
                   integrality=np.ones(P), bounds=Bounds(lo, hi),
                   options={"time_limit": tl, "mip_rel_gap": 0.0})
        if res.status == 2:
            print(f"  n={n} T={T} k={k} INFEASIBLE rounds={rounds} "
                  f"cuts={len(subsets)} time={time.time()-t0:.1f}s",
                  flush=True)
            return None
        if res.status != 0:
            print(f"  n={n} T={T} k={k} status={res.status} "
                  f"{res.message}", flush=True)
            return "unknown"
        x = np.rint(res.x).astype(int)
        f = {p: 2 * int(x[idx[p]]) - 1 for p in pairs}
        bad = []
        for sz in range(2, n + 1):
            for X in itertools.combinations(range(n), sz):
                s = sum(f[p] for p in itertools.combinations(X, 2))
                if abs(s) > T and frozenset(X) not in seen:
                    bad.append(set(X))
        if not bad:
            w = worst_imbalance(n, f)
            assert w <= T, (w, T)
            print(f"  n={n} T={T} k={k} FEASIBLE worst={w} "
                  f"rounds={rounds} time={time.time()-t0:.1f}s",
                  flush=True)
            return f
        for X in bad[:2000]:
            subsets.append(X)
            seen.add(frozenset(X))
        if time.time() - t0 > tl:
            print(f"  n={n} T={T} k={k} TIMEOUT in cutting planes",
                  flush=True)
            return "unknown"


def rows_of(n, f):
    return ["".join("+" if f[(min(i, j), max(i, j))] > 0 else "-"
                    for j in range(n) if j != i) for i in range(n)]


def main():
    results = {}
    wit_lines = []
    for n, T in CLAIMED.items():
        print(f"H({n}) witness search T={T}", flush=True)
        f = feas(n, T, k=None, tl=900)
        assert isinstance(f, dict), (n, T, f)
        w = worst_imbalance(n, f)
        results[n] = {"H": T, "witness_worst": w}
        wit_lines.append(f"n={n} H={T} worst={w} rows: "
                         + " ".join(rows_of(n, f)))
    for n, T in [(6, 2), (10, 4)]:
        print(f"H({n}) lower bound: T={T} infeasibility, all classes",
              flush=True)
        for k in range((n + 1) // 2, n):
            r = feas(n, T, k=k, tl=900)
            assert r is None, (n, T, k, r)
        results[n]["lower_bound_proof"] = \
            f"T={T} infeasible in every symmetry class (HiGHS)"
    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    with open("witnesses.txt", "w") as fh:
        fh.write("\n".join(wit_lines) + "\n")
    print("H(2..12) =", [CLAIMED[n] for n in range(2, 13)])
    print("SOLVE DONE")


if __name__ == "__main__":
    main()
