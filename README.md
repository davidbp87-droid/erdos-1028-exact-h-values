# Erdős problem #1028 — exact H(n) for 2 ≤ n ≤ 12 (finite partial)

David Balsa <davidbp87@gmail.com>

## Claim (finite partial only)

For a signing f of the pairs of {1,…,n} by ±1, let

  H(n) = min_f max_{X ⊆ {1,…,n}} | Σ_{x<y, x,y∈X} f(x,y) |.

We compute exactly

  H(2),…,H(12) = 1, 1, 1, 1, 3, 3, 3, 3, 5, 5, 5,

with explicit witness signings in `witnesses.txt`. This is a finite
table only. It does not solve Erdős problem #1028, gives no asymptotic
improvement, and is not prize-eligible. H(13) is not claimed (the
T=5 feasibility search did not close in budget).

## Problem and prior work (declared)

Erdős (1963) showed n/4 ≤ H(n) ≪ n^{3/2} (in eventual form; the
December 2026 Lean note records n ≤ 4H(n) for n ≥ 6 and H(5) ≤ 1 via
the pentagon colouring); Erdős–Spencer (1971) showed H(n) ≫ n^{3/2},
so H(n) = Θ(n^{3/2}). December 2026 openagentswarms/Palomar Lean
formalisations of the classical bounds were located (explicit
n^{3/2} ≤ 86H(n) for n ≥ 2, H(n) ≤ 5n^{3/2}); they give no exact small
H(n) table. No EPAD submission and no Zenodo/DataCite record for exact
H(n) values was located in searches dated 2026-12-26; OEIS searches by
description and by the computed values 1,1,1,1,3,3,3,3,5,5 (with
signing/imbalance terms) located no matching sequence (hits were
unrelated OEIS entries and b-files, inspected 2026-12-26). A negative
search is not a priority proof; small values may well be known to
specialists or derivable from the classical bounds.

## Method

Exactness chain:
- H(n) is nondecreasing in n (restrict a signing to n−1 vertices).
- Witnesses (`witnesses.txt`, checked literally by `verify.py` over
  all subsets) give H(5) ≤ 1, H(9) ≤ 3, H(12) ≤ 5, hence the upper
  halves of the table by monotonicity. Witnesses are unconditional.
- H(n) ≥ 1 for n ≥ 2 (a single pair has |f| = 1). H(6) ≥ 3 is proved
  by brute force over all 2^15 signings in `verify.py`, and
  independently by MILP infeasibility in `alt_verify.py`.
- H(10) ≥ 5 is the one solver-trusted step: `solve.py` proves
  T = 4 infeasible by MILP (HiGHS via SciPy) with cutting planes
  (subset inequalities added only when violated; infeasibility of the
  cut-relaxed problem implies infeasibility of the full problem) in
  every symmetry class. Symmetry: permute vertices so row 0 has k
  pluses then minuses, use the global flip f → −f to take
  k ≥ ⌈(n−1)/2⌉, and sort row 1 descending inside each row-0 block;
  H is invariant under permutation and global flip. Classes
  k = 5,…,9 all infeasible (hardest k=5: 26 rounds, 318 cuts,
  ~103 s; see `solve.log`).

So, modulo trusting HiGHS infeasibility for n=10, T=4, the table is
exact. Everything else is checked by elementary code.

## Files

- `solve.py` — witness search (cutting-plane MILP) + lower-bound
  infeasibility runs; writes `results.json`, `witnesses.txt`.
  Reproduce: `nice -n 10 python3 solve.py` (about 4–5 minutes).
- `solve.log` — log of the run that produced the packaged data.
- `results.json`, `witnesses.txt` — claimed values and signings
  (each row lists signs to the other vertices in increasing order,
  omitting self).
- `verify.py` — stdlib-only verifier: literal worst-imbalance check
  of every witness over all subsets, brute-force H(n) for n ≤ 6,
  monotonicity, and negative controls (all-plus signing, flipped
  first row, truncated witness — all must be rejected).
- `alt_verify.py` — independent second implementation: full-subset
  MILP encoding (one inequality pair per subset, no cutting planes,
  no symmetry-class split) re-deriving n=6 T=2 infeasible, n=9 T=3
  feasible, n=10 T=5 feasible. It does not re-derive the n=10 T=4
  infeasibility (that encoding did not close it within 120 s in
  piloting); this limitation is declared, see ADVERSARIAL.md.
- `run.sh` — `python3 verify.py && python3 alt_verify.py`
  (clean-copy test entry point; does not rerun the full solve).
- `ADVERSARIAL.md`, `SUBMISSION`, `SHA256SUMS`.

## Authorship and disclosure

Signed: David Balsa <davidbp87@gmail.com>. Publication consent: yes.
This package was produced with AI assistance (Muse Spark 1.3).
David authorised the work but did not personally check the
mathematics. No human peer review. Local package only: not published
and not emailed as of 2026-12-26.
