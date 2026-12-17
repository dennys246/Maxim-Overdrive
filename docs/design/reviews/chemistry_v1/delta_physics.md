# Delta round 1, Physics and resolution lens: phase1/chemistry-v1, fold 8f0f176..b5b1a64

Reader: Physics. Diff: `git diff 8f0f176..b5b1a64` (31afc91, 75e598b, 4c0e158, b5b1a64). Everything was run in a
`git archive` export of b5b1a64 with the worktree's venv (`simcore` confirmed importing from the export). Probe scripts
are `<scratchpad>/delta1/phys_scripts/k1.py` to `k8.py`. Anything from memory is marked **(memory)**.

## Summary

0 BLOCKER, 1 SHOULD-FIX, 3 NIT new. Of round 1's ten: 6 fixed (P1, P2, P4, P5, P9 in part, P10), 4 deferred (P3 by the
owner's ruling, P6, P7, P8 as the author's NIT calls, each with a trigger).

The Kirchhoff closure is right and is FDS's P.3/P.4. My round-1 case now closes at 604,000 J/kg at 600 K and refuses
550,000. I checked it against an independent route sum at four reference temperatures and through a species with
a RAMP c. P2's weighting gives the exact drop at n = 1, 0.5 and 0. P4's gate no longer refuses full-rank sets. P5 is
refused. The R5 numbers for PMMA1 reproduce: 0.2297 K at 298.15 K, and a pass only at or below 283.14 K.

The new defects are small:
- **DP1:** the solved-yield precision floor refuses a valid chemistry or admits it depending on the reactions' names.
- **DP2:** O190's title, the decisions index and the review README still say "per residue". R5 reversed that.
- **DP3:** one known gap quotes a conditioning margin for a check the fixture no longer reaches.
- **DP4:** the P3 gap's first closing trigger can't observe the case it closes.

## Status of round 1 (reviewer-set, read from the tree at b5b1a64)

| Id | Sev | Status | Basis |
|---|---|---|---|
| P1 | SHOULD-FIX | fixed | `fuel_closure.heats_close` solves Σy·h_p − h_r = ΔH − (Σy·S_p(T) − S_r(T)), with S_i = ∫c_i from T∞,max+δ and T each move's own temperature. That is FDS TRG P.3/P.4 with the reference absorbed into the constants. `k1.py`: the wax→vapour direct move closes at 604,000.000 (600 K), 637,333.33 (500 K), 709,300 (330 K) and 557,333.33 (800 K), each from a route sum written independently of `sensible_j_kg` (vapour RAMP integrated numerically). 550,000 is refused at all four. `k7.py`: a second pyrolysis at 500 K closes at 4e5 + 71,833.3, the species' c included, and the 2-move cycle refuses at +101 J/kg and admits at +99 (100 J/kg = 2 × 50, as P10 predicts). Species now carry c; §5.1 says a cycle needs one `derived` heat. |
| P2 | SHOULD-FIX | fixed | `_truncated` weighs w^min(n,1). `k3.py`: board wax at w = 0.20495, tuned to a bound of 2.5e-5. The exact layer-normalised drop is 2.500e-5 at n = 1, 0.5 and 0. At 2.9e-5 every n is refused. At n = 2 the bound is 5× loose, which is conservative. §4.2 states the 6.7.7-form law, so `a_per_s` in 1/s is consistent with it. A 6.11-form A with n ≠ 1 must be converted on transcription, and no text says so (folded into DP4's note on transcription traps, NIT). |
| P3 | SHOULD-FIX | deferred (owner, O190 R5) | Per object, each reactant at its largest share. The burnt-out case is the known gap `cutoff-heat-bound-is-per-kilogram-of-the-object`. Its numbers check (`k4.py`): k(298.15) = 1.8748e-7 /s, k·t = 2.812e-4, 0.2297 K per kg of pure PMMA1, 0.00804 K at w = 0.035, pass threshold 283.139 K. The author's correction is right: k rises with T_cut, so a higher cutoff can't rescue a per-remainder bound. The fixture case (char, k·t = 1e-6, 6e7 J/kg): 0.4 × 60/1000 = 0.024 K, against 0.06 K on pure char; confirmed. Trigger: see DP4. |
| P4 | SHOULD-FIX | fixed | `_conditioned` runs only when rank < moves, against ‖b‖₂. `k2.py`: the full-rank pair is admitted at s = 1e-7, 1e-9 and 1e-13 (the last below the rank cut, then gated and admitted). An exact 3-move cycle is admitted with κ = 1.93. The fixture never reaches the check now (`k6.py`). |
| P5 | SHOULD-FIX | fixed | `Feeds.liquids_reached` follows reactions to melts at any depth. `k5.py`: my round-1 case (pyrolysis yielding 0.1 wax) is refused `retention_cap`, "its skeleton's cellulose_like can become wax_liquid_like". Loadings are sized at the least dense liquid they can reach, which is conservative, since a liquid's mass is at most what made it. |
| P6 | NIT | deferred (author) | Trigger: 6.1's node-halving test (fire_solid §6), as the README records. Unchanged code. |
| P7 | NIT | deferred (author) | `k2.py`: at y = 1e-6 a solved H of −2.9e-6 is still stored, and −4.75e-6 at y = 6.1e-7. The cap of 5e-6 the README states is right. fire_model §9.1 still reads "a solved negative" is refused. Trigger: the first reader of a solved composition (6.1's gas ledger, §5.4). |
| P8 | NIT | deferred (author) | Trigger: a shipped RAMP falling with T. The Hess tolerance's c_min now also reads one temperature. Same trigger. |
| P9 | NIT | fixed in part | c ≥ 100 J/(kg K), and RAMP points are held to it, so the kJ slip in c is caught. Still uncaught: a RAMP or `heat_reference_k` written in °C (FDS's RAMP T), and a heat in kJ (1740 for 1.74e6). With Kirchhoff, a °C reference shifts each sensible term by 273.15·Δc, silently. A residual NIT, kept here rather than as a new finding. |
| P10 | NIT | fixed | §5.1: "an m-move cycle within m times that". Confirmed at m = 2 (`k7.py`) and m = 3 (`k1.py`, +60 admitted on a 150 J/kg cycle bound). |

## New findings

### DP1 SHOULD-FIX. src/simcore/core/fuel_closure.py::atoms_close / _solved: the precision floor makes admission depend on a reaction's name

The fixpoint solves each name from the first move, in iteration order (reactions sorted by name, then transitions),
that leaves it the only unknown. The fold's floor then refuses that move if its yield of the name is below 6e-7, even
when a later move would solve the name to full precision.

**Failure scenario (run, `k8.py`).** Species `s` is solved. Two reactions of `a` yield it, one at 1e-7 and one at 0.5.
- With the trace reaction named `a_trace`, the chemistry is refused: "s's yield 1e-07 solves it only to 3e-05".
- Renamed `z_trace`, the same chemistry is admitted, with s = {C: 1.0}.

The refusal is loud and at load, so no state is corrupted. But the check claims to refuse an imprecisely solvable
composition, and this one is precisely solvable.

**Fix (unverified).** In each pass, solve a name from the move with the largest |coefficient| among those that leave
it the only unknown. Or apply the floor only when no move can solve the name more precisely. Add a test with both
name orders.

### DP2 NIT. docs/design/decisions/boundaries/O190-chemistry-v1-review-rulings.md (title), docs/generated/decisions_index.md, docs/design/reviews/chemistry_v1/README.md ("Round 1" paragraph): the ruling's title says "the heat bound is per residue"

R5 in the body reverses this to per object, and so does the code. But the title still says "per residue", and so does
the index row generated from it. The README's round-1 paragraph also still reads "P3's bound is per residue". A reader
of the index, the usual entry point, gets the reversed ruling. Fix: retitle O190 and regenerate the index
(`scripts/records.py index`). Fix the README line. The NIT grading is for physics impact; for records accuracy the
Wire lens may rank it higher.

### DP3 NIT. docs/known_gaps/hess-admission-near-its-bounds-depends-on-the-machine.md: a stale margin for a check the fixtures no longer reach

The gap says the fixtures sit with "conditioning at 1.4×10⁻⁸ of its bound". After P4's gate, the fixture's moves have
rank 3 = moves, so `_conditioned` is never called. I measured zero calls (`k6.py`). The residual is now 4.66×10⁻¹²
of 50 J/kg, not the 3.5×10⁻¹² quoted; both are rounding, but the gap cites the pre-fold value as "the reviewer's
measurement". Truncated mass is 0.01351 of its cap, confirmed. The heat bound's margin, 0.0031 of 0.05 K, isn't
quoted. Fix: replace the conditioning clause with "not reached (no cycle)", update the residual, and add the heat
margin.

### DP4 NIT. docs/known_gaps/cutoff-heat-bound-is-per-kilogram-of-the-object.md (`closes_at`): the first trigger can't observe the case

The gap closes "when 6.1's §4.6 runs measure the truncation error against FDS on the PMMA sets". Those runs are cone
exposures graded at 300 s at 25 kW/m² **(memory, for the exposure; fire_solid §4.6)**. No node in them burns out and
then cools below T_cut, which is the only case the gap describes. So that trigger would close the gap without ever
exercising it. The second trigger, a source that grades a burnt-out remainder, is the real one. Fix: drop the first
trigger, or name a run that cools a burnt-out node (an extinguished sample left 1,500 s at ambient). Alongside it,
one sentence in §5.1 on FDS transcription units would close P9's residual and P2's A convention: RAMP T in °C, c and
ΔH in kJ, and A_new = A_old/ρ_s0^(n−1).

## What I checked and found right

- **Kirchhoff algebra.** `_carried` = Σ coef·S(n, T_move), with the reactant at −1. That gives Σy·S_p − S_r, moved to
  the right-hand side with the right sign. A different reference temperature changes each S_i by a per-name constant,
  which the h_i absorb, so admission doesn't depend on it beyond ‖b‖ in the κ check, which is only reached with a
  cycle. Sensible terms extrapolate a solid's c above its melt, the standard Kirchhoff path, as FDS integrates c_p
  over the whole range **(memory)**.
- **`Ramp.integral`.** The trapezoids are exact for piecewise-linear segments: flat extension below the first point
  (negative below it) and above the last, antisymmetric. The test's values match hand arithmetic.
  `Chemistry.sensible_j_kg` gives c·ΔT for a constant.
- **Test 690's 500 K case** computes its expected value with `sensible_j_kg` itself, so on its own it is circular.
  My independent route sum agrees (637,333.33), and the 600 K exact assertion plus the ramp tests anchor it. No
  finding.
- **Precision floor.** ATOM_TOLERANCE/AUTHORED_RELATIVE_ERROR = 3e-12/5e-6 = 6e-7. 5.9e-7 is refused, 6.1e-7 admitted,
  and a subnormal 1e-300 is refused coded (`k2.py`).
- **Pools.** A melt joins its solid and liquid (union by name). A reaction into its own pool keeps the mass. A pool on
  or after a cycle reads 1, which is conservative. The wax pool's share at the board's max corner is 0.20495, as in
  round 1. c̄ is the least c over every component with w > 0, liquids included.
- **Fixture values.** The species c values (volatiles 1500, water 1900, vapour 1600→2000 over 300 to 900 K) are
  plausible gas-phase magnitudes **(memory)**. Pyrolysis is not in a cycle, so its 600 K reference changes no
  admission. By my estimate it sits below the fixture kinetics' 10 K/min peak (about 646 K, a Kissinger estimate), but
  any stated reference is legal under P.3/P.4, and the data are synthetic.
- **§4.2 and §5.1 text** match the code as built: w^min(n,1), the per-object heat and c̄ at T∞,max+δ, the Kirchhoff
  closure, the floor, the m-move bound, and κ only with a cycle against ‖ΔH‖₂. That norm is strictly of b, ΔH minus
  the sensible terms; it is conservative either way.
- **Fixture margins** (`k6.py`): stick 0.0135 and 0.0031 of the mass and heat caps; board 0.0108 and 0.0025.
