# Executor lens: step 6.0b PR (3) occupancy (diff against b0bea6ac)

Reviewer: Executor. Export: `occ_export_executor` (PYTHONPATH=src verified to import the export's `simcore.core.fuel`).
Baseline: `tests/test_object_only.py tests/test_frames.py tests/test_refusals.py tests/test_stimuli_rows.py`:
147 passed. ruff clean on every changed Python file.

## Findings

### E1 SHOULD-FIX `src/simcore/core/kindle.py::target` (path the change missed; contradicts O299 point 4 and the test module's docstring)

The v1 `kindle` act (`applier._body_stage2` → `held.kindle` → `held._target` → `kindle.target`) picks its target from
every solid region's **footprint box**, and `grid.name_object` makes each fuel object a solid region with a footprint.
So in 6.0b:
- a kindle *does* reach an object-only region: `target(regions, (2000, 480, 600))` returns `['rod']` (probe below), so
  a pilot is lit with `region_id` = the rod's and `kindle` returns `"rod"`, a sphere source heating cells around it;
- a kindle at the point the strike rule now gives the wall is refused: `target(regions, (1982, 403, 600))` (the test's
  `CORNER`) returns `['rod', 'wall_south']`, so `ambiguous_point`, while `strike` at the same point is the wall's.

fire_solid §2 excepts kindle from the `object_only_region` refusal ("but 6.1b's kindle"), so accepting it may be by
design, but three texts in this change say otherwise: O299 point (4) "in 6.0b its only effect is to exclude, since no
act reaches an object"; the module docstring of `tests/test_object_only.py` ("each act on one is refused at stage 2");
and §2's consumer table row "`kindle`'s target | none | 6.1b" (stale: 5b shipped `kindle.target`). torch_pilot §3 also
says a candidate is "never measured by ... `footprint_of`'s bounding box", which today's box rule does for objects.
Failure scenario: a player kindles 40 mm beside a stick on the floor; the pilot is recorded on the stick's object-only
region and the log/receipt name it, though no law heats the object and §2 says acts stay on cells.
Fix (unverified, owner's call): either exclude object-only regions from `kindle.target` until 6.1b (then a kindle
there is `not_on_surface`, or hits the wall), or keep it and correct O299 (4), the docstring and the §2 row, and add a
checklist/known-gap row with 6.1b as the trigger. Either way a test should pin which.
Probe: `occ_exec_tools/probe.py` (ROD as in the test, plus an x-axis rod), run with `PYTHONPATH=src:.`.

### E2 SHOULD-FIX `src/simcore/core/applier.py::Applier._on_region` (stage-2 cost grows with objects × regions)

`owns(name)` calls `fuel.object_holds` for **every** other solid region whenever the point is outside the target's own
footprint, and each hit rebuilds the object's shape (`_solid` → `placement_of` → `solid_of`). Measured in the export
(`occ_exec_tools/bench.py`, six-stick world): `object_holds` 76 µs per call when the row exists, 4 µs when not;
`np.flatnonzero` over a 2,000-row column 2.5 µs. At the world limit (`max_objects: 2000`) one strike aimed just past a
face costs about 2,000 × ~78 µs ≈ 155 ms of stage 2, in a 100 ms tick (T3), and a batch of such strikes multiplies it.
The shape always lies inside the object's footprint box, so the box can gate the shape test.
Fix (verified): `return inside(name, 0.0) and object_holds(tables, regions[name].id, point) is not False`; with it,
`tests/test_object_only.py tests/test_act_validation.py` pass (241 passed, 1 skipped, 4 xfailed) and cell regions never
touch the fuel table unless the point is in their box. (Relies on the footprint box equalling the placement's µm box,
which held for both rods probed; the Performance lens may want a budget row, B5.)

### E3 NIT `src/simcore/adapters/sem/bridge.py::region_parts` (error type changed for a non-string region)

The new `region in frames.latest.object_only` runs before the instruments' `isinstance(region, str)` check, so an
unhashable region now raises `TypeError: cannot use 'list' as a set element` instead of `Refused(no_region)` (ran:
`region_parts(SteppingPort(s), s.frames, ['x'])`). Every caller today passes a literal and `region_parts` has no gate
row, so no untrusted input reaches it; it matters only when the membrane builds entities from agent-supplied names.
Fix (unverified): test `isinstance(region, str) and region in ...`, or move the check after the instruments' validation.

### E4 NIT `tests/test_object_only.py::test_an_object_holds_a_point_by_its_shape_surface_included` (curved surface unpinned)

Mutating `off <= r²` to `off < r²` in `fuel.object_holds` stays green (M10 below): "surface included" on a rod's
curved side is asserted in the docstring and O299 point (2) but no test can see it. The test's comment says why with
0.42/0.44 m. A dyadic placement (say centre y 0.5 m, radius 0.25 m, or any values whose µm / 1e6 and squares are exact
in binary) would make the point on the side exact and let the test pin `<=`. Unverified (I did not check whether a
recipe admits such a radius); acceptable to leave if the owner's point (8) ruling says the curved side is "to float
rounding".

### E5 NIT (future trigger, no defect today) `applier._check_region` / `Simulation._publish` read the committed fuel store

`object_only` reads `self._world.fuel.tables`, the committed store. Today `InsertFuel` is produced only by
`scene_fuel` at construction (grep: one site), so an object can't be named mid-tick and the "named in the same tick"
case is unreachable. When `imagine` starts inserting fuel objects inside a tick (§1.4), the grid's region table is
live but the store's rows are in a `FuelDraft`: a same-tick act on the new region would skip `object_only_region` and
fall to `region_gone` (no cells). Worth a checklist line with "imagine inserts fuel" as the trigger.

## Mutation proofs (each applied alone in the export, restored after; `PYTHONDONTWRITEBYTECODE=1`, `-n 4 -x`;
files: test_object_only, test_frames, test_act_validation; script `occ_exec_tools/mutate.py`)

| # | Mutation | Result |
|---|---|---|
| M1 | `_check_region` object_only check → `if False` | RED: test_every_act_on_an_object_only_region… |
| M2 | `Frame.reading` check → `if False` | RED: test_every_reading_of_an_object_only_region… |
| M3 | `region_parts` check → `if False` | RED: test_region_parts_gives_an_object_only_region_nothing |
| M4 | `owns` by footprint box only | RED: test_a_rod_owns_strike_points_by_its_cylinder_not_its_box |
| M5 | rod axis bounds `<=` → `<` | RED: test_an_object_holds_a_point_by_its_shape_surface_included |
| M6 | `_publish` passes `frozenset()` | RED: test_a_fuel_objects_region_is_object_only_in_every_frame |
| M7 | frame 0 passes `frozenset()` | RED: same test |
| M8 | slab box `<=` → `<` | RED: test_an_object_holds… |
| M9 | a cell region (no row) never owns | RED: test_act_validation::test_a_strike_past_a_regions_face_into_another_region_belongs_to_that_region |
| M10 | curved side `off <=` → `<` | GREEN (E4) |
| M11 | rod ignores its axis span | RED: test_an_object_holds… |

## Checked and found sound

- Both Frame publication sites (`Simulation.__init__` frame 0, `_publish`) set `object_only`; no other `Frame(`
  construction in src/scripts/tests; the required kw field makes a missed publisher a TypeError. `test_frames.py`'s
  feed test now uses `dataclasses.replace`, correct.
- Restore: `Simulation.restore` republishes `checkpoint.frame` as is, so the restored first frame carries the live
  run's `object_only`; the next `_publish` recomputes from the restored `FuelStore`. Replay builds from documents, so
  it goes through `__init__`. (Checkpoint.check does not cross-check `frame.object_only` against the tables; checkpoints
  are in-memory only today, so not raised.)
- Order in `_check_region`: no_region → not_solid → object_only_region → region_gone, so an object region (solid, no
  cells) is never `region_gone`, and a gone cell region (no row) stays `region_gone` (tested).
- All three v0 region acts (strike, ignite, extinguish) refused and change neither temperatures nor sources (tested).
- `Frame.reading` validates the name (`_region`) before the set lookup, so unknown/non-str names keep their old error;
  the refusal is a `ValueError` subclass, the frame's one exception type.
- Other consumers: nothing in host/, protocol/, maxim_overdrive/ or scripts/ reads region readings or calls
  `region_parts`; `encoding.snapshot` doesn't iterate regions; only the bridge implements/uses `Observation`.
- `object_holds`: x-axis rod with a negative axis `[-1, 0, 0]` holds its mid-point, not points 0.1 mm past either end,
  not its box corner (probe); centres in `_others` axis order match `solid_of`. Slab = box, surface included exactly.
  Cell region → None → box (tested). Burnt-out objects stay object-only (tested).
- O299 point (3) (target's own footprint wins) holds by `inside(region, 0.0) or …` short-circuit.
- Refusal code registered, classed stage 2, listed in `test_refusals.SHIPPED` and the stimuli stage-2 table.

## Not checked

- The full suite, prepush, mypy, the 0.05 m tier, Godot; `lint_gates`/`lint_contracts`/records lints on the new rows.
- An end-to-end body `kindle` on the rod (E1 rests on `kindle.target`, which `held._target` calls directly).
- The design/decision/known-gap prose beyond what E1 cites; word budgets; generated indexes.
