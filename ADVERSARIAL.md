# Adversarial checks — publish-1028 (2026-12-26)

Claim: H(2..12) = 1,1,1,1,3,3,3,3,5,5,5. Finite partial only.

## What could be wrong, and checks run

1. Witness does not attain the claimed bound.
   `verify.py` recomputes the worst |subset imbalance| over ALL
   subsets literally (stdlib only). All 11 witnesses pass with worst
   exactly the claimed value. Negative controls rejected: all-plus
   signing, first row flipped, truncated witness.

2. Lower bound H(6) ≥ 3 wrong.
   Brute force over all 2^15 signings in `verify.py`: H(6)=3.
   Independently, `alt_verify.py` (full-subset MILP, no cutting
   planes, no symmetry-class split) finds n=6, T=2 infeasible.

3. Lower bound H(10) ≥ 5 wrong — the solver-trusted step.
   `solve.py` cutting-plane MILP (HiGHS) reports T=4 infeasible in
   every symmetry class k=5..9 (solve.log). Attack surface:
   (a) symmetry classes might miss a signing — classes rest on
   permutation + global flip invariance of H and sorting row 1
   within row-0 blocks; each class fixes row 0's plus-count k and
   covers all signings up to those symmetries, and k ranges over
   all values ≥ ⌈9/2⌉=5, so the union covers every signing.
   (b) cutting planes might cut off feasible points — cuts are
   exactly the subset inequalities |Σ_{pairs∈X} f| ≤ T for violated
   X, which every feasible signing satisfies; infeasibility of the
   relaxed (subset of cuts) problem implies full infeasibility.
   (c) HiGHS itself could err — not independently excluded. The
   full-subset encoding in `alt_verify.py` did not close n=10, T=4
   within 120 s in piloting, so no second-solver confirmation of
   this step exists in the package. Declared in README.
   Consistency checks that do hold: alt encoding finds n=9, T=3 and
   n=10, T=5 feasible, matching the witnesses; the same cutting-plane
   code correctly finds T=5 feasible for n=10,11,12 (witnesses
   verified literally), so it is not trivially over-constraining.

4. Monotonicity misuse. H(n+1) ≥ H(n) by restriction to n vertices;
   used only in that direction (H(7..9)=3 from H(6)=3 + witnesses
   ≤3; H(11)=H(12)=5 from H(10)=5 + witnesses ≤5). Parity note:
   subset imbalance has the parity of C(|X|,2); values 1,3,5 are
   consistent with no signing attaining an even bound below them
   being needed — the T=4 infeasibility already covers T=3.

5. Novelty overclaim. Searches dated 2026-12-26 (EPAD, Zenodo/
   DataCite, OEIS by description and by values 1,1,1,1,3,3,3,3,5,5)
   located no exact table; December 2026 Lean formalisations of the
   classical bounds are declared. Small H(n) may be known to
   specialists; package claims only the computed table with
   witnesses, not priority.

6. H(13) deliberately not claimed: T=5 cutting-plane search ran
   10 rounds / 1367 cuts / ~167 s in piloting without closing.

## Clean-copy test

Copy of the package in a fresh directory, `./run.sh`
(verify.py + alt_verify.py): result recorded in the batch file
`batch-2026-12-26-n4.md`. Full reproduction:
`nice -n 10 python3 solve.py` (~4–5 min; packaged solve.log).
