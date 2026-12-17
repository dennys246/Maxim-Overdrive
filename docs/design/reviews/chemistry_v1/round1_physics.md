# Round 1, Physics and resolution lens: phase1/chemistry-v1 at 6d2edec

Reader: Physics. Diff: `origin/main...HEAD` (3d1f59f..6d2edec). Everything below was run in a `git archive` export
of HEAD with the worktree's venv (`simcore` confirmed importing from the export). Probe scripts are in
`<scratchpad>/review1/scripts/p1.py` to `p6.py`. FDS facts are from FDS 6.11.1's own Technical Reference Guide and
User's Guide (the PDFs in the `_tools/fds-6.11.1/Documentation` install), read with `pdftotext`. Anything from
memory is marked **(memory)**.

## Summary

0 BLOCKER, 5 SHOULD-FIX, 5 NIT.

The atom closure is sound, and its 3e-12 holds up under the error model the comment states. The Hess equation and its
sign match FDS. The truncation constants trace to their sources (5.74% is confirmed from the 25R1 devc CSV). The
problems are in what the closure and the bounds leave out:
- **P1:** the Hess check ignores the temperature dependence of heats (Kirchhoff). FDS's own energy closure includes
  it. The check therefore refuses thermodynamically consistent data and admits inconsistent data.
- **P2:** the w·k·t truncation bound is only an upper bound for n ≥ 1.
- **P3:** the temperature bound divides by the object's initial mass, but the heat lands in what is left of a node.
- **P4:** the κ bound refuses cycle-free sets whose residual cannot move.
- **P5:** the retention cap misses components that reactions make and that then melt.

None of these is on the shipped path, because the shipped chemistry is empty. P1 to P3 are errors in contract text
that this branch writes into fire_solid §4.2 and §5.1. They should fold or get a ruling now, not wait for 6.1, which
will read them.

## Findings

### P1 SHOULD-FIX. src/simcore/core/fuel_closure.py::heats_close (and fire_solid §5.1 "Closure"): Hess closure without Kirchhoff, and no reference temperature for ΔH

**What the code does.** It solves Σy·h_p − h_r = ΔH with one constant h per name, and every ΔH is taken at face
value. A latent heat is stated at its transition's `t_k`. A heat of reaction has no stated temperature at all.

**Why that is wrong.** Two routes that meet at different temperatures differ by ∫Δc dT. FDS 6.11.1 TRG §P.2
(eqs. P.3, P.4) defines H_r at the reaction's reference temperature T_R, the temperature of peak rate, as
h(T_R) = h_ref + ∫c_p dT. FDS solves the same linear system for h_ref, but with the ∫c_p terms on the right-hand
side. The repo's version drops them.

**Failure scenario (run, `p2.py`).** Take the fixture's wax (c 2100), which melts at 330 K to its liquid (c 2300),
and the liquid, which boils at 600 K. Add a direct reaction from wax to vapour.
- The energy-consistent heat at 600 K is 2e5 + 3.5e5 + 200 × 270 = 604,000 J/kg. It is **refused**
  (`heat_balance`, "18000 J/kg past what closes").
- At 500 K it is 584,000 J/kg, also refused.
- The inconsistent 550,000 J/kg is **admitted**.

So an author facing the refusal would "fix" the data into a 54 kJ/kg error, about 54 K per kg of char-like c, which is
1,000 times the 50 J/kg tolerance.

**Related gaps in the same contract:**
- Species carry no c_p, so fire_solid §5.4's ledger term `pyrolysate_out` ("gas products at their temperature") and
  any Kirchhoff correction through a gas product can't be evaluated from the v1 file.
- 50 J/kg is below the citation precision of real heats. FDS's PMMA1 and PMMA2 are 1740 and 914 kJ/kg, which is
  ±500 J/kg each. Any cycle in cited data therefore needs one heat `derived` from the others. The contract should
  say so, as it does for `solved` compositions.

**Fix (unverified).** fire_solid §5.1 states the temperature at which each ΔH is given: per reaction, a `t_ref_k`
with provenance, or FDS's peak-rate T_R. Latent heats stay at `t_k`. The solve takes each move's row as
Σy·(h_p,ref + ∫c_p) − (h_r,ref + ∫c_r) at that temperature, as FDS's P.3/P.4 do, with species c_p added to the format
or species kept out of cycles. Alternatively, record a ruling that Phase 1 forbids cycles and two-route sets
altogether, which removes the need for the check.

### P2 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::_cuts_negligible (fire_solid §4.2's Σw·k(T_cut)·t): the bound holds only for n ≥ 1

**The flaw in the docstring's argument.** The docstring says "(rho/rho0)^n <= 1, so a component loses at most k·t of
its own mass". §4.2's rate law is r = A·(ρ_s/ρ_s0)^n·ρ_s0·e^(−E/RT). FDS's ρ_s0 is the **layer's** initial density
(FDS User's Guide 6.11.1, footnote to eq. 9.2; also this repo's own review EX-N3). With Y = ρ_i/ρ_s0 ≤ w, the loss
is ≤ k·Y^n·t, and Y^n ≤ w only when n ≥ 1. The premise (ρ/ρ0)^n ≤ 1 only gives k·t of the **object's** mass, with
no w at all. Under-estimate factor: w^(n−1).

**Failure scenario (run, `p3.py`).** A wax reaction on the board at the max-wax corner (w = 0.205), tuned so the
bound reads 2.5e-5, is admitted at every n. The exact depletion under layer normalisation drops:
- n = 1: 2.5e-5 (correct);
- n = 0.5: 5.52e-5, 1.92× the 2.87e-5 cap;
- n = 0: 1.22e-4, 4.25× the cap.

The schema admits n ∈ [0, 10].

**Underlying ambiguity.** FDS 6.11.1, the oracle §4.6 names, no longer uses this form. Its rate is ρ_s,i^n·A·e^(…),
with A in (kg/m³)^(1−n)/s (TRG eq. 7.34; User's Guide footnote: A_new = A_old/ρ_s(0)^(n−1)). So §4.2's law,
`a_per_s`'s "1/s" units and this bound all agree with FDS only at n = 1. The point predates this branch, but the
branch builds a new bound on it.

**Fix (verified on `p3.py`'s case).** Weight each term by w^min(n,1) instead of w. That gives 5.52e-5 at n = 0.5 and
1.22e-4 at n = 0, matching the exact drop. Also record which A convention `a_per_s` uses for n ≠ 1 (the 6.7.7 form
or the 6.11 form) and give its units accordingly, or restrict n to 1 until a set needs more.

### P3 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::_cuts_negligible (Σw·|ΔH|·k·t/c̄): heat per initial kilogram, read as a temperature of the remaining kilogram

**The flaw.** The temperature bound divides the truncated heat per kg of the object's *initial* mass by c̄. A node
that has burnt out and cooled below T_cut holds only its residue, so the same heat lands on a fraction of the mass.
For n ≥ 1 under layer normalisation, the heat per current kg is ≤ Σ k·t·|ΔH| (with no w), not Σ w·k·t·|ΔH|.

**Failure scenario (run, `p4.py`).** A cut char reaction (k = 3e-8 /s, ΔH = −2.7e6 J/kg, char-oxidation-like) is
admitted by the catalogue. The bound reads 0.030 K for the stick (w = 0.25) and 0.039 K for the board. A fully
pyrolysed stick node is all char, and there the truncated heat is **0.12 K, 2.4× the 0.05 K cap**.

**Consequence of the obvious fix (owner decision).** The obvious fix is to drop w, or to use each reactant's largest
share of the *remaining* mass. With w dropped, the known gap's own PMMA1 example fails at a 298.15 K cutoff:
k·t·|ΔH|/c = 2.81e-4 × 1.74e6 / 2130 = 0.23 K. That bites only if PMMA1 can be most of a node's remaining mass. At
600 K PMMA2's k (0.97 /s) exceeds PMMA1's (0.36 /s), so PMMA1 can be enriched. A per-remaining-mass share is the
honest quantity. Unverified beyond these numbers.

### P4 SHOULD-FIX. src/simcore/core/fuel_closure.py::_conditioned: the κ bound refuses cycle-free sets whose residual cannot move

**The flaw.** The docstring says a yield error of 1e-12 "can move a heat by κ times that relative error". That
bounds the enthalpies h, which, as the module says, no check reads. The checked quantity is the residual b − Ah. When
the moves are linearly independent (no cycle, rank = number of moves), the residual is identically zero for any b and
any small perturbation of A. **(memory)** For full row rank, Golub and Van Loan's residual bound (Thm 5.3.1) has
min(1, m − n) = 0.

**Failure scenario (run, `p1.py`).** Take two reactions x→y and x→(1−s)y + s·z with equal heats, s = 1e-9.
- Rank 2, residual 5.8e-11 J/kg. With yields perturbed by 1e-12 it is still 5.8e-11. Yet the pair is **refused**:
  κ = 2.31e9.
- With s = 1e-7, the same pair is admitted with ΔH differing by 1e4 J/kg, which implies a y→z heat of 1e11 J/kg. So
  the κ test catches neither the residual nor absurd near-cycles. It is a refusal on κ alone.

The test's comment "about 1.4/split" is also wrong: measured κ = 2.31/split. Both cases still sit on their sides
(9.2 vs 924 against 50 J/kg).

**Fix (unverified).** Apply `_conditioned` only when `keep.sum() < len(moves)`. When a left null space exists, a
yield perturbation rotates it by about ε·κ, and the residual moves by about ε·κ·‖b‖. Use ‖b‖₂, not max|b|, which
can be √m smaller. Correct the comment.

### P5 SHOULD-FIX. src/simcore/core/fuel_catalogue.py::_melts_retained: a component that a reaction makes and that then melts is never checked

**The gap.** The skeleton-melt refusal and the void check read only `recipe.components` and the loadings at
insertion. `largest_fractions` already follows reactions to their products, but the retention cap doesn't.

**Failure scenario (run, `p5.py`).** Give pyrolysis_like a 0.1 yield of `wax_like`, which melts. The catalogue
admits it: largest fraction 0.1 of the stick, liquid 0.077 m³ per m³ of bulk. That fits this void (0.6), but no rule
looked. A lower void, or a larger yield, drips without a refusal, against fire_model §2.3's "refused at authoring".

**Fix (unverified).** Either refuse a reaction yielding a component that melts (as the skeleton rule does), or add
each product's largest fraction × bulk / ρ_liquid to the corner volume.

### P6 NIT. src/simcore/core/fuel_catalogue.py::first_node_m, _nodes_reach: what the node rule does and doesn't cover

The reach check is right as written: depth is the full slab thickness or the rod radius; it uses the least α over
components and loadings; each component is taken at its own density. The 13 mutations in e8c9394's message cover it,
and the fixture numbers check: α = 1.03e-7, 5.56e-8, 1.32e-7; reach 82 and 61 mm. What it misses:
- **"Least α" covers components only, not temperature.** Cellulose's c ramp makes α fall 1.77× by 600 K, so the first
  node there is 0.75× the rule's. That matches FDS, but it is not "conservative" over T as the commit message suggests.
- **Density convention.** A component's own (skeleton) density with a published bulk k gives an α smaller by
  1/(1 − void), and a first node √(1 − void) of FDS's layer value (0.63× at void 0.6). That is safe for reach, but
  §4.6's "same layout" holds only for void-free sets such as PMMA. FDS uses one layer mixture (TRG eq. 7.28), not a
  minimum, so a trace loading with low α resizes the whole object's nodes.
- **Stretch direction.** FDS stretches from both faces to mid-depth (User's Guide 6.11.1 §8.3.8). Here it is one
  way. The two layouts coincide only at stretch 1, the verification setting.
- **Interior resolution.** Reach-only admits stretch up to 10. The stick's 12th node at 1.5 is 27.7 mm, wider than
  its own 20 mm radius. Interior resolution is left to 6.1's node-halving test (fire_solid §6), which is fine if
  that test is named as the guard.

### P7 NIT. src/simcore/core/fuel_closure.py::_solved: small negative fractions are stored

The threshold is −ATOM_TOLERANCE/|c|. For a trace product at yield 1e-6, a solved composition of H = −2.9e-6 is
admitted and stored (run, `p6.py`). The mass involved is negligible (3e-12 kg/kg), but §9.1 says "a solved negative"
is refused. Either clamp sub-tolerance values to 0 or word the rule as "negative past the tolerance".

### P8 NIT. chemistry.py::_balances_close and fuel_catalogue.py::_cuts_negligible: c read at one temperature

c_min and c̄ are taken at T∞,max + δ. A RAMP that falls with T (allowed) makes both non-conservative. The minimum
over a ramp's points is exact for a piecewise-linear, flat-ended ramp, and cheap.

### P9 NIT. chemistry.py::_QUANTITIES, RAMP: unit traps on FDS transcription

FDS writes RAMP temperatures in °C (`KPM_CP` T = 26.85) and specific heat and heats of reaction in kJ (2.13, 1740).
Here they are K and J. c and k have only a lower bound of 0 (open), so a kJ slip (c = 2.13 J/(kg·K)) is admitted.
A plausibility floor such as c ≥ 100 J/(kg·K) would catch it; no real condensed phase I know of is below about
110 **(memory)**. Alternatively, a sentence in §5.1 on transcription units.

### P10 NIT. fuel_closure.py module docstring and fire_solid §5.1: "each move within" admits a cycle's net heat up to ‖z‖²·tol

The tolerance is per move. A cycle z leaves each move Q·z_i/‖z‖², so a 3-move cycle closes at up to 150 J/kg and an
m-move cycle at up to m·50 J/kg. The test comments say this; fire_model §9.1's "a cycle … with net heat" reads as a
bound on the cycle. State the cycle bound in §5.1 if that is the intent.

## What I checked and found right

- **Atom balance.** ATOM_TOLERANCE = 3e-12 follows from the stated model: compositions are scaled by their sum
  error (≤ 1e-12) and weighted by 1 + Σy = 2, plus the yields' own 1e-12. Formulas convert to about 1e-16.
- **The fixpoint.** It solves each name from the first move that leaves it the only unknown. `_closes` then checks
  every move, overdetermined ones included. Two-unknown and unreached-solved refusals are correct. The solved sum
  equals 1 by construction. The negative check scales correctly with |c|, apart from P7.
- **Hess algebra.** Σy·h_p − h_r = ΔH with ΔH positive endothermic matches FDS (TRG eq. P.3; FDS PMMA's +1740
  kJ/kg). Latent heats enter as the melt's or evaporation's ΔH, and the reversible melt is one move. The
  least-squares residual is b's projection onto null(Aᵀ), so "residual 0" is exactly "no cycle of moves carries
  heat" (modulo P1 and P10).
- **Test thresholds.** The cycle tests (100 and 150 J/kg) are derived correctly. So are the temperature-bound
  threshold of 1.28e8 J/kg and the mass-bound cutoff of 442.20 K (recomputed: E/(R·ln(A·t/2.87e-5))).
- **Truncation constants.** Mass lost at 300 s is (7.32099 − 6.90074)/7.32099 = 5.740%, from the 25R1 devc CSV.
  2.87e-5 = 5e-4 × 5.74%. 0.05 K × 240 = 12 K. The 1500 s window against a 300 s grade is conservative by 5×.
- **Known gap.** PMMA1's numbers recomputed: k = 1.148e-7 and 1.875e-7 /s; 9.84e-6 of the mass; 0.0080 K.
- **Retention cap.** It uses liquid density for melted loadings and refuses a melting skeleton. The growing void
  under pyrolysis makes the insertion corner the worst case, except for P5.
- **RAMPs.** Linear between points and flat past the ends, as in FDS **(memory, for FDS's end behaviour)**.
- **Fixture values.** They are physically plausible: densities, paraffin latent heat about 2e5, liquid 780 kg/m³,
  c values. Bulk density 775.862 = 0.5/(0.8/1500 + 0.2/1800). The volatiles solve positive (C 0.338, H 0.071,
  O 0.592).
- **Numbers asserted by tests.** No test asserts an underived number, except the κ comment in P4.
