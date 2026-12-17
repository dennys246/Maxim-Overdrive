# Delta round 1, Executor lens: phase1/chemistry-v1, fold 8f0f176..b5b1a64

## Summary

All six of my round-1 findings are **fixed** on the tree at b5b1a64. Each fix runs on the shipped path
(`CHEMISTRY.read` → `Chemistry.from_document` → `FuelCatalogue`). Each guard the fold claims turns a test red when I
delete or weaken its mechanism: 18 of 21 mutations went red. The 3 that survived all err on the safe side. Branch
coverage of all seven fuel modules (`chemistry`, `fuel_catalogue`, `fuel_closure`, `fuel_composition`, `fuel_feeds`,
`fuel_fields`, `fuel_thermal`) is 100% over `test_chemistry`, `test_fuel_catalogue`, `test_formats`,
`test_validation` and `test_refusals`. Those modules ran 2,904 passed and 1 failed. The failure is the export-only
`test_every_shipped_data_file_is_at_its_formats_current_version`, which needs git.

New findings on the fold's diff: **0 BLOCKER, 1 SHOULD-FIX, 2 NIT.**

## Round-1 statuses (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| E1 SHOULD-FIX `fuel_closure::_solved` (a tiny yield admits a negative; a subnormal one crashes) | **fixed** | I re-ran my round-1 probes against the new schema, through `Chemistry.from_document`. Yield 1e-13 is refused `atom_balance` ("solves it only to 30"). The subnormal 5e-324 pair is refused `atom_balance` at `a_like` ("only to inf"), with no plain `ValueError`. 5.9e-7 is refused and 6.1e-7 builds. Mutations: removing the precision check turns `test_a_solved_composition_is_held_to_an_authored_ones_precision[5.9e-07-False]` red. Removing the negative check turns `test_a_solved_composition_with_a_negative_element_is_refused` red. A negative of at most 5e-6 can still pass (P7). The author left it as a NIT, which I accept. |
| E2 SHOULD-FIX `largest_fractions` (the melt's reverse) | **fixed** | `Feeds` pools a melt's solid with its liquid. My probe (`precursor_like` → `wax_liquid_like`, stick at 0.5/0.5) now gives `wax_like` 0.5, where round 1 gave 0.0. Mutation: un-pooling the melt (`if False:`) turns `test_a_melts_liquid_can_hold_all_its_solids_share` and `test_a_skeleton_..._through_a_reaction_is_refused[wax_like]` red. |
| E3 SHOULD-FIX `_melts_retained` (a liquid reached through a reaction) | **fixed** | My round-1 part-2 recipe is now refused `retention_cap` ("its skeleton's precursor_like can become wax_liquid_like"). Two mutations go red: limiting the reach to the component's own pool fails 3 of the 4 new E3 tests, and reading a loading at its own density fails `test_a_loading_that_reacts_into_a_liquid_is_sized_as_that_liquid[250.0-False]`. |
| E4 SHOULD-FIX `_cuts_negligible` (corner sweep untested) | **fixed** | The `_corners(recipe)[:1]` mutation turns `test_the_mass_bound_holds_at_every_corner_of_the_variant_box[200.0-False]` red. The `min(1.0, …)` part of E4 still survives deletion (below), but that error is on the safe side, as I said in round 1. |
| E5 NIT `RAMP` values unbounded per quantity | **fixed** | `Ramp.__post_init__` holds every point to `QUANTITIES[quantity]`. Removing that loop turns `test_a_specific_heat_is_at_least_the_material_tables_floor[True-99.9-False]` red. |
| E6 NIT "are both solved" | **fixed** | The message now says "are all solved", and `test_chemistry.py` asserts that text (line 345). |

## New findings

### DE1 SHOULD-FIX. docs/design/decisions/boundaries/O190-chemistry-v1-review-rulings.md::title: the ruling's title states the reversed ruling

The record's `title`, and its copy in `docs/generated/decisions_index.md` (row O190), say "the heat bound is per
residue". The body's R5 says the opposite: the bound stays per kilogram of the object, and the per-remainder ruling
was "Reversed the same day". `docs/design/reviews/chemistry_v1/README.md` line 32 also still says "P3's bound is per
residue". The record says of itself that it, "not the review README, is the ruling".

**Failure scenario:** a session that reads the decisions index (the one-line summary of every ruling) sees a live
O190 that says per residue. It "fixes" `_truncated` to divide by the remainder, and that refuses MaCFP's PMMA1 at
every legal cutoff. Or it flags the per-object code as violating O190. The index is how other sessions find rulings,
and this one points the wrong way.

**Fix (unverified):** retitle O190 to "…the heat bound is per kilogram of the object…". Regenerate the index with
`scripts/records.py index` rather than by hand. Change README line 32 to say per object (R5, reversed from per
residue).

### DE2 NIT. docs/design/fire_solid.md §5.1 vs src/simcore/core/fuel_closure.py::heats_close: the conditioning bound's norm is ‖b‖, not ‖ΔH‖₂

§5.1 now says "with a cycle, κ·10⁻¹²·‖ΔH‖₂ within it too". The code passes `np.linalg.norm(b)`, where
`b = ΔH − (Σy·∫c_p − ∫c_r)` after the Kirchhoff fold. Once moves sit at different temperatures, the two differ by the
sensible terms, which can be hundreds of kJ/kg. **Scenario:** a chemistry whose heats are small and whose sensible
terms are large is refused for its conditioning even though the contract's ‖ΔH‖₂ bound would admit it, or the
reverse. A reader who checks the code against the contract can't reconcile the two. **Fix (unverified):** say ‖b‖₂,
"the heats net of their sensible terms", in §5.1. The code's choice is the right one, since b is what the solve
fits.

### DE3 NIT. src/simcore/core/fuel_feeds.py::Feeds.of / Feeds.largest: three safe-side mechanisms have no test that fails without them

Each line runs under a test (coverage is 100%), but these mutations leave all 192 tests in `test_chemistry.py` and
`test_fuel_catalogue.py` green:

- Dropping `pool[product] != src` (a pool-mate feeds its own pool). This makes a self-feeding pool a cycle, so it
  weighs 1.
- Dropping `min(1.0, …)` in `largest`.
- In `_truncated`, taking c̄ over every component, not just those with w > 0.

All three only make the bounds tighter, so nothing unsafe gets in. A recipe could be refused that should load,
though, and nothing would say why. **Scenario:** a chemistry with a freeze reaction (`wax_liquid_like` → `wax_like`;
my probe builds one) is held to w = 1 on the wax pool under the mutation, and a valid board is refused
`cutoff_truncates`. **Fix (unverified):** add one exact-value test per mechanism. For example, the freeze-reaction
chemistry's `largest` on the board equals the plain melt's (0.0605 for both wax entries, as my probe printed).

## What I checked

- Read the four fold commits' messages as claims, and the fold's diffs to `fuel_closure`, `fuel_feeds`,
  `fuel_thermal`, `fuel_catalogue`, `chemistry`, `gate_rows`, the import contracts and the tests. Also read O190, the
  three new known gaps and fire_solid §4.2/§5.1's changes.
- Export at HEAD (`<scratchpad>/delta1/exec_export`); confirmed that `simcore` imports from it. The baseline was 192
  passed in the two core modules. I ran every mutation in the export with `PYTHONDONTWRITEBYTECODE=1` and restored it
  after each one, then checked byte for byte that all seven modules match HEAD again.
- Mutations that went red (18): the precision check; the negative check; the melt pools; reach limited to the own
  pool; the loading's liquid density; the one-corner sweep; the RAMP bounds; the Kirchhoff terms zeroed; species'
  sensible heats zeroed; a constant's c·ΔT zeroed; both flat ends of `Ramp.integral`; the species-RAMP check; the
  specific-heat floor; `w**min(n,1)` → `w`; c̄ min → max; κ always checked (P4); and the cycle default 1.0 → 0.0.
- Survivors (3, all safe side): the pool-mate guard, `min(1.0, …)` and c̄ over every component (DE3).
- Shipped-path probes (`<scratchpad>/delta1/exec_probes/p_e1.py`, `p_e23.py`) go through `CHEMISTRY.read` and
  `FuelCatalogue`. Chemistry v1 is new on this branch (main ships v0), so editing it in place loses no world. The
  shipped `data/materials/chemistry.yaml` is empty.
- PMMA1 numbers in the per-object known gap: k(298.15 K)·1500 s ≈ 2.8e-4, so the heat on a pure remainder is
  2.8e-4 × 1.74e6 / 2130 ≈ 0.23 K, and at a 3.5% share it is 0.008 K. Both match the gap file.
- Not re-measured: T2's 0.16 s per recipe and the catalogue fuzz's reach percentages. Those belong to the Trust and
  Performance lenses.
