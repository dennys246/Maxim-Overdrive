# Executor, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| E6 (round 1, open at delta 1) | fixed | `tests/test_overlap.py::test_a_rod_thinner_than_the_tolerance_overlaps_nothing` goes red at 400 µm with `_shrunk`'s `radius > 0` dropped (and so does `test_the_index_gives_the_exact_tests_first_overlap`). `test_crossed_rods_whose_reach_is_spent_at_the_others_end_do_not_overlap[0-False]` goes red with `a2 <= 0` as `< 0`. Both branches that E6 named are now guarded. The symmetric `b2` half is not (Ee2). |
| E7 (round 1) | deferred (reason: no variant with an unwritten loading exists before the variants; trigger: 6.0b PR (4), `imagine` and the variants) | `docs/plans/checklists.md`, Step 6, now holds it: "a recipe with a variant whose loading isn't written tests `initial_density`'s default (E7)". At delta 1 it was recorded nowhere. Now it is. |
| Ed1 | fixed | `test_the_broad_phase_sends_no_far_solid_to_the_exact_test_and_an_append_adds_one_box` is red with the prefilter OR-ed `True` (1 failed) and red with `appended`'s `_built=` removed (2 failed, with the keep-index test). It is also red under "always rebuild". |
| Ed2 | fixed | `test_two_spellings_of_one_placement_store_the_same_bytes` covers origin, radius and length over all three tables. With `Placement`'s size normalisation removed, `[radius]` and `[length]` go red. With the origin's removed, `[origin]` goes red. `_geometry` no longer normalises, so `Placement` is the one site, and it is the guarded one. |
| Ed3 | fixed | `test_an_overlap_refusal_names_the_object_it_overlaps` goes red with `[hit]` as `[0]`. |
| Ed4 | fixed (the claim) | The header claim is withdrawn from `inputs.build`'s comment and its test's docstring. The rewording misplaces one judgement (Ee1, NIT). |
| Ed5 (a) | fixed (owner's ruling, 2026-12-24; the author's "folded" is confirmed) | `scene_fuel._seen_by_overlap` runs from `check_entries`, which `Scene.__post_init__` calls unconditionally, so it applies with or without fuel. All four commit proofs reproduce with the exact counts: `<=`→`<` 6 failed, radius for diameter 3, the check dropped 7, a box's z ignored 1. My own mutations are also red: a cylinder's height ignored (1), air no longer exempt (3), the kind name replaced (1), and `SEEN_EXTENT_UM` halved (10, across scene and catalogue). `check_entries` has its gate row (`gate_rows_fuel.py` line 24). `test_formats` (3,859) passes, so no committed scene fixture is refused. |
| Ed5 (b) | deferred (reason: the two-cell rule is B67's; trigger as the owner reworded it 2026-12-25: V6's scene check, or the first branch that adds a game scene) | The B67 body records the 2 mm floor and the history of the trigger. No new row was added. The code still cites B95 for it (Ee3). |

On other lenses, where the fold touches mine:
- **P2 (Physics):** `test_a_rods_nodes_as_cylindrical_shells_hold_its_volume` can fail. It goes red in all three radii with the node remainder moved by 1e-6, and in all three with the side area's factor 2 dropped. Both proofs in the commit reproduce. I set no status. Physics owns it.
- **Ad2/Wd2:** a `grid.name_object("x")` planted in `applier.py` turns both scans red (2 failed), which reproduces the commit's proof.
- **Ad5/Td3:** with the precondition's message changed in `scene.py`, the red gate fails.

## What I checked

- **Read:**
  - the brief and the commit message;
  - `store_delta_fold.md` and my delta-1 and round-1 reports;
  - every `src/`, `tests/` and `scripts/` hunk of `f35a6c7b..c4b58c4a`;
  - B67, B94 and the new lines in `checklists.md`.
- **Confirmed** that `simcore.__file__` resolves inside my copy.
- **Baseline run:** `test_scene_fuel`, `test_fuel_objects`, `test_overlap`, `test_inputs`, `test_fuel_catalogue`, `test_ownership` and `test_lint_gates` gave 425 passed and 3 xfailed. `test_formats` gave 3,859 passed.
- **22 mutations** with a restoring harness, plus 1 by hand. Every one reproduces as stated, or is a mutation of my own that goes red. The one exception is `b2 <= 0`→`< 0`, which survives (Ee2).
  - Ed5 (7): `<`, radius, drop, z, height, air, kind name.
  - P2 (2).
  - Ed1 (2).
  - Ed3 (1).
  - Stale index (2): identity check dropped (1 red), always rebuilt (2 red).
  - Spellings (2).
  - E6 (3).
  - The red gate's message (1).
  - `SEEN_EXTENT_UM` (1).
  - The ownership plant (1).
- **Clean copy:** `diff -r` of src, tests and scripts against `<scratchpad>/review_delta2/tree` is clean afterwards.
- **Probes:**
  - Inside `inputs.build`, a fuel entry outside the extent is refused `outside_extent`, before construction (Ee1).
  - `0.0010005 * 1e6` evaluates to `1000.5000000000001`, which rounds to 1001 (Ee4).
  - `frozen_columns` always copies (`readonly.frozen`), so any new objects mapping gets a new geometry array and a rebuilt index.
- **Not verifiable from an export:**
  - the commit's suite counts (10,980 and 11,161), which were run on the mini;
  - coverage;
  - `lint_standards`;
  - the 5,903-word count, which is not my lens.

## New findings

**Ee1, NIT: `src/simcore/core/inputs.py::build` (its comment) and `tests/test_inputs.py::test_a_fuel_entry_its_catalogue_refuses_refuses_the_world` (its docstring).**
- The new text says "overlap, the world's extent and the store's limits are judged at construction" (the docstring says "overlap, extent and the store's limits are construction's").
- That is not where they are judged. Extent containment, and overlap with solid primitives, are judged at read by `scene_fuel.check_entries`, inside `Scene.from_dict`, which `inputs.build` calls on the line before.
  - Probe: `build(_fuelled(origin_m=[-1.0, 2.0, 0.45]))` is refused `outside_extent` by `inputs.build`.
  - Only two judgements wait for construction: fuel against fuel, and the store's limits and counter.
- Failure scenario: Ed4's fold exists to make this comment accurate. A reader who trusts it assumes a header can name an out-of-extent scene, and adds a redundant check or reasons wrongly about what `Identity` guarantees.
- Fix (unverified, comment only): "fuel against fuel and the store's limits and counter are judged at construction".

**Ee2, NIT: `src/simcore/core/overlap.py::_crossed`, the `b2 <= 0` half.**
- E6's fold tests `a2 <= 0` in one argument order only. Mutating `b2 <= 0` to `b2 < 0` leaves `test_overlap.py` green.
- Failure scenario: with `b2 == 0` (b's axis exactly its radius before a's end), `_within_sum(d, a2, 0)` returns True for `|d| < √a2`. Two rods that only touch at a line are then reported overlapping, and a fuel entry is refused `space_taken` wrongly.
- Fix (verified): the same crossed case with the arguments swapped, `overlaps(along_y, along_x, tol_um=0) is False`. As a temporary test it passes as committed and goes red under the mutant. It was deleted afterwards.

**Ee3, NIT: `src/simcore/core/scene_fuel.py::_seen_by_overlap` (its docstring).**
- It ends "The two-cell rule at read is B95."
- The fold returned B95 to the pool and put the rule under B67 (commit message; `store_delta_fold.md` line 60). `grep B95` over src, tests, scripts and docs finds only this line and the fold record.
- Failure scenario: the next branch to take B95 for an unrelated row turns this citation into a pointer to the wrong rule. `lint_ids` did not catch it.
- Fix (unverified): cite B67.

**Ee4, NIT: `tests/test_scene_fuel.py::test_a_solid_primitive_a_micrometre_over_2_mm_is_read[cylinder diameter]`.**
- The case authors a radius of `0.0010005` m. A diameter is `2 * round(r_um)`, so 2,001 µm cannot be authored, and this case reads only because `0.0010005 * 1e6` is `1000.5000000000001`, which `round` takes to 1,001.
- It tests 2,002 µm, not "a micrometre over", and it rests on float representation at a tie. A radius one ulp lower would round to 1,000 under banker's rounding and be refused.
- Failure scenario: none today. A change in how `_um` rounds, or the same idiom copied with another value, gives a spurious red, or a "micrometre over" case that is really refused.
- Fix (unverified): radius `0.001001` (2,002 µm diameter), with a comment that a diameter is even in micrometres.

## Not findings

- **`Tables._built` keyed on the geometry array alone, though `_solid` also reads `kind`.** A new objects mapping always goes through `frozen_columns`, whose `frozen` copies every array. So a swapped `kind` always comes with a new geometry array, and the index is rebuilt. A same-array, different-kind table can only be built by bypassing `frozen_columns`.
- **The red gate's try/except** re-raises only its own precondition. A different TypeError becomes an AssertionError, which `raises=TypeError` does not accept, so the gate fails (proven).
- **The P2 test computes the shell volume itself.** Its power is "the profile reaches the axis" plus "the area is 2πr per length". Both mutations catch it, and the planar assertion pins the factor the doc distinguishes. That is enough for a test of a reading the code does not yet consume.
- **The gate-row moves to `no input`** (`FuelDraft.append`, `FuelStore`, `node_thicknesses_m`) and `Tables.solids`'s row: `test_lint_gates` passes on the copy.
- **`Topology`'s ValueError→TypeError:** the updated test asserts the type and message, and the window rollback is still asserted.

Statuses: 6 fixed (E6, Ed1, Ed2, Ed3, Ed4, Ed5 (a)), 2 deferred (E7, Ed5 (b)), 0 open, 0 rejected.
