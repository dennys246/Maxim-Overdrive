# Delta 5 review: `holds_um`, kindle refusal in whole micrometres (Executor + Trust boundary)

Export: `scratchpad/export_d5`. Imports landed there (`simcore.__file__` =
`.../export_d5/src/simcore/__init__.py`). Mutations ran in my copy `scratchpad/mut_d5`. After restoring it,
`diff -rq mut_d5 export_d5` is clean, and `cmp` confirmed both mutated files. Probe scripts are in
`scratchpad/d5probe/`. I did not touch `spikes/specgen1b`, which is still absent.

## Findings

### SHOULD-FIX 1: `tests/test_object_only.py::test_a_shape_holds_a_micrometre_point_exactly_on_its_surface`: two wrong implementations of `holds_um` pass every test
- **Failure scenario.** Two mutations of `fuel_geometry.holds_um` survive.
  - **M3:** the cylinder span is made strict (`lo < p[axis] < hi`). A kindle at a rod's end face, e.g. `(2000, 420, 900)`, is then not refused, and it passes to whatever region lies within 50 mm.
  - **M6:** the axis is hardcoded to z (`i != 2`, `point_um[2]`). Any rod lying along x or y is then judged on the wrong plane. Kindles into it are either lit on the region behind or refused at points the rod doesn't hold.
- **Evidence.** Both mutations pass the four new tests, and also `test_object_only.py`, `test_bodies.py`, `test_bodies_guards.py`, `test_act_validation.py`, `test_overlap.py` and `test_intent_log.py` (496 passed, 4 xfailed, 1 skipped). The new unit test covers only one cylinder: axis 2, positive coordinates. It checks the far side of the top end (900_001 → False) but never the end face itself (900_000 → True). The e2e rod also stands along z.
- **Fix (verified).** Add assertions for the end face on the axis, an x-axis cylinder at negative coordinates, and a y-axis cylinder:
  ```python
  assert holds_um(rod_shape, (2_000_000, 420_000, 900_000)) is True
  along_x = Cylinder(0, (-300_000, 0), (-50_000, 7_000), 5_000)
  assert holds_um(along_x, (-300_000, -53_000, 11_000)) is True   # 3²+4²=5², far end
  assert holds_um(along_x, (-300_001, -50_000, 7_000)) is False
  along_y = Cylinder(1, (0, 100_000), (-3_000, 4_000), 5_000)
  assert holds_um(along_y, (0, 50_000, 0)) is True
  assert holds_um(along_y, (1, 50_000, 0)) is False
  ```
  In my copy these assertions pass on the fold. They fail under M3, M6 and M2. The task's item 3 asks for all three axes and negative coordinates, and today nothing checks them.

### NIT 1: `src/simcore/core/body/held.py::_target`: `shape is not None and` is a guard that can never be false
`objects` comes from `object_only`, which names exactly the regions that have an object row. So `object_shape` never returns None inside this loop. The guard is there for mypy narrowing. If the invariant ever broke, though, the region would silently fall through to the candidate search instead of failing loudly. An `assert shape is not None`, or a loud raise, would state the invariant. This is not a defect today. The fix is unverified.

## Checked, no finding (with what I ran)
1. **How `point_mm` is bounded.** `acts.Kindle.__post_init__` passes it to `point3`, then `whole_vector`, then `whole`, then `checks.whole_number`. This refuses bools and floats with `not_int`, converts any `numbers.Integral` with `int(v)`, and bounds each value to i32 with `out_of_range`. The wire adds `Wholes(3, ±JSON_INT_MAX)`. Probe `p1.py` results:
   - `np.int64(5)` and `np.int32(-7)` become Python `int`.
   - `True` and `1.0` are refused `not_int`.
   - `2**31` is refused `out_of_range`.
   - `-2**31` is accepted, as Python `int`.

   So `_target` only ever sees Python ints in [−2³¹, 2³¹−1].
2. **Overflow.** The shape's bounds are Python ints. `placement_of` casts to `float`, then `coordinate_um` and `whole_micrometres` apply `round()` and return `int`, and `solid_of` uses `//`. Probe `p2.py` on the real rod printed `int` for the axis, span, centre and radius, and the table columns are uint16/float64 only.
   - The extreme accepted points (±2³¹ mm, giving ±2.1e12 µm, whose squares are about 4.6e24) give the correct False with no error, because these are Python ints.
   - A far cylinder of radius 1e9 µm also answers correctly.
   - Counterfactual: a Cylinder built from `np.int64` values does overflow (RuntimeWarning) and returns a wrong True. No shipped path builds one, and pytest turns the warning into an error, so this is not a finding. It is the reason `solid_of` must keep returning ints.
3. **Reach.** `kindle` calls `check_reach` before `_target`, so an accepted point is within a posture's reach of a shoulder. Correctness does not depend on this: the arithmetic is exact at any i32 value (item 2).
4. **Exactness sweep (probe `p2.py`).** Cylinders on each of the three axes and both signs, 78,030 integer-mm points around the rim and at both ends. `holds_um` disagreed with an exact reference 0 times. `holds_um` and `holds_m` disagreed 0 times off the boundary and 162 times on it, which is the float defect SF1 named. On a box with negative coordinates (17,675 points), `holds_um` was wrong 0 times and disagreed with `holds_m` 0 times.
5. **End to end (probe `p4.py`, the crouched runner).**
   - All 12 integer-mm rim points of the test rod are refused `object_only_region`. Delta 4 found 9 of these lit the wall.
   - The top face `(2000,420,900)` and the point `(2019,420,600)` are refused.
   - `(2000,420,901)`, `(2000,441,600)` and `(2021,420,600)` light `wall_south`: they are 1 mm outside the rod, and the rule is as ruled.
6. **Each new test fails without its fix** (mutations in `mut_d5`, run on the four named tests):
   - M1, the float test put back in `_target`: 2 fail (on the rod's side, and off its axes).
   - M2, `<` for `<=` on the radius: 3 fail.
   - M4, strict box bounds: 1 fails.
   - M5, the Box branch returns False: 1 fails.
   - M7, no mm → µm conversion: 3 fail.
   - M8, the refusal loop removed: 3 fail.
   - M9, the cylinder judged as its box: 3 fail.
   - M3 and M6 survive (SHOULD-FIX 1).
7. **Gate rows.** `lint_gates.check_gates` over src/scripts/tests/docs returns []. Dropping the `holds_um` or `object_shape` row makes it report "is an entry point with no row". `lint_markers.check_markers` returns [] (`held.py` is listed under the torch-pilot marker in roadmap row 5b). `lint_sizes.check_sizes` returns []. The module lengths are 215, 295, 141 and 133 lines.
8. **Other `object_holds` callers.** The only one in src is `applier._on_region` (`is not False`). The refactor keeps `holds_m` on the same `_solid` shape and the same None rule, and `test_object_only.py` still passes.
9. **ruff.** `ruff check` and `ruff format --check` pass on the six files.
10. **Baseline tests.** `test_object_only.py` and `test_bodies.py`: 97 passed, 2 xfailed.
11. **O299 point 8 sentence.** "a kindle's whole-millimetre point is judged exactly, in whole micrometres (`holds_um`, delta 4)" matches the code.

## Status of delta-4 findings (reviewer's, read from the tree)
- **SF1: fixed.** `_target` judges in integers. All 12 rim points are refused end to end, and M1 turns the new test red. The gap in test breadth is a new finding (SHOULD-FIX 1 above), not SF1 still being open.
- **NIT 1: fixed.** `_target` now carries a `TEMPORARY(phase1/torch-pilot)` marker that names 6.1b's removal, and the kindle.py marker's reason names `body.held._target`'s refusal. The marker lint is clean.
- **NIT 2: fixed.** The e2e test asserts that `sim._body.pilots.ready` is unchanged.

## Decisions I interpreted
1. I counted untested axis and end-face handling of `holds_um` as SHOULD-FIX rather than NIT, because item 3 of the brief asks for exactly that coverage and the guard-proof rule treats surviving mutations as gaps.
2. I treated the numpy-int overflow as a counterfactual, not a finding, because every shipped constructor of a Solid returns Python ints.
3. I treated points 1 mm outside a shape that light a nearby wall as ruled behaviour, as delta 4 did (its interpretation 2).
4. I read "nothing else calls `object_holds` in a way the refactor changed" as covering src only. Tests call it directly, and they pass.
