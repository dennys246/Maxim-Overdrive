# Executor delta review: step 5b PR (1), the fold (d13fdff)

Read: `fold.diff` (9ae4edc to d13fdff), `fold_message.txt`, `fold.md`, round 1's `executor.md`, O214. Every run was in
my own copy (`exec-copy/`, a `cp -r` of `tree/`, then `git init` and one local commit so that
`test_every_shipped_body_and_item_file_loads_at_its_formats_current_version`'s `git ls-files` can run, and so each plant
is undone with `git checkout --`; `git status` was clean after every batch). I used the worktree's venv with
`PYTHONPATH=<copy>/src` and `PYTHONDONTWRITEBYTECODE=1`. The harness and plant lists are in `exec-tools/`
(`plant.py`, `plants.json`, `plants2.json`, `plants3.json`), and the output is in `exec-tools/run1.txt`.

**Counts: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

## What I ran

- **Baseline:** `test_body_spec`, `test_needs`, `test_item_types`, `test_human_archetype`, `test_fields`, `test_formats`,
  `test_converters`, `test_validation` and `test_tooling_config` gave **4070 passed, 0 failed**. That includes
  `test_fields.py::test_the_committed_artifact_is_the_registry_byte_for_byte` (round 1's B1) and the new
  content-loads test.
- **Branch coverage** of `simcore.core.body.*`, `item_types`, `converters` and `loaders` under the 5b modules plus
  `test_validation` and `test_fuel_catalogue`: the body modules and `item_types` are full. Loaders misses lines 122,
  201, 203, 256 and 265. Of these only 256 (`read_recipe_documents`' new `most=`) is in the fold, and
  `test_inputs.py` covers it.
- **The fold message's twelve plants, re-run: all twelve go RED.**
  | Plant | Red test |
  |---|---|
  | the initials' sort dropped | `test_initial_values_are_held_in_archetype_order_whatever_the_file_s_order` |
  | effector `initial` made optional | `test_an_effector_needs_an_initial_value_list` |
  | `_stem` back to the suffix-only check | 8 cases, among them archetype `a:b`, `..yaml`, `-x.yaml`, and the need and coupling names |
  | the step's `<` as `<=` | `test_a_step_of_exactly_the_radius_is_refused_and_one_millimetre_less_is_kept` |
  | `_inside_the_cylinder` call deleted | `test_a_point_outside_its_posture_s_cylinder_is_refused` (side and top cases) |
  | the normal's division dropped | `test_a_normal_within_the_tolerance_of_unit_length_is_rescaled_to_it` |
  | the i32 check as `if False` | `test_a_wire_scale_that_takes_a_value_past_the_wire_s_i32_is_refused[stores…]` |
  | the band's top check deleted | `test_a_band_needs_…[band3…range]` |
  | the initials' lower bound deleted | `test_an_initial_value_outside_its_bounds…[initial1…stores]` |
  | `MAX_ITEM_TYPES` at `2**16 - 1` | `test_the_index_holds_at_most_one_type_per_u8_number` |
  | chemistry's `units="C"` | `test_every_unit_a_format_annotates_is_in_the_one_vocabulary` |
  | `breached` as `"boolean"` | `test_the_wire_and_the_frames_take_their_units_from_the_one_vocabulary` |
- **My own plants of new fold code: 24 more.** 21 went red and 3 stayed green. The greens are findings X1, X3 and X4
  below.
  - Each wall of the cylinder was planted separately: the floor (`0 <=` dropped), the top (`<= height` dropped) and
    the radius (`>` as `>=`, which the wall-kept test catches). All red.
  - The i32 check's low end and `>` as `>=`: both red.
  - The initial's lower bound as `<`: red. The ends-kept test catches it.
  - Item listing at `MAX_RECIPES`: red.
  - The index read before the listing: red.
  - `Unit` accepting any `str`, and `Unit` accepting a `str` subclass: both red.
  - The duplicate-posture check, the instance's duplicate initial, and the need's duplicate initial (as
    `duplicate_key`, for both stores and effectors): all red.
  - The join posture taken as the last posture instead of the first: red.
  - The `tick_us` `ValueError`: red.
  - `BodyInstance.read` skipping `BODY_INSTANCE.read`: red.
  - The effector's `_scale` skipped: red.
  - The article fixed at "a": red.
  - `GRIP_MM` back to 698.25: red, through the byte-for-byte test.
  - The index's duplicate refusal naming the listed name as its field: red.
  - `stand_in` read from `params`: red.
  - A store's `params` dropped: red.
  - The band's out-of-bounds refusal naming the wrong field: red.
  - Re-planting round 1's N1 (`>` as `>=`) and N3 (`round` as `int`): both red now.

## Fold status: round-1 findings in my scope

| Finding | Status | Evidence from the tree |
|---|---|---|
| Exec B1, Arch A1, Wire B1: `fields.md` stale | **fixed** | the byte-for-byte test passes on d13fdff |
| Exec S1: the step's edge | **fixed** | `<` as `<=` goes red |
| Exec S2: the band's top | **fixed** | the plant goes red (the `[0.0, 101.0]` row) |
| Exec S3: an initial below the store | **fixed** | the plant goes red (the `-0.5` row), for stores; the effector rows share `_initial` |
| Exec S4: the normal's renormalisation | **fixed** | the plant goes red |
| Exec N1: `per_act == capacity` | **fixed** | `>` as `>=` goes red |
| Exec N2: sorting untested | **open (half)** | `Store.initial`'s sort is held (plant red). `BodyInstance.read`'s `sorted(stores.items())`, the other half of N2, is still unguarded: the plant `MappingProxyType(stores)` stays green over 3563 tests. `fold.md` says "fixed" (see X3) |
| Exec N3: rounding untested | **fixed** | `round` as `int` goes red (see X6 on the test's name) |
| Exec N4, Wire N3: index read before the count | **fixed** | reordering goes red; the listing at `MAX_RECIPES` goes red; the docstring now says `FileNotFoundError`. The new bound's off-by-one is unguarded (X1) |
| Trust S3: wire-scale overflow | **fixed** | the deleted check, the low end and the boundary (`>=`) each go red |
| Trust S5: repeat as `out_of_range` | **fixed** | the deleted duplicate check goes red, as `duplicate_key`, for stores and effectors |
| Arch A5, Trust S2: u8 | **fixed** | `2**16 - 1` goes red; I measured that 255 types plus the index load |
| Arch A7, Physics SF2, Trust N4: the cylinder | **fixed** (mechanism) | every wall's plant goes red. Whether the human's offsets are right is Physics' call |
| Wire S3: posture order | **fixed** | the duplicate check and the first-posture plant both go red |
| Trust S1: builders marked "meets" | **fixed** | removing `BodyInstance.read`'s format read goes red; the gate rows now say "no input" for builders after a format |
| Trust N2, Arch N3: one name rule | **fixed** | the suffix-only plant goes red (8 cases). The identity-key half is now unpinned (X4) |
| Trust N6: `tick_us` | **fixed** | the plant goes red (`0`, `2.5`) |
| Trust S4: `Refused.field` carried input | **fixed** | the index's field plant goes red |
| Arch A2, Wire S1, S2: units closed | **fixed** (as far as the tests reach) | the chemistry, frame and `Unit` plants go red; the catalogue and bridge units come from `catalogue.UNITS` and `frames.QUANTITIES`, both held |
| Arch A9: per-store params | **fixed** | the plant goes red |
| Bio SF-2: `stand_in` apart | **fixed** (shape) | the plant goes red. The no-reader test is PR 3's, as `fold.md` says: deferred, with a trigger, agreed |
| Bio SF-1, O214 R2: effector initials | **fixed** (shape). Its guarantee is not held: see X2 | |
| Wire S6: content loads | **fixed** | the new test passes once the copy is a git checkout. It needs `git ls-files`, as the other tracked-file tests do |

## New findings

### SHOULD-FIX

**X1. `loaders.py::load_item_types`, `most=MAX_ITEM_TYPES + 1`: the new count's boundary is untested.**

- The plant `most=MAX_ITEM_TYPES` (drop the `+ 1` that makes room for the index) stays green over the four 5b
  modules (103 passed).
- The only test is `test_an_item_directory_is_counted_before_its_index_is_read`. It writes 257 entries, which both
  bounds refuse.
- The current code is correct: I measured a directory of 255 types plus `type_index.yaml` loading 255 types.
- Failure scenario: someone tidies the `+ 1` away, and a world at the u8 ceiling, with 255 numbered types, refuses its
  whole item directory as `over_budget`. No test notices. The round-1 rule this fold applied to the step (S1) applies
  here too.
- Fix (unverified as a commit, verified as behaviour): a case that loads exactly 255 types plus the index. My probe
  did that in about a second.

**X2. `need_files.py::_EFFECTOR` and `_initial`: `initial: []` loads, so O214 R2's "a body's effectors hold a value
from `join`" has no guard and no tracked owner.**

- I measured the probe need with `effectors.draw.initial: []` and `stores.level.initial: []`. It loads, with empty
  `initial` maps.
- `test_an_effector_needs_an_initial_value_list` deletes the key. So the plant it was proven by (`required=False`)
  shows that the key is required, not that a value is.
- Nothing in the tree, and no line of `checklists.md`'s "From PR 1's review" list, says what happens when a body joins
  with an archetype that a need's store or effector lists no initial for. That list's Trust S6 item covers the
  instance's overrides, not a missing default.
- Failure scenario: a need file ships without `probe` (or a new archetype's) line under `initial`. PR 2's `join`
  builds the body with no value for that effector. Either it raises deep in the store, or a later default fills in a
  value no file states. Both are the failure R2 exists to prevent.
- Fix (unverified): name a stage and a test for "every archetype a world loads has an initial for every store and
  effector of every registered need", at registration or `join`, and add it to the checklist. Then the guard is
  tracked, as the fold did for SF-2 and SF-3.

### NIT

**X3. `archetype.py::BodyInstance.read`, `sorted(stores.items())`: untested.** This is the half of round-1 N2 that the
fold left out. The plant goes green over 3563 tests. `fold.md` marks N2 "fixed". It is half fixed.

**X4. `loaders.py::_stem`, the identity-key call after `_DATA_FILE`: untested since the fold.**

- With the regex in front, `identity_key` adds only the 64-character limit.
- The plant `return path.stem` stays green, and so does `load_item_types` using `p.stem` instead of `_stem`.
- I measured that a 65-character need-file name is refused `bad_identity_key` today, by a line no test pins.
- Failure scenario: someone treats the call as redundant after the regex and deletes it. Then a 65-character
  archetype name reaches a join line and `welcome`, which are held to identity keys.

**X5. Stale references to the renamed test module.**

- `content/items/type_index.yaml:2` says "tests/test_items.py holds the list to a golden".
- `docs/plans/next_steps/5b_code.md:141,145` runs `tests/test_items.py` in its command lines.
- That file is now `tests/test_item_types.py`, so the plan's commands fail with "file or directory not found".

**X6. `test_body_spec.py::test_a_step_rounds_half_to_even_and_never_truncates`: the name claims half-to-even, but the
case is 149.95 mm, not a tie.**

- It pins rounding against truncation, which was N3's point.
- It does not pin the tie rule: `math.floor(x + 0.5)` also gives 150. That follows from the arithmetic; I did not
  plant it.
- A tie at T3 needs `speed_m_s` with an exact .5 mm step (1.425 m/s gives 142.5 mm, in binary only approximately),
  so either rename the test or drop "half to even".

## Not in my lens

- Whether `GRIP_MM = 662.7` is D34's per-subject median, and whether the 425 mm lean is cited correctly, is Physics'
  call. The plant shows only that the generator and the committed file agree.
- The i32 check refuses a store bounded at exactly `-2**31`, which an i32 can hold. That is conservative and
  symmetric, not a defect. I mention it only so no one reads the low-end test as an exact i32 boundary.
