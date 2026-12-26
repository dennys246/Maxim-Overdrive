# Wire, delta round 3: 6.0b PR (2)'s fold (567557d6)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| We1 (NIT: `_seen_by_overlap` cites B95) | fixed | `scene_fuel.py::_seen_by_overlap` docstring: "The two-cell rule at read is B67." A grep for `B95` over `src scripts tests docs` outside `docs/design/reviews/` finds nothing. |
| We2 (NIT: `store_fold.md` row keeps the withdrawn header clause) | fixed | The A1/W1/D3/E1/T1 row now says the clause "was false and is withdrawn (`store_delta_fold.md`, Ad1)". `store_delta_fold.md:28` holds Ad1/Wd1/Td1/Ed4. The commit message corrects c4b58c4a's "corrected" first. |
| W1 (round 1, crash on a v3 scene with fuel) | deferred (owner's (c)), unchanged | The strict red gate `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` (`xfail`, `raises=TypeError`, line 256) is still XFAIL. The trigger is Simulation owning the store. |
| Wd6 (red gate assertion weaker than its name) | deferred, unchanged | `checklists.md:358`: "its test also asserts the store holds the object (Wd6)". The trigger is the same commit. |
| Fd1 (author's, on the owner's ruling) | deferred, confirmed | B94 is untouched by this fold. Its `lands_with` is still "the first scene or `imagine` batch from outside the repository…", and its body keeps Fd1's case. |
| Ed5 (a) | fixed (recoded; from my lens) | The caller is unchanged (`Scene._check_fuel` → `check_entries` → `_seen_by_overlap`, every scene). The code is now `out_of_range`, `field="primitives"`, an existing code (`generated/refusals.md:19`, "stage 1, value, stage 2, load"), so there is no new code and (c) holds. The gate row (`gate_rows_fuel.py:24`, `check_entries`) is kept. B67's record and the generated row both say `out_of_range`. Nothing outside reviews names `too_small` for the floor (grep over `src scripts tests docs data content`). |
| Ed5 (b) | deferred, confirmed | B67's `lands_with` is unchanged and matches the 2026-12-25 wording. The body's new sentences (Ae2, Determinism's 2.0005 mm note) are additions to the row the fold record names, not a new row. |
| Ae1 (Architecture, SHOULD-FIX; set from my lens because it is a refusal contract) | fixed | `subcell_solids.md` §11.3 lists `out_of_range` for "a part under the minimum thickness, a zero volume…" (line 438). The line "`too_small` is produced by nothing" (455) names three producers, and the floor is not a fourth any more. Mutation: with `TOO_SMALL` back in `_seen_by_overlap`, `test_scene_fuel.py` gave 6 failed, which reproduces the commit's count. Restored. |
| Ee1 (Executor, NIT; a comment claim, so set from my lens) | fixed | The `inputs.py:160-163` comment now says `Scene.from_dict` has judged extent and overlap with solid primitives, and that fuel against fuel and the store's limits are construction's. That is true on the shipped path: `Scene.__post_init__` → `_check_fuel` → `check_entries` refuses `outside_extent` and `space_taken` against solids. `check_entries` builds no index over entries, so fuel-vs-fuel is not judged there. The test docstring (`test_inputs.py:250`) agrees. |
| Ee2 (Executor, NIT; I checked the commit's proof) | fixed | The swap parametrisation exists. Mutation `b2 <= 0` → `b2 < 0` in `overlap.py:98` gave 1 failed (`[True-0-False]`), as claimed. Restored. |
| Pe1 (Physics, NIT; a checklist line) | deferred, trigger checked | `checklists.md:354-356` names the test (`test_a_rods_nodes_as_cylindrical_shells_hold_its_volume`, which exists at `test_fuel_objects.py:522`) and the trigger (the conduction step's node-volume function). Physics owns the call. |
| D tag (owner, 2026-12-26) | done as ruled | §1.2:69 reads "(D, DP probe f)". §1.3:81 reads "by over 1 mm, on its geometry, never its box". `len(text.split())` = 5,903. The cut word was "judged": the rule (geometry, never the box, over 1 mm, against fuel and authored solids) stays whole, and the bullet's lead "Overlap and contact are judged on present geometry" still carries the verb. |

## What I checked

- Read: the brief, `commit.txt`, the full 18-file diff (code and doc hunks line by line; the seven new delta-2 reports skimmed as data), `store_delta2_fold.md`, my delta-2 report, fire_solid §1.2–§1.3, subcell_solids §11.3, B67 (record and generated row), B94's trigger, and `checklists.md` 340–360.
- Greps (explicit roots only), 5:
  - `too_small`/`TOO_SMALL` over `src docs scripts tests data content`;
  - `B95`;
  - `DP probe`;
  - `2 mm`/`out_of_range` in fire_solid, the 6.0b plan and the checklists;
  - `check_entries`/`_seen_by_overlap` in the gate rows.
- Ran from my copy, with `simcore` resolving inside it (`<venv>`):
  - `test_scene_fuel test_overlap test_inputs test_fuel_objects test_refusals test_lint_gates test_scene_v1 test_formats`: 4,215 passed, 3 xfailed.
  - `test_records.py`: 110 passed, 1 failed (`test_lint_records_runs_alone_on_this_repository` needs git, so I couldn't verify it).
- 2 mutations, both reproducing the commit's counts (6 failed; 1 failed), each restored.
- Afterwards, `diff -r` of src, tests and scripts against `tree` was clean.
- I couldn't verify the commit's fast-suite count (10,984 passed, 1 failed, the frozen-tree test) or its mini PASS line in an export.

## New findings

None.

## Not findings

- `inputs.py`'s comment still ends "so it never names a scene the build refuses", the phrase `store_fold.md` now calls false and withdrawn. The withdrawn claim grounded it in `inputs.build`'s judgement. The comment grounds it in `recorder.header_of`, which takes a built `Simulation`, and that is true (my delta 2 traced every header producer). Same words, different and correct holder.
- `out_of_range` for a scene primitive fits §11.3's class table ("a part under the minimum thickness"), and its registry stages include load.
- The new test `test_a_cylinder_is_judged_on_its_diameter_in_whole_micrometres` discriminates. A cylinder's radius is held in integer µm before `_extents_um` doubles it, so 1000.4 µm gives 2000 (refused). A double-then-round implementation would give 2001 and read, and the test would go red.
- B67's new 2.0005 mm sentence agrees with `_extents_um`, which takes `hi - lo` of separately rounded ends.
- The fold record's Wire row matches my delta-2 statuses exactly.

Statuses, 12 rows:
- 7 fixed: We1, We2, Ed5 (a), Ae1, Ee1 and Ee2, plus the D tag (done as ruled).
- 5 deferred: W1, Wd6, Fd1, Ed5 (b) and Pe1.
- 0 open, 0 rejected.

New: none.
