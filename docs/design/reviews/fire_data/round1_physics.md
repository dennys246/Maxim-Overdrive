# Step 6.0a round 1: Physics and resolution lens

Diff read: `git diff origin/main...HEAD` on `phase1/fire-data` at a22a9fe. Probes ran with the worktree's `.venv`,
`PYTHONDONTWRITEBYTECODE=1`, scripts under the review scratchpad (`review60a/physics/probe1.py`, `probe2.py`), building
`FuelCatalogue` from the synthetic fixtures with one field edited per case.

**Count: 0 BLOCKER, 6 SHOULD-FIX, 5 NIT.**

## SHOULD-FIX

### P1. `src/simcore/core/fuel_catalogue.py::_loadings_fit`, `_corners`: a varied loading's written value is never checked

`_corners` replaces each varied loading with its variant's min or max, so the value written under `loadings:` for that
same component is not checked anywhere. It is also not compared with the variant's `default_kg_m3`, so the recipe
holds two values for one quantity and nothing ties them together.

- Probe A: `b_board` with `loadings: {wax_like: 5000.0}` (5.56 m³ of wax per m³ of bulk against a 0.5 void), variant
  0–200 kg/m³: **accepted**.
- Probe B: `loadings: {wax_like: 150.0}` with variant default 50: **accepted**.

Failure scenario: 6.0b spawns an object from `recipe.loadings` (the obvious reading of "the recipe's loadings"). It
seeds a node table whose loading volume is 11 times the void. That is the over-fill `joint_loading` exists to refuse,
and the mass inventory and the later retention cap start from an impossible state. If 6.0b reads the variant default
instead, the written value is dead data that can silently disagree with it.

Fix (unverified): refuse a recipe whose `loadings[x]` differs from the default of the variant that sets `x`. Or make the
variant the only place a varied loading is written. Either way, also run the void check on the written loadings.

### P2. `src/simcore/core/fuel_catalogue.py::BULK_TOLERANCE`: the derivation is wrong, and consistent high-void recipes are refused

The comment says each authored value is within 5e-7 at six significant figures, "and a sum of them within 1e-6". That
counts two terms. The check compares `bulk` against `(1 − void) / Σ(w_i/ρ_i)`, which takes at least four authored
inputs: bulk, void, each fraction and each density. The void also enters through `1 − void`, so its rounding error is
amplified by `void/(1 − void)`: ×1 at 0.5, ×9 at 0.9 and ×39 at 0.975. Worst case at six significant figures: about
2e-6 at void 0.5, 6e-6 at 0.9 and 1.8e-5 at 0.97.

Probe 2 (each recipe is exactly consistent before its void is rounded to six significant figures):

| case | void (6 s.f.) | relative mismatch | result |
|---|---|---|---|
| ρ 1500, bulk 654.321 | 0.563786 | 0 | accepted |
| fibreboard-like, ρ 1452, bulk 145.321 | 0.899917 | 3.3e-6 | **refused `joint_loading`** |
| PU-foam-like, ρ 1200, bulk 28.7654 | 0.976029 | 7.0e-6 | **refused `joint_loading`** |

So a correctly authored low-density fuel (insulation board, foam, loose cardboard) written to the precision the
comment assumes is refused, and the only way through is to pad digits until the check passes. This is the kind of bar
CLAUDE.md's bar rule forbids: a round number labelled as derived. Nothing enforces "six significant figures" either;
the fixtures write 16.

Fix (unverified): derive the tolerance by propagating the stated per-value error through the formula, including the
`void/(1 − void)` term and one term per component. Or stop authoring a redundant number: bulk density is fully
determined by void and composition, so the file could hold one of void and bulk, with the other derived and its
provenance tagged `derived`. The second is a design choice and needs the owner's ruling.

### P3. `src/simcore/core/chemistry.py::REACTION` (`t_cut_k`): the cutoff isn't held to its definition

fire_solid §4.2 defines T_cut as the temperature where A·e^(−E/RT_cut) = 10⁻⁹ s⁻¹, below which the rate is exactly
zero. The format accepts any T_cut in (0, 10⁴] K, whatever the reaction's A and E.

- Probe D: the fixture's reaction (A = 10¹⁰ s⁻¹, E = 150 kJ/mol) with `t_cut_k: 9000` is **accepted**. Its defining
  T_cut is 412.4 K.

Failure scenario: a T_cut above the defining temperature zeroes a rate that is far from negligible. The reaction never
runs below 9000 K, and nothing at load time says so. A T_cut below the defining temperature is only conservative: the
fixture's 400 K gives a rate of 2.6e-10 s⁻¹ there, which is fine. So the defect is one-sided.

Fix (unverified as code, values computed): refuse when `ln A − E/(R·T_cut) > ln(1e-9)`, compared in log space with R
as a named constant (CODATA 8.314462618 J/(mol·K)). That needs no tolerance, because only the dangerous side is
refused. It also refuses E = 0 with A > 10⁻⁹, a reaction that can never be quiescent, which is the right outcome. If
this goes to v1 instead, list it in fire_solid §5.1's v1 scope: today neither v0 nor the v1 list holds it.

### P4. `src/simcore/core/chemistry.py::REACTION` (`n`): `n ≤ 100` lets the solid's exact update overflow

The brief's question is whether the bounds go past every real material "without admitting overflow". `n` does not
meet the second half. fire_solid §4.2's frozen-T update raises the remaining fraction to the power `1 − n`. In float64,
`x^(1−n)` overflows below `x = 10^(−308.25/(n−1))`:

| n | ratio below which `x^(1−n)` overflows |
|---|---|
| 3 | 7.5e-155 |
| 10 | 5.6e-35 |
| 100 | **7.7e-4** |

At n = 100, every node passes a remaining fraction of 7.7e-4 on its way to burnout, so 6.1's update produces `inf` (in
numpy, a warning, which is an error here) on ordinary data. Probe E: `n: 100.0` is **accepted**. Published solid-phase
orders (FDS's validation sets, MaCFP PMMA) are of order 1–3 (from memory; not checked against a source in this round).

Fix (unverified): derive `n`'s upper bound from the float range and the per-object burnout ε (the smallest remaining
fraction the update must represent), instead of the round 100. Or pin a bound past the published sets with a cited
source.

### P5. `src/simcore/core/chemistry.py::REACTION` (`heat_of_reaction_j_kg`) and fire_solid §5.1: the sign and the basis aren't stated

The field declares `J/kg` and admits ±10⁹, but nothing says whether positive means endothermic (FDS's
`HEAT_OF_REACTION` convention) or exothermic, or whether the kilogram is reactant consumed or product formed. Probe F:
`-4.0e5` and `+4.0e5` are both accepted.

Failure scenario: 6.1's author or a data author copies a value from a source with the other convention. Pyrolysis
becomes a heat source instead of a sink, and the cone ignition times move the wrong way. The loader can't catch it,
and the provenance record names only the source, not its convention. This is contract (6.1 and the v1 Hess check
depend on it), so it belongs in §5.1 or §4.2 before the first value enters `data/`.

Fix (unverified): state the convention in the design's owner section, and put it in the field's `units` text (for
example `J/kg reactant, + endothermic`).

### P6. `src/simcore/core/fuel_catalogue.py::_within_limits` and the v1 scope: the node cap can contradict the node-sizing rule, and no planned check covers it

`max_padded_nodes` is checked as segments × 2 × `max_nodes_per_part`, which is right only if `max_nodes_per_part`
nodes can cover the admitted thickness under fire_solid §1.2's sizing rule (first node ≤ √(α·1 s), with a stated
stretch). The fixture `b_board` admits slabs up to 50 mm with 12 nodes at stretch 1.2. At α = 1e-7 m²/s (wood-like, from
memory) the first node is 0.32 mm, and 12 nodes reach 0.32 mm × (1.2¹² − 1)/0.2 = **12.5 mm**, a quarter of the
thickness.

Failure scenario: in 6.1, either the first-node rule is broken (a verification miss against FDS) or the solid needs
more nodes than the catalogue approved, so a recipe the limits check passed exceeds `max_padded_nodes` at insertion.
The check can't run in v0, because α needs v1's thermal properties. But fire_solid §5.1's v1 list (transitions, RAMPs,
thermal properties, closure checks) doesn't name it, so it is untracked. Fix (unverified): add "node rule covers the
largest admitted thickness or radius" to the v1 scope, with 6.1 as its trigger.

## NIT

- **N1. `fuel_catalogue.py::RECIPE` (`loadings` units).** `kg/m3` doesn't say per m³ of what. `_loadings_fit` reads it
  as per m³ of bulk (Σ L_i/ρ_i ≤ void), which matches fire_model §2.3's cap (void × ρ_L), but per m³ of void is an
  equally natural reading and would make the check Σ ≤ 1. Write `kg per m3 of bulk` in the units text.
- **N2. Rods have no kindle floor.** The slab floor (≤ 2 mm refused) comes from torch_pilot §3's tie argument: a slab
  no thicker than the tie band can't be kindled from above. A rod lying on the floor has its top at 2r, so the same
  argument applies to small radii. `Interval` admits `radius_m` down to any positive value: probe G, `[1e-9, 0.02]`, is
  accepted. This is a gap in the design rather than the code; its trigger is 6.1b (torch).
- **N3. The micrometre rule applies only to the maximum length and the strip.** `_within_limits` converts those two
  with `whole_micrometres`. The other dimensions (radii, widths, thicknesses, and every minimum) are free floats. In
  probe G2, a rod max length of 1/3 m loads through `load_recipes` and is then refused by the catalogue as
  `out_of_range`, not at the file gate. In probe G3, a max radius of 1/300 m is accepted. Either hold every range in
  whole micrometres at `Interval` (F13), or say why only length needs it.
- **N4. `fields.py` (fuel `FieldSpec` units).** The `units` column carries the key description (`object_id u32`)
  instead of the columns' units. `fuel_nodes` holds T in K (fire_solid §1.1) while the cell field `temperature` is in
  degC. The generated table therefore shows neither, so the K/degC conversion that 6.1's coupling must make is invisible
  in the one registry meant to state it.
- **N5. fire_solid §4.2's frozen-T update (for 6.1, not this diff).** For A to be in 1/s at any n, the rate is
  A·(ρ/ρ₀)ⁿ·ρ₀, so the exact update holds in the normalised ρ/ρ₀. Written in raw ρ, as §4.2 prints it, it needs a
  ρ₀^(1−n) factor. Today's units (`a_per_s`, `1/s`) are right only under the normalised reading, and 6.1 should say so.
  The v1 reservation text also says v0 "reserves" the closure keys, but the Hess solve's keys (heats of formation) are
  not reserved. That is harmless, because unknown keys are refused anyway.

## Claims checked and found true

- **Units declared and right:** `a_per_s` 1/s (right for FDS's normalised form, see N5), `e_j_mol` J/mol, `t_cut_k` K,
  `heat_of_reaction_j_kg` J/kg, `density_kg_m3` and `bulk_density_kg_m3` kg/m³, `components` and `yields` kg/kg,
  `formula` atoms, `n` and `void_fraction` 1, the limits' units (W, J, m, m², counts). Pinned in
  `tests/fixtures/formats/schemas.txt`.
- **Bounds go past real materials:** E ≤ 10⁷ J/mol (real values are at most a few hundred kJ/mol), A ≤ 10⁴⁰ s⁻¹,
  density in [0.05, 10⁵] kg/m³ (osmium is about 22,600), ΔH up to ±1 GJ/kg, T_cut ≤ 10⁴ K. A·e^(−E/RT) with these
  bounds is finite (e^(−E/RT) underflows to 0, harmlessly), and A·(n−1)·Δt is at most about 5e41. The only overflow
  found is P4's.
- **Bulk-density formula:** `(1 − void) / Σ(w_i/ρ_i)`, with the skeletal density the mass-weighted harmonic mean (ideal
  mixing by volume), is right. `b_board`'s 775.862… = 0.5 / (0.8/1500 + 0.2/1800), and `a_stick`'s 600 = 0.4 × 1500.
- **Joint loading:** Σ L_i/ρ_i ≤ void, with L in kg per m³ of bulk, is the right reading of fire_model §2.3 and §9.1.
  Because the volume is linear and increasing in each loading, checking every corner of the variant box covers the
  whole box (apart from P1). Using solid densities until v1's liquid densities arrive is flagged by the author and
  correct for v0.
- **Limits per kind:** segments = ⌈L/ℓ⌉ in whole micrometres (`-(-a // b)` on integers). The padded nodes of the
  largest object alone are segments × 2 parts × that recipe's maximum nodes, correct when the object stands alone
  (padding goes to the largest count in the world). Surface is 2πrL for rods (lateral surface; the strip segments
  cover it, the end caps are left out) and length × width for slabs (the one segmented face, fire_solid §1.1). Edges
  probed: a 400 m × 0.5 m slab (20,000 segments, 200 m²) is accepted; 400.000001 m is refused, at 20,001 segments; a
  slab with a minimum thickness of 2 mm is refused and one of 2.001 mm accepted.
- **The limits file agrees with fire_solid §1.3's table:** 20,000 × 12 × 2 = 480,000 padded nodes, and 2×10⁴ strips
  of 0.02 × 0.5 m make 200 m².
- **`SUM_TOLERANCE` = 1e-12** is fire_model §9.1's own number, not a new one. It is also safe against float noise:
  `math.fsum` is correctly rounded, so the only error is converting each decimal to binary, at most half an ulp
  (about 1.1e-16) per term, or about 1.1e-13 over 1024 entries. It is inherited and round, not derived; it is a format
  check, not an outcome bar.
- **The `Real.bad` next-float probe fix** is right: `1e40 + 1.0 == 1e40`.
- **Provenance:** every kinetic field, component density, void and bulk density requires a closed tag, and `memory` is
  refused.
