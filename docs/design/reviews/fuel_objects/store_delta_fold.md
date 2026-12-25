# 6.0b PR (2), the fuel store: delta round 1 on f35a6c7b and its fold

Seven lenses read the round-1 fold (f35a6c7b): Executor, Architecture, Wire integrity, Physics and resolution,
Trust boundary, Determinism and replay, Performance. Each report is `store_delta_<lens>.md` here.

## Round-1 statuses, as the delta readers set them

| Lens | Fixed | Deferred | Open | Rejected |
|---|---|---|---|---|
| Executor (E1–E8) | E1, E2, E3, E4, E5, E8 | E7 (trigger: PR (4)) | E6 | – |
| Architecture (A1–A7) | A3, A4, A5 | A1, A2 (owner's (c)), A7 | A6 (half fixed) | – |
| Wire (W1–W5) | W2, W3, W4, W5 | W1 (owner's (c)) | – | – |
| Physics (P1–P6) | P1, P5, P6 | P2, P3, P4 | – | – |
| Trust (T1–T5) | T1 (catalogue half), T2, T3, T4, T5 | T1 (crash half, owner's (c)) | – | – |
| Determinism (D1–D5) | D1, D2, D4, D5 | D3 (owner's (c)) | – | – |
| Performance (F1–F5) | F1, F2, F5 | F4 (B94) | F3, and T2's read half | – |

Trust confirmed the five ValueErrors the fold turned into TypeErrors are reached by no input today. Two future
paths reach them: a loader of stored fuel tables, and PR (4)'s `imagine`.

## New findings and what the author did

The status of each is the next delta round's to set (O25). Every guard named here was proven by deleting what it
guards; each file was restored and the suite rerun.

| Finding | What the author did |
|---|---|
| Ad1, Wd1, Td1, Ed4 (SHOULD-FIX): "the header never names a scene the build refuses" is false | The claim is withdrawn: `inputs.build`'s comment and its test's docstring now say what it judges (each entry against its recipe, before any grid), and that a header names only a built simulation's world (`recorder.header_of`), which is what holds the header to a buildable scene. The next commit's message corrects f35a6c7b's |
| Ad2, Wd2 (SHOULD-FIX): `name_object` unknown to the ownership scans | Added to `WORLD_EDITS` and `OUTCOME_CALLS`; a stray call planted in `applier.py` turns both scans red (2 failed) |
| Ed1 (SHOULD-FIX): no test guards the broad phase or the grown index | `test_the_broad_phase_sends_no_far_solid_to_the_exact_test_and_an_append_adds_one_box` counts exact tests and `_solid` calls over 20 spaced rods: red with the prefilter made all-true, and red with `appended`'s seeded index removed |
| Fd1 (SHOULD-FIX): the read's broad phase has a forcible worst case | The false statements are corrected: `overlap_index`'s docstring and B94 now give the worst case with its numbers (16,773,120 exact tests, 94.8 s CPU). The vectorised exact test, or a deferral to B94's trigger, is with the owner |
| Dd1, Ad6, Wd5, Fd2 (NIT): the index goes stale across `replace` at the same count, and a rebuild is silent | `Tables` keeps its index with the geometry column it was built from (`_Built`) and rebuilds when read with any other: a column is read-only, so the same array is the same geometry. `test_tables_replaced_at_the_same_count_judge_overlap_by_their_own_objects` is red with the identity check dropped; `test_tables_that_keep_their_objects_keep_their_overlap_index` is red with it always rebuilding |
| Pd1, Ed2 (NIT): sizes not normalised | `Placement` holds origin and sizes as whole µm in metres, so every table built from it is one set of bytes; the spellings test covers origin, radius and length over all three tables, each red with its own normalisation removed |
| Pd2 (NIT): "≤ 2 mm leaves nothing" | `_seen_by_overlap`'s and its test's docstrings: an extent above 1 mm is seen, 2 mm is a factor-2 margin, the rod's rule is on its diameter; §1.3 says "extents" |
| E6 (open from round 1), Ed5 (NIT): thin cylinders, and authored primitives below the tolerance | `test_a_rod_thinner_than_the_tolerance_overlaps_nothing` (0.4, 0.5 mm and 0.501 mm), red at 0.4 mm with `radius > 0` dropped; `test_crossed_rods_whose_reach_is_spent_at_the_others_end_do_not_overlap`, red with `a2 <= 0` as `< 0`. Ed5 itself, a 0.4 mm authored slat that fuel passes through unseen, is with the owner |
| Ed3 (NIT): the refusal's object id untested | `test_an_overlap_refusal_names_the_object_it_overlaps`, red with `[hit]` as `[0]` |
| Ad4, Wd3 (NIT): the insert-order check raised ValueError | TypeError, a programming error, as the five others |
| Ad5, Td3 (NIT): the red gate's `raises=TypeError` widened | The gate re-raises only its own precondition's TypeError; another message fails it as an AssertionError (proven by changing the message) |
| Ad3, Wd6, E7, Td2's future paths (NIT): deferrals no test or plan line holds | `checklists.md`, Step 6, lists each against its commit: Simulation owning the store (the store holds the object, Wd6; one holder of limits and components, A7), the digest commit (A2), a stored-table loader, and PR (4) (E7, the range check before an `imagine`d object is built) |
| Td2 (NIT): three rows marked `meets` with no reachable refusal | `FuelDraft.append`, `FuelStore` and `node_thicknesses_m` are `no input`; `Tables.solids` has a row |
| A6's second half | `fuel.judge`'s docstring and §1.3 say "before storing": the rows are built first |
| Wd4 (NIT): §5.1 says "slabs ≤ 2 mm" | "sizes ≤ 2 mm", no words added |

fire_solid stays at 5,903 words.

## The owner's rulings

Relayed by the coordinator: "agreed overall with your recomendations" (2026-12-24), and "agreed on rewording the B67
trigger" (2026-12-25). Each status below is the author's, set after the owner decided; the next delta sets its own.

- **Fd1, deferred** (author's, on the ruling): to B94, with its numbers. The fix is the exact test vectorised in integer
  µm with a differential test against `overlap.overlaps`; its trigger is the first scene or `imagine` batch from outside
  the repository (PR (4)'s `imagine`).
- **Ed5 (a), folded**: `scene_fuel.check_entries` refuses a solid primitive 2 mm across or less (a box's sides, a
  cylinder's diameter and height) with `too_small`, at read, with or without fuel; air is exempt. `SEEN_EXTENT_UM` is
  the one constant the catalogue and the scene share. Tests in `tests/test_scene_fuel.py`: five shapes at 2 mm refused,
  the same a micrometre over read, Ed5's 0.4 mm slat, an unnamed one named by its kind, thin air read. Red with `<=` as
  `<` (6 failed), the radius for the diameter (3), the check dropped (7), a box's z ignored (1). fire_solid §1.3 now
  says it ("Fuel's and solid primitives' extents exceed 2 mm"), paid for in its contact paragraph.
- **Ed5 (b)**: not B95, which went back to the pool. B67 already holds the two-cell rule at read, for authored and
  imagined geometry; its body records the floor, and its trigger is reworded to game scenes (owner, 2026-12-25), since a
  strict reading had it fire at `585bccd5` and #200 on format fixtures whose solids already meet the rule.
- **P2, folded**: fire_solid §1.2, "A rod's nodes are cylindrical shells.", with "(D, DP probe f)" as "(DP probe f)",
  "as a copy" dropped and the strip line's "0.02 m" said once. 5,903 words.
