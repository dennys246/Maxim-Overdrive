# Physics and resolution, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| P2 (a rod node's volume; owner's ruling) | **fixed** | fire_solid §1.2 says "A rod's nodes are cylindrical shells." `test_a_rods_nodes_as_cylindrical_shells_hold_its_volume` passes at r = 2, 10 and 20 mm: Σ π(r_o² − r_i²)·ℓ = πr²L, and Σ t·A = 2πr²L, both at rel 1e-12. The closed form is right. But the test computes the shells itself, and no shipped code reads the nodes as shells yet, so it guards less than its name says. See Pe1. |
| P3 (the last node's remainder) | **deferred** (confirmed) | It is still in `docs/plans/checklists.md`, Step 6, with its numbers (64 nm behind 13.6 mm; 0.87 µm behind 5.47 mm) and its trigger: before the conduction step (6.0b PR (5), 6.1). |
| P4 (a rod's end discs) | **deferred** (confirmed) | It is in the same checklist entry, 40% of the side area at the stick fixture. Trigger: the skin (PR (5)). |
| Pd1 (sizes not normalised for nodes and areas) | **fixed** | `Placement.__post_init__` now stores origin and sizes as whole µm in metres, which was the root fix I named in round 1. `test_two_spellings_of_one_placement_store_the_same_bytes` covers origin, radius and length over all three tables. To check it, I dropped the size normalisation line: the radius and length cases went red (2 failed). Restored. |
| Pd2 (the minimum's stated reason) | **fixed** | The docstrings in `fuel_catalogue._seen_by_overlap`, `fuel_geometry.SEEN_EXTENT_UM` and `test_range_exceeds_limits_any_size_overlap_cannot_see` now say "an extent s keeps s − tol, seen above 1 mm, 2 mm a factor-2 margin, a rod's diameter not its radius". fire_solid §1.3 says "extents". A grep of src, tests and fire_solid/subcell_solids finds no "leave(s) nothing" left. |
| Ed5 (a) (Executor's finding; I set this one because its floor is in my lens) | **fixed** | `scene_fuel._seen_by_overlap` measures the solid that overlap actually judges: a box's three rounded spans, and a cylinder's 2·radius_µm and its height. It refuses ≤ 2000 µm with `too_small`, on `field="primitives"`, with or without fuel, and air is exempt. To check it, I swapped the diameter for the radius: 3 failed. Restored. One test case sits on a rounding knife edge (Pe2). |

## What I checked

- **Diff read (11 files):** `fuel_geometry.py`, `fuel_rows.py`, `fuel_catalogue.py`, `scene.py`, `scene_fuel.py`, the fire_solid hunks (§1.2, §1.3, §5.1), `test_fuel_objects.py` (the P2 test and the Ed1/Ed3/stale-index tests), `test_scene_fuel.py` (the Ed5 tests and the spellings test), B67, the checklist's P3/P4 entries, and `store_delta_fold.md`.
- **Environment:** `simcore.__file__` resolves inside my copy.
- **Tests:** `test_fuel_objects`, `test_scene_fuel`, `test_fuel_catalogue`, `test_overlap` and `test_inputs` give 293 passed, 3 xfailed.
- **Three mutations, each restored:**
  - Node profile stored reversed (centre to face): the P2 test stays **green**. Only `test_a_rods_rows_are_its_strips_along_its_axis_each_with_two_full_profiles` goes red.
  - Size normalisation removed: 2 red.
  - Radius used for the diameter: 3 red.
- **Is 2 mm the right floor?**
  - Overlap shrinks both solids by h = tol/2. A box extent s keeps s − tol, and a cylinder of radius r keeps r − h, so the exact need is every extent > 1 mm. For a cylinder that extent is its diameter, not its radius.
  - This holds both ways: fuel inside a primitive, a primitive inside fuel, and a rod piercing a slat (the slat's thickness is the intersection's).
  - 2 mm is the factor-2 margin that `subcell_solids` §2.2 uses.
  - Measuring it on the rounded µm solid is right, because that is the solid overlap judges. Rounding can refuse a primitive whose authored metres are a fraction of a µm over 2 mm (radius 1000.4 µm gives 2000). It cannot admit one that overlap can't see.
- **The 0.4 m claim for the format fixtures (B67):** the v2 and v3 `scene.yaml` solids are 3.0 × 2.0 × 0.4 m (floor) and 0.4 m diameter × 1.2 m (post). The claim holds.
- **fire_solid:** `wc -w` gives 5,903, so it did not grow. I read §1.2 and §1.3 after the cuts for whether the contract still stands (see Not findings).
- **Restore check:** `diff -r` of `src`, `tests` and `scripts` against `<scratchpad>/review_delta2/tree` is clean.

## New findings

### Pe1 NIT: the P2 test checks two sums, not a shell geometry any code uses

Location: `tests/test_fuel_objects.py::test_a_rods_nodes_as_cylindrical_shells_hold_its_volume`.

The test computes the shells' volume in its own body from the stored `thickness` and `area`. That sum telescopes: Σ π(r_o² − r_i²)·ℓ = πr²·Σℓ whenever Σt = r. So the test checks exactly two things: the node thicknesses reach the axis, and Σarea/(2πr) = L. The area sum was already pinned by `test_a_rods_rows_are_its_strips_…`.

No src code computes a node's volume or an inner face's area. The shell reading lives only in §1.2's sentence and in this test.

Failure scenario:
- 6.1's conduction law, or PR (5)'s skin, computes node mass as `thickness × segment area` (the planar reading, twice the rod's mass at the centre node's limit) and inner faces at the outer radius. This test stays green, because it never calls that code.
- The reversed-profile mutation shows the same blindness: the test is green with the profile stored centre to face.

The closed form itself is correct, and the owner's ruling asked for this test, so it is a NIT. But its name and docstring claim more than it holds.

Fix (unverified): put a checklist line under "From 6.0b PR (2)'s review … (6.0b PR (5), 6.1)". It would say: the solid law takes node volumes and inner face areas from one function in `fuel_geometry` (shell for a rod, planar for a slab), and this test is repointed at that function, so a planar rod turns it red. Trigger: the conduction step.

### Pe2 NIT: the cylinder's "a micrometre over 2 mm" case is a float knife edge, and is really 2 µm over

Location: `tests/test_scene_fuel.py::test_a_solid_primitive_a_micrometre_over_2_mm_is_read`, the `cylinder diameter` case `_post(radius_m=0.0010005)`.

`scene._um` is `round(value_m * 1e6)`. Here 0.0010005 × 1e6 = 1000.5000000000001, which rounds to 1001, so the diameter is 2002 µm. If that product were exactly 1000.5, banker's rounding would give 1000, a diameter of 2000, and a refusal. So the case passes on the last bit of a float product.

It is also not "a micrometre over": a cylinder's diameter in this measure is always even, so the least admitted diameter is 2002 µm. The floor is still correct. The case just doesn't test what it says.

Fix (unverified): use `radius_m=0.001001` (a 2002 µm diameter), and add `0.0010004` (2.0008 mm authored, 2000 µm measured, refused) to the refused cases. Together they pin that the floor is judged on the rounded radius doubled.

### Pe3 NIT: `scene_fuel._seen_by_overlap` cites B95, which went back to the pool

Location: `src/simcore/core/scene_fuel.py::_seen_by_overlap`, whose docstring says "The two-cell rule at read is B95."

The fold returned B95 to the pool, and B67 holds the rule (B67's body and `store_delta_fold.md` both say so). Failure scenario: the next session to claim B95 for an unrelated row leaves this docstring pointing at the wrong record. A grep finds no other B95 citation in src, tests, scripts or the backlog.

Fix (verified by grep only): change "B95" to "B67".

## Not findings

- **"(D, DP probe f)" → "(DP probe f)" in §1.2's Layout bullet.** This drops the **D** (derived) provenance tag from the bit-identical-to-unpadded claim. Every other DP citation in fire_solid keeps its D. The owner ruled this exact cut (P2's word payment), so it is not a finding. Its cost is that one claim no longer says its basis is our own run.
- **"as a copy" dropped from §1.2's flash bullet.** "Move to the ignited part" alone could read as the unignited part losing its profile, but the next sentence says "A zero-area part keeps its profile". The storage holds two full profiles per segment, so the contract is intact.
- **§1.3's "Fuel's and solid primitives' extents exceed 2 mm, so overlap sees containment".** This is correct both ways, and for piercing, with "extent" meaning a rod's or cylinder's diameter (above). §1.2's "0.02 m strip" rewording and §1.3's "6.2, its first, builds it" keep their meaning.
- **The floor applies to scenes with no fuel, and to v1/v2 scenes.** That makes it a read-time change for every scene version. The shipped fixtures' solids are 0.4 m or more (above), so no committed scene breaks. Whether it needs a version bump is the Wire lens's call.
- **No new physics law**, so no cross-grid test is due. The store stays grid-free, and the floor reads µm geometry, not cells.
