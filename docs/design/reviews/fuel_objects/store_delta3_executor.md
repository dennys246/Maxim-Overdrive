# Executor, delta round 3: 6.0b PR (2)'s fold (567557d6)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| Ee1 (NIT) inputs comment puts extent and overlap at construction | fixed | `inputs.build`'s comment now says `Scene.from_dict` has judged the extent and overlap with solid primitives, and that fuel against fuel and the store's limits wait for construction. `test_a_fuel_entry_its_catalogue_refuses_refuses_the_world`'s docstring says the same. This matches the code: `Scene.__post_init__` → `check_entries` (scene.py:428-429) does the extent and solid-overlap checks. The trailing header clause rests on `recorder.header_of` taking a built simulation, which Architecture and Wire accepted at delta 2 |
| Ee2 (NIT) `_crossed`'s `b2 <= 0` half untested | fixed | `test_crossed_rods_whose_reach_is_spent_at_the_others_end_do_not_overlap` is now parametrized on `swap`. With `b2 <= 0` changed to `b2 < 0`: 1 failed (`[True-0-False]`) across test_overlap, test_scene_fuel, test_fuel_objects and test_fuel_catalogue (266 passed). With `a2 <= 0` changed to `a2 < 0`: 1 failed (`[False-0-False]`). Both halves are now guarded |
| Ee3 (NIT) `_seen_by_overlap` cites B95 | fixed | The docstring cites B67. A grep for `B95` over src, tests, scripts and docs outside `reviews/` finds nothing |
| Ee4 (NIT) the cylinder "micrometre over" case rests on a float tie | fixed | The case is now `radius_m=0.001001`. `0.001001 * 1e6` is `1000.9999999999999`, which rounds to 1001 and is not at a tie. The new `test_a_cylinder_is_judged_on_its_diameter_in_whole_micrometres` refuses 1000.4 µm. It is the only test that goes red when the scene's cylinder radius is rounded up (`math.ceil` at scene.py:168): 1 failed, 54 passed |
| E7 (round 1) | deferred (unchanged; trigger 6.0b PR (4), the variants) | `docs/plans/checklists.md:366` still holds it |
| Ed5 (b) | deferred (unchanged; trigger B67's `lands_with`: V6's scene check or the first branch that adds a game scene, format fixtures don't count, owner 2026-12-25) | B67's front matter carries the reworded trigger. Its body now names `out_of_range` and records Ae2's "one check" note and Determinism's whole-micrometre note |

On other lenses' findings, where the fold touches mine:
- **Ae1 (Architecture):** the commit's proof reproduces exactly. With `RefusalCode.TOO_SMALL` put back at `scene_fuel._seen_by_overlap`, test_scene_fuel, test_inputs and test_fuel_catalogue give **6 failed**, 190 passed, 3 xfailed. The six are the five `test_a_solid_primitive_2_mm_across_is_refused_with_or_without_fuel` cases and `test_a_stick_through_a_paper_thin_slat_is_refused_by_the_slat`. The code change matches subcell_solids §11.3: zero volume "becomes `out_of_range`". I set no status; Architecture owns it.
- **Pe2 (Physics):** it shares Ee4's fold and is covered by the same evidence. I set no status.
- **D tag (owner, 2026-12-26):** fire_solid §1.2 reads "(D, DP probe f)". `len(text.split())` is 5,903 in both my copy and the tree. §1.3 lost only "judged" ("…by over 1 mm, on its geometry, never its box"), so the rule (geometry, not box) is intact. Whether the prose reads well is for Physics or Architecture to judge.

## What I checked

- **Read:** the brief, `commit.txt`, `store_delta2_fold.md` (including "With the owner"), my delta-2 report, every non-report hunk of `diff.patch` (fire_solid, checklists, B67, inputs.py, scene_fuel.py, test_inputs, test_overlap, test_scene_fuel), subcell_solids §11.3, and B67's front matter.
- **Confirmed** that `simcore.__file__` resolves to `<scratchpad>/review_delta3/executor/src/simcore/__init__.py`.
- **Baseline:** test_scene_fuel, test_overlap, test_inputs, test_fuel_objects, test_fuel_catalogue and test_lint_gates give 320 passed, 3 xfailed.
- **4 mutations, each restored from `<scratchpad>/review_delta3/tree`:**
  1. Ae1, `TOO_SMALL` back: 6 failed. This matches the commit.
  2. Ee2, `b2 < 0`: 1 failed. This matches the commit.
  3. Mine, `a2 < 0`: 1 failed. The swap did not break the original half.
  4. Mine, `math.ceil` on the scene cylinder's radius: 1 failed. Only the new cylinder test catches it.
- **Grep:**
  - `too_small` is still produced only by `imagination.py:247` and `scene.py:76`, which predate this PR and are two of §11.3's named producers. No fourth producer is left.
  - `B95` has no live citation.
- **Clean copy:** afterwards, `diff -r` of src, tests and scripts against `<scratchpad>/review_delta3/tree` is clean.
- **Not verifiable from an export:** the commit's suite count (10,984 passed, 72 skipped, 15 xfailed, 1 failed, specgen1b's frozen-tree test, which refuses an uncommitted tree), ruff, mypy, `lint_standards`, `lint_records` and coverage. The gate's PASS line is still owed on 567557d6, on the mini.

## New findings

None.

## Not findings

- **"A micrometre over" for a cylinder's diameter is really two micrometres (2,002 µm).** A diameter is twice a whole-micrometre radius, so 2,001 µm cannot be authored. The new test's docstring states the rounding-before-doubling rule, which covers what my Ee4 fix asked to have said. The test name's "a micrometre" is loose for that one case only.
- **The new docstring writes "um" where the rest of the file writes "µm".** This is cosmetic.
- **The `inputs.build` header clause stays.** It now rests on `recorder.header_of` (a header comes only from a built simulation), not on `inputs.build`'s checks. This is the replacement claim Architecture and Wire set as fixed at delta 2. `store_fold.md`'s row marks the old clause false and withdrawn.

Statuses: 4 fixed (Ee1–Ee4), 2 deferred (E7, Ed5 (b)), 0 open, 0 rejected.
