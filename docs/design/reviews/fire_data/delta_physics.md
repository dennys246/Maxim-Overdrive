# Step 6.0a delta: Physics and resolution lens

Diff read: `git diff ad1d093 7c1345a` on `phase1/fire-data`. Probes ran with the worktree's `.venv`,
`PYTHONDONTWRITEBYTECODE=1`, scripts under the review scratchpad (`review60a/delta_physics/p1_bulk.py` … `p6_tcut.py`).
The end-to-end probes build `FuelCatalogue` and `Chemistry` through `tests/test_fuel_catalogue.py`'s own helpers, from
the synthetic fixtures, with one field edited per case. FDS's convention was checked against the FDS User Guide PDF
and the MaCFP PMMA input (`pmma_25R1.fds`) in the repository's `_tools` worktree.

## Status of round 1's Physics findings (set by this reviewer, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| P1 varied loading's written value unchecked | **fixed** | `fuel_catalogue.py::_variants_hold` refuses a written loading that differs from its variant's default (`variant_bounds`, field `loadings`). Because default ∈ [min, max] and the volume is linear and increasing, the corner check now covers the written value too. Test `…written 460.0` |
| P2 bulk tolerance derivation | **open** | The structure is now right: one term for bulk, `void/(1−void)` for the void, 2 for the harmonic mean. But the per-value error constant is wrong by 10×, so correctly written six-figure recipes are still refused. New finding D1 |
| P3 T_cut not held to its definition | **fixed** | `chemistry.py::Reaction._cuts_only_a_negligible_rate`, in log space, one-sided. Edges probed below. Two NITs (D4) and one design consequence (D2) |
| P4 n ≤ 100 overflows the exact update | **fixed** | n ≤ 10: `x^(1−n)` overflows only below 5.6e-35, far under any burnout fraction. The "past every published set" claim is uncited (D5, NIT) |
| P5 heat-of-reaction sign and basis | **fixed** | Units `J/kg reactant`, positive endothermic, in `REACTION` and fire_solid §5.1. Verified against the FDS User Guide: "the amount of energy consumed, per unit mass of reactant … A positive value indicates that the reaction is endothermic." That is FDS's sign and basis. FDS's unit is kJ/kg, and ours is J/kg as declared |
| P6 node cap vs node-sizing rule | **deferred** | Reason: needs v1's thermal properties (α). Trigger: chemistry v1, before 6.1. Listed in `docs/roadmap.md` (Phase 1 row 6, "the node-count check") and `docs/plans/checklists.md` |
| N1 loadings "per m³ of what" | **fixed** | `kg/m3 of bulk` on `loadings` and the variant bounds |
| N2 no rod kindle floor | **deferred** | Trigger 6.1b's `kindle`, in the README fold table |
| N3 micrometre rule only on max length and strip | **deferred in part, open in part** | Minimums are deferred to 6.0b (their first reader). The radius and width *maxima* (probe G3, a max radius of 1/300 m, accepted) are not covered by that trigger or by any fold text. Low stakes: they feed only the surface check, which is a float comparison |
| N4 fuel tables' units hide K vs degC | **open** | The fold rewrote these rows for A-N1: the key moved into the type column and the units column is now `-`. `fuel_nodes`' temperature in K against the cell field's degC is still invisible in the registry. Neither fixed nor deferred in the fold table |
| N5 §4.2's normalised ρ/ρ₀, unreserved Hess keys | **deferred** | Trigger 6.1, in the README fold table |

Counts: fixed 5 (P1, P3, P4, P5, N1); deferred 3 (P6, N2, N5); deferred in part and open in part 1 (N3); open 2 (P2,
N4); rejected 0.

**New findings: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.**

## New findings

### D1 (SHOULD-FIX). `src/simcore/core/fuel_catalogue.py::AUTHORED_RELATIVE_ERROR` (`bulk_tolerance`): 5e-7 is the seventh figure's error, not the sixth's

A value written to six significant figures, d.ddddd × 10^k, is within half a unit of its sixth figure, 5e-6 × 10^k.
Relative to the value, that ranges from **5e-6** (leading digit 1) down to 5e-7 (leading digits 9.99999). The constant
takes the best case, which is a seven-figure bound for most values. The propagation formula is otherwise right, so
the tolerance comes out up to 10× too tight.

Measured (`p1_bulk.py`, 20,000 random recipes per row; 1 to 32 components, densities 0.05 to 10⁵ kg/m³, void up to
0.9999):

- **Only the bulk density rounded** (the author computes the bulk from the written void, fractions and densities, then
  writes it to six figures): **11 to 17% of consistent recipes are refused** (`joint_loading`), and the worst case is
  3.1× the tolerance.
- **End to end through the catalogue** (`p5_e2e.py`): the `board_like` fixture (0.8 cellulose_like at 1500, 0.2
  char_like at 1800) with void 0.3 has an exact bulk of 1086.2069 kg/m³. Written to six figures, 1086.21 is 2.9e-6
  off, against a tolerance of 1.7e-6: **refused `joint_loading`**. A single component of ρ 200.001 at void 0.5 gives
  a bulk of 100.0005. Both six-figure spellings (100.000 and 100.001) are 5.0e-6 off, against 2e-6: refused.

Failure scenario: the first cited recipe (a pine or PMMA board, with a leading digit of 1 in its bulk density or its
void's complement) is refused at load. The author pads digits until it passes, which is exactly what P2 said a derived
bound must prevent, and the comment's "six significant figures" claim is false as written.

Fix (**verified as a constant**, unverified as a patch): `AUTHORED_RELATIVE_ERROR = 5e-6`. With ε = 5e-6 and the
fold's own formula, `p2_bulk.py` and `p3_bulk_real.py` find **0 refusals in 160,000 recipes**, every value rounded to
six figures, with a worst ratio of 0.56 to 0.62 of the tolerance. The two pinned values in
`test_the_recipes_typed_accessors_read_its_validated_mappings` (2e-6, 6e-6) and the refused case of
`test_the_bulk_tolerance_grows_with_the_void_as_its_derivation_says` would need re-deriving. Its `1 + 1e-5` case would
then fall inside the void-0.9 tolerance of 6e-5 (unverified).

### D2 (SHOULD-FIX, design; owner's call, trigger 6.1 or chemistry v1's first cited set). fire_solid §4.2: with the cutoff now held to its definition, the design's own PMMA set is never exactly quiescent at room temperature

The fold makes §4.2's definition binding (P3), and that is correct for the code. The consequence: the design names
NIST-StMU-FSRI PMMA (§4.4, §4.6). Its `PMMA1` component (3.5% of mass; A 5.81e5 s⁻¹, E 71.3 kJ/mol, from
`pmma_25R1.fds`) reaches 1e-9 s⁻¹ only at **252.2 K**. At 293.15 K its rate is **1.15e-7 s⁻¹**, a half-life of 70
days (`p6_tcut.py`). `PMMA1` with T_cut 300 K is now refused. `PMMA2` (95.5%) cuts off at 425.8 K, and is fine.

Failure scenario: §4.2 says T_cut exists "so a cooled profile is exactly quiescent". For the design's own PMMA set,
every PMMA object at room temperature keeps a non-zero rate, mass flux and (endothermic) heat sink forever. Any 6.1
mechanism that relies on exact quiescence (skipping cold objects, or a "nothing changes" replay or digest argument)
breaks on the first real data. Physically the flux is tiny, about 4.7e-6 kg/(m³·s) of MMA (0.035 × 1177 × 1.15e-7),
but the claim is "exactly".

Options, for the owner, not designed here: accept ambient activity and drop "exactly quiescent" from §4.2; raise the
floor (a decision with its error measured against the validation windows); or allow a hotter T_cut with that error
derived and recorded. Today nothing records this, so it should go on the chemistry v1 or 6.1 row before PMMA is cited.

### D3 (NIT). `fuel_catalogue.py::bulk_tolerance`: the fractions term assumes independent relative errors, but the sum-to-1 rule makes one fraction a complement

Fractions must sum to 1 within 1e-12, so an author writing six-figure fractions computes the last one as
1 − Σ(others). That fraction's relative error is the others' absolute error divided by itself, not ε. When that
complement fraction is small but owns most of the specific volume (a very light component), the "at most 2" term
fails. With densities spanning the schema's full 0.05 to 10⁵ kg/m³, `p2_bulk.py` finds 48 to 75 refusals in 40,000
recipes even at ε = 5e-6, the worst 113× the tolerance (last fraction 5.4e-4, holding 99% of Σw/ρ). Restricted to
real fuel densities (100 to 3000 kg/m³, `p3_bulk_real.py`), there are none. A sharper bound uses absolute fraction
errors, Σ|δw_i|/ρ_i ÷ Σw_i/ρ_i. Low priority: no real fuel mixes components 10⁵ apart in density.

### D4 (NIT). `chemistry.py::Reaction._cuts_only_a_negligible_rate`: the message misleads in two edge cases

- E = 0 with A > 1e-9 is refused at every T_cut, which is correct: no temperature exists where the rate falls to the
  floor. But the message ("at t_cut_k 1.0 the rate is e^-20.7233/s, above 1e-09") invites the author to lower T_cut,
  which can never work. Say that the reaction never falls below the floor.
- Written to six figures, the fixture's defining T_cut (412.3706…) rounds *up* to 412.371 and is refused. The
  message prints `e^-20.7232` against a floor of e^-20.7233, which at `.6g` reads as equal. §5.1 says "no hotter
  than", so rounding down is the rule; the message could say "round down" and print the defining temperature, which is
  E/(R·(ln A − ln 1e-9)).

The 1e-9 slack in log is not derived, but it is a float-noise allowance, not a bar. Near the boundary both terms are
at most about 113, so the computation's error is about 2e-14. The slack lets through a rate at most (1 + 1e-9) times
the floor, which is harmless.

### D5 (NIT). `chemistry.py::REACTION` comment: "n stops at 10, past every published set" is uncited

The overflow argument is sound. The claim about published sets is from the author's reading and cites nothing. What
I checked: MaCFP's NIST-StMU-FSRI PMMA sets no `N_S`, and FDS's default is 1 (User Guide §9.2). Cite a survey or the
sets the design uses, or reword it to "past the design's sets (n = 1)".

## Questions asked of this round, answered

- **Is `bulk_tolerance` = 5e-7·(3 + φ/(1−φ)) a correct first-order bound?** The form is right: bulk 1, harmonic mean
  2 (any number of components, since the weights sum to 1), void amplified by φ/(1−φ). For φ near 1 the void term
  dominates and scales correctly (probes to φ = 0.9999 show no excess beyond D1's constant). For a void below 0.1 the
  term is relative where the true error is absolute (5e-7/(1−φ) for a void with a leading digit of 1 in the first
  decimal), but it is small beside the constant 3. **The constant is wrong** (D1), and the complement fraction is an
  edge case (D3).
- **Is the T_cut rule right?** Yes, as code: one-sided, in log space, with no overflow at A = 1e40 and E = 1e7, and
  correct at T_cut = 5e-324. E = 0 with A ≤ 1e-9 is accepted at any T_cut, which is right, since the rate never
  exceeds the floor. E = 0 with A above it is refused everywhere, which is also right. A ≤ 1e-9 with E > 0 accepts
  even T_cut = 10⁴ K, which is right by the definition, since the rate is negligible at every temperature. Its
  consequence for real PMMA is D2.
- **Is n ≤ 10 justified?** Against overflow, yes. Against "every published set", uncited (D5).
- **Is the heat sign FDS's?** Yes: per kilogram of reactant, positive endothermic, quoted above.
