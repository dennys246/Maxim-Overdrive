# Physics and resolution, delta round 1: 6.0b PR (2)'s fold (f35a6c7b)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| P1 (a size under the tolerance overlaps nothing) | **fixed** | `fuel_catalogue.py::_seen_by_overlap`, called from `_within_limits` for every admitted kind, refuses any lower bound whose size (a rod's diameter, not its radius) is ≤ 2 × `OVERLAP_TOLERANCE_UM`. The bound that is exactly needed is "every dimension > tol": shrunk by tol/2 on each side, a dimension L leaves L − tol, and erosion is monotone (A ⊂ B ⇒ A_h ⊂ B_h), so a contained solid with every dimension above tol overlaps its container. I measured this against the shipped `overlaps`: a rod with radius 500 µm inside a wall is False and one at 501 µm is True; a slab 1,000 µm thick is False and one 1,001 µm thick is True. So 2 mm is sufficient, with a factor of 2 to spare. That matches `subcell_solids` §2.2's "above twice `contact_tolerance_um`" convention, and it costs nothing at today's fixtures (smallest rod diameter 4 mm, slab floor 2 mm). `overlap.py`'s docstring is corrected. `test_range_exceeds_limits_any_size_overlap_cannot_see` covers the rod's diameter and length and the slab's length and width, and the existing slab-floor test covers the slab's thickness. The justification text is wrong; see Pd2. |
| P2 (a rod node's volume) | **deferred** | The owner ruled it in (shells). Its absence at f35a6c7b is expected. Trigger: the P2 commit on #200, before #200 leaves draft. That commit must carry the §1.2 sentence and a test holding a rod's inventory to ρπr²ℓ. |
| P3 (the last node's remainder) | **deferred** | `docs/plans/checklists.md`, "Step 6", for 6.0b PR (5) and 6.1. The numbers match my round 1 exactly: 64 nm behind 13.6 mm and 354 of 45,001 in the board fixture; 0.87 µm behind 5.47 mm and 140 of 18,001 in the stick fixture. The remedy is named (a stability test at the smallest remainder, or a merge under a stated fraction), and so is the FDS cell-rule comparison for §4.6. Node thickness is stored state, so the decision must land before anything records rows that a later merge would change. The checklist's trigger (before the conduction step) covers that. |
| P4 (a rod's end faces) | **deferred** | Same checklist entry. "40% of the side area at the stick fixture's shortest, thickest rod" matches my 2.51×10⁻³ m² against 6.28×10⁻³ m². Trigger: the skin (PR (5)) decides, and the area ledger counts the ends or names the omission. |
| P5 (the tolerance defined twice) | **fixed** | One `OVERLAP_TOLERANCE_UM = 1000` (`fuel_geometry.py:55`), imported by `fuel.py`, `scene_fuel.py` and `fuel_catalogue.py`. A grep of `src` and `scripts` finds no other definition and no literal `tol_um=1000`. |
| P6 (the ambient cap skipped without fuel) | **fixed** | `scene.py::Scene._fuel_requests` calls `check_ambient` before the `if not self.fuel` return. `test_a_scene_built_with_the_catalogue_is_built_only_under_the_cap` is parametrized with fuel and without, and passes. |

Other lenses' findings that the fold's geometry touches (statuses offered, not set):
- **F2, F3, T2 (the broad phase).** I found it correct (see below), so the "answer unchanged" claim holds. Their statuses are the Performance and Trust readers' to set.
- **D4 (geometry stored as authored floats).** Fixed for the `geometry` column only. The rows derived from the same placement still read the authored floats (Pd1), so I'd call D4 partial if the point was that one placement gives one set of bytes. Its status is the Determinism reader's to set.

## What I checked

- Read the fold's diff of `fuel_catalogue.py`, `fuel_geometry.py`, `fuel_rows.py`, `overlap.py`, `overlap_index.py` (all of it), `scene.py`, `scene_fuel.py`, `fuel.py` (`Tables.solids`, `_solid`, `appended`), `inputs.py`, and the new tests in `test_overlap.py`, `test_fuel_catalogue.py` and `test_scene_fuel.py`. Also read `fire_solid.md` §1.3's new sentence, the checklist's P3/P4 entries and `store_fold.md`.
- `simcore.__file__` resolves inside my copy. `pytest tests/test_overlap.py tests/test_fuel_objects.py tests/test_scene_fuel.py tests/test_fuel_catalogue.py`: 238 passed, 2 xfailed. With `tests/test_inputs.py` added: 267 passed, 3 xfailed.
- **The broad phase's correctness argument.** For a box, the shrunk solid is the shrunk box. For a cylinder on axis k, the shrunk cylinder has span (s₀+h, s₁−h) and radius r−h, and its box is centre ± (r−h): exactly `bounds_of` shrunk by h, on each axis and for all three axes k. A shared interior point of the shrunk solids is therefore interior to both shrunk boxes, which are open, so the strict `<` on every axis is the right test, and the prefilter never drops a pair the exact test keeps. Degenerate shrunk boxes (hi − h ≤ lo + h) can pass the prefilter, for example when b_lo < a_hi ≤ a_lo < b_hi. That is harmless: `overlaps` returns False for an empty shrunk solid, so a degenerate box only costs an exact test and never changes the answer.
- **An independent check of the index:** 40,000 random cases. Each has 0–8 placed solids and a new one: boxes and cylinders on every axis, sizes 1–30 µm, tolerances {0, 2, 4, 8, 12, 20, 30}. Half are built with the constructor and half by chained `with_solid`. The test compares `first_overlap` with a brute-force first index over `overlaps`. Result: 5,508 cases with an overlap, 20,917 with the new solid degenerate after shrinking, **0 mismatches**.
- **`bounds_of` and `solid_of`.** The cylinder's box is centre ± radius on the two cross axes, and span on its own axis. `solid_of`'s centre `(lo+hi)//2` and radius `(hi−lo)//2` are exact, because lo = o − r and hi = o + r in integers.
- **The micrometre round trip, exhaustively.** For every integer n in [−10⁹, 10⁹] µm (the whole ±`MAX_LENGTH_M` range, 2,000,000,001 values), I computed (n / 10⁶) × 10⁶ in float64. The worst error is 5.96×10⁻⁸ µm, at n = −536,870,890. `rint` gives back n every time, and 0 values exceed `coordinate_um`'s 10⁻³ test. Python's `int / int` is correctly rounded, as numpy's exact-int-to-float then divide is below 2⁵³, so the measurement holds for `_geometry`'s spelling. The read-back `placement_of` → `Placement.__post_init__` → `coordinate_um` / `whole_micrometres` therefore never refuses a stored row, and `Tables.solids`, when rebuilt from the column, equals the solids judged at insert.
- **The minimum-size rule's numbers:** measured above (radius 500 versus 501 µm, thickness 1,000 versus 1,001 µm). `ranges` holds only size keys: `length_m` and `radius_m` for a rod; `length_m`, `width_m` and `thickness_m` for a slab.
- **Two spellings of one placement, across all three tables** (Pd1). I built the radius and length at 0.01/0.3 m and at their `nextafter`.
- `diff -r` of `src`, `tests` and `scripts` against `<scratchpad>/review_delta1/tree`: clean after restoring my one mutation (the Pd1 fix, below).

## New findings

### Pd1 NIT: the D4 normalisation covers the geometry column only; the node thicknesses and areas still read the authored floats

Location: `src/simcore/core/fuel_rows.py::build_rows` (it uses `p.depth_m`, and `_segments` uses `p.depth_m` and `p.size_m[1]`), with `_geometry`.

`_geometry` now stores whole micrometres. But `node_thicknesses_m(p.depth_m, …)` and the rod's area 2π·`p.depth_m`·ℓ (the slab's area `p.size_m[1]`·ℓ) still take the authored floats.

Scenario, run: one rod spelled `radius_m: 0.01, length_m: 0.3`, and again with both at `nextafter(·, 1)`, which `whole_micrometres` accepts as the same µm. The objects and segments tables are byte-identical, but **`nodes.thickness` differs**. So the two spellings hash differently in the digest D4 was folded for. And a row's stored depth (0.01) and the sum of its nodes differ by float noise. The physics is negligible, at an ulp. The point is that the fold's guarantee ("two spellings store the same bytes") is narrower than the rows it feeds. `test_two_spellings_…` changes only the origin's z, so it can't see this. The area happened to come out equal in my case, but nothing makes it so.

Fix (verified): normalise once, at the top of `build_rows`: `p = placement_of(KINDS.index(p.kind), _geometry(p))`. Run in my copy: all three tables are byte-identical across the two spellings, and `test_overlap`, `test_fuel_objects`, `test_scene_fuel`, `test_fuel_catalogue` and `test_inputs` give 267 passed, 3 xfailed. The file is restored (`cmp` clean). Normalising in `Placement.__post_init__` instead would be the more root fix, so a `Placement` is µm-exact everywhere; I did not verify that. Either way, the spellings test should vary a size as well as the origin.

### Pd2 NIT: the minimum's stated reason is wrong for sizes between 1 and 2 mm

Location: the `src/simcore/core/fuel_catalogue.py::_seen_by_overlap` docstring, the `tests/test_fuel_catalogue.py::test_range_exceeds_limits_any_size_overlap_cannot_see` docstring, and `fire_solid.md` §1.3.

Both docstrings say that a size at or below 2 × tol, "shrunk by half the tolerance on each side, would leave nothing to overlap". That is true only at or below tol (1 mm). A 1.5 mm rod diameter or slab thickness keeps 0.5 mm after shrinking, and the shipped `overlaps` sees it contained (radius 750 µm and thickness 1,500 µm both give True, above). The rule itself is sound and conservative: 2 × tol is the `subcell_solids` §2.2 convention, with margin. But a later reader checking the docstring against `overlaps` will find it false, and may "correct" the bound down to tol, or up.

§1.3's "Admitted sizes exceed 2 mm" is also loose for a rod: the radius may be 1.001 mm. The rule is on the diameter.

Fix (unverified, text only): say "the exact need is every dimension above the tolerance (a rod's diameter, not its radius); the catalogue asks twice that, `subcell_solids` §2.2's margin". And in §1.3, "admitted dimensions (a rod's diameter) exceed 2 mm".

## Not findings

- **Degenerate shrunk boxes in the index:** they pass the prefilter at times, and the exact test then returns False. The answer is the same and the cost is one exact test (measured, 0 mismatches in 20,917 degenerate cases).
- **Odd or negative tolerance:** `first_overlap` refuses it as `overlaps` does, so `half = tol // 2` is exact.
- **The slab-thickness branch of `_seen_by_overlap`** never decides today, because the earlier `min_slab_thickness_m` check (2 mm) refuses first at the same value. It would catch a lowered limit, so it is not dead in intent.
- **Thin scene primitives:** a scene primitive under 1 mm thick is invisible to overlap. That is the tolerance's own definition (an intersection must exceed 1 mm on every axis), not a containment hole, and the scene's thin-feature rule (two cells at 0.2 m) sits far above it.
- **The tolerance's 1 mm against µm rounding:** a lower bound just above 2 mm admits at least 2,001 µm, because `whole_micrometres` refuses anything not within 10⁻³ µm of a whole µm. There is no rounding route under the bound.
- **No new physics law,** so no closed-form or cross-grid test is due. The store stays grid-free, and nothing in the fold reads a cell.
