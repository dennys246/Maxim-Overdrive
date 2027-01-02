# Delta 4 review: kindle into a fuel object is refused (Executor + Architecture + Trust boundary)

Reviewed the export at `scratchpad/export_refuse`. Imports landed there: `simcore.__file__` =
`.../export_refuse/src/simcore/__init__.py`. I ran mutations in my own copy, `scratchpad/mut_d4`, and restored it
afterwards (diff against the export is clean).

## Findings

### SHOULD-FIX 1: `src/simcore/core/body/held.py::_target`: a kindle aimed exactly at a rod's curved side, in the wire's own integer mm, lights the wall behind the rod
- **Failure scenario.** Take `tests/_fuel.rod()` (centre (2.0, 0.42), r = 0.02, standing 0 to 40 mm off `wall_south`) and
  the crouched runner from `_crouched_beside_the_rod`. `Kindle((2000, 440, 600), 30)` returns **success, region
  `wall_south`**. So do `(2020, 420, 600)` and `(2016, 432, 600)`. `(2000, 439, 600)` is refused `object_only_region`.
  Of the 12 integer-mm points exactly on the rod's rim (dx² + dy² = 20², in mm), **9 are missed**:
  `object_holds` returns False for all but (0, −20), (−12, −16) and (12, −16). Every missed point is within 50 mm of
  the wall, so it goes to the wall. That is the outcome the ruling forbids ("not passed to the cell region behind it"),
  at points O299 point 2 says belong to the object ("the surface belongs to the object").
- **The cause.** `point_mm` is converted to float metres, and the curved side is judged by float squared distance.
  For example 0.44 − 0.42 = 0.020000000000000018, and its square 0.0004000000000000007 is greater than 0.0004.
- **Is the test substitution honest?** Numerically, yes: I reproduced the author's claim. But the comment says the
  exact side "may fall either way". For every wire-exact rim point it lands deterministically, and the result is a
  lit wall. The substitution (`IN_ROD_SKIN`, 1 mm inside) avoids exactly the case that exposes this. Flat faces are
  exact, as claimed: `(2000, 400, 600)` and the top end `(2000, 420, 900)` are refused.
- **Owner context.** The owner ruled floats for point 8, and that ruling was about `point_m` strikes, whose input is
  already a float. A kindle's input is whole mm and a shape's bounds are whole µm, so an exact integer test costs
  nothing.
- **Fix (verified as a prototype).** In my copy I replaced `_target`'s float check with an integer test: p_µm =
  mm × 1000, box intervals, and cylinder `dx*dx + dy*dy <= r*r` in µm integers. All 6 e2e points above were then
  refused, while `(2000, 420, 901)` still lit the wall, and `tests/test_object_only.py` + `tests/test_bodies.py` passed
  (95 passed, 2 xfailed). The real fix belongs in `fuel_geometry` (a `holds_um` with a closed-form test), with no local
  imports, plus a rim test at (2000, 440, 600). The alternative is for the owner to rule explicitly that point 8's
  floats also cover kindle rim points, and the test comment then says so. This is the owner's call.

### NIT 1: `src/simcore/core/body/held.py::_target` / `src/simcore/core/kindle.py` (marker): 6.1b's removal of the new refusal isn't marker-tracked
The `TEMPORARY(phase1/torch-pilot)` marker in kindle.py names only "the box target rule", and
`docs/plans/next_steps/6_1b_torch_pilot.md` says nothing about object-only targets or this refusal (grep: no hits). The
only tracking is `docs/plans/checklists.md` ("Kindle's target", step 6 section). If 6.1b builds torch_pilot §3
(objects are candidates) and leaves `_target` alone, the refusal silently shadows the new rule until a test hits it.
Suggested fix (unverified): extend the kindle.py marker's reason to name `held._target`'s refusal, or add a line to
the 6.1b brief.

### NIT 2: `tests/test_object_only.py::test_a_kindle_at_or_into_a_fuel_object_lights_nothing` doesn't pin the body state
The test asserts no pilot and unchanged sources. It doesn't check that the restrike `ready` tick or the item are
unchanged. Mutation M4 (`_spend` moved before `_target`) survives, but the torch has no consumable, so that mutation
can't be observed today. The code is correct: the raise comes before `_spend`, before the pilot, and before the source
write. Optional: also assert that `pilots.ready` is unchanged.

### Checked, no finding
- **Refusal order.** The new refusal sits inside the target step: after igniter, limits, live pilot, restrike wait and
  reach, and before `not_on_surface`, `ambiguous_point` and pilot-on-region. No earlier refusal changes. Mutation M5
  (object excluded from candidates after the refusal removed) fails 2 tests.
- **The code `object_only_region`.** `CLASSES` already has it as `_c(_M, _2)`. `docs/generated/refusals.md` row
  "membrane, stage 2". `tests/test_stimuli_rows.py::_EXPECTED_STAGE_2` classes it as `_TARGET` (never told, D15),
  like `not_on_surface`. No per-act code list in src, scripts, gate rows or protocol enumerates kindle's codes, so
  nothing is stale. tile_and_client §3.2 / torch_pilot §3 describe the 5b and 6.1b rules and link fire_solid §2, the
  owner (not a restatement).
- **Points.** Conversion: `c / 1000` and `(c*1000) / 1e6` are the same correctly rounded float, so flat faces are
  exact. A slab is its box. A burnt-out object is still refused, since `object_only` and `object_holds` ignore state
  (point 6). A point inside the box but outside the shape reaches the wall: `ROD_CORNER` succeeds on `wall_south`.
- **Tests fail without the fix.** Each mutation broke the tests listed:
  - M1, refusal loop removed: INTO_ROD and IN_ROD_SKIN fail.
  - M2, box instead of shape: ROD_CORNER fails.
  - M3, always refuse: BESIDE_ROD and ROD_CORNER fail.
  - M5: 2 tests fail.
- **Layering.** `lint-imports --no-cache`: 18 kept, 0 broken. body.held importing core.fuel stays inside the core;
  skip-layer forbids `body.*` and `fuel` only to adapters, protocol and host.
- **Determinism and replay.** Every committed replay log with a kindle (`tests/fixtures/replay/v2/alley*.log`) runs on
  `alley_box.yaml`, which has `fuel: []`, so the new loop is empty. `test_replay.py`, `test_determinism.py` and
  `test_ownership.py`: 282 passed.
- **Suites.** `test_object_only`, `test_bodies`, `test_act_validation`, `test_stimuli_rows` and `test_refusals`:
  454 passed, 6 xfailed, 1 skipped (the 0.1 m tier gate, pre-existing).
- **Tooling.** ruff check and format are clean on the 5 files. mypy is clean on held.py and applier.py. `lint_sizes`
  reports nothing. held.py is 136 lines, applier.py 271.
- **Docs.**
  - `fire_solid.md` is 5,901 words, exactly at the cap.
  - The O299 record quotes "agreed, refuse for now and find out what 6.1 does", its title now says "its points ruled
    the same day", and the generated indexes match.
  - No stale "pending" remains for O299 or kindle in the touched files.
  - The §2 lead and the kindle table row state the refusal.

## Does the fold meet the ruling?
**Not fully.** A point strictly inside a shape, a flat face, and a box corner outside the shape all behave as ruled.
A wire-exact point on a rod's curved side still passes to the wall behind (SHOULD-FIX 1), unless the owner rules that
point 8's floats cover it. On "find out what 6.1 does": the checklist records that torch_pilot §3 (6.1b) makes
objects candidates and replaces both rules. That answers it on paper, but it isn't tracked in the 6.1b brief or a
marker (NIT 1).

## Decisions I interpreted
1. I read "inside a fuel object's shape" as including its surface (O299 point 2), so wire-exact surface points are in
   scope of the refusal.
2. A point 1 mm outside an object's face (for example `(2000, 420, 901)`, above the rod's top) lighting the wall 20 mm
   away is outside the ruling's literal scope. I did not count it as a defect, but the owner may not expect it.
3. I read "find out what 6.1 does" as needing a tracked 6.1b hand-off, not new research in this fold.
4. I could not verify, and do not attest, the relayed owner wordings the fold also records: O299's "agreed with your
   recommendations overall… floats for point 8", and checklists "The ambient guard": "the owner confirmed the same
   day". The coordinator should check them against the relay.
