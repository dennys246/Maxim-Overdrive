# Trust boundary lens: step 6.0b PR (3), occupancy

Reviewed the diff against base b0bea6ac in my export (`occ_export_trust`). Probes ran with the fuel-occupancy venv, `PYTHONPATH=src:.`, and the probe scripts are in the scratchpad (`trust_probe1.py` to `trust_probe3.py`). I reverted my mutations afterwards. I did not read anything under `spikes/specgen1b`.

## Findings

### SHOULD-FIX 1: `src/simcore/adapters/sem/bridge.py::region_parts` raises TypeError for an unhashable region, where it used to return a refusal

**Defect.** `region_parts` is a `meets` gate row (`scripts/gate_rows.py:433`). The new first line, `if region in frames.latest.object_only:`, runs a frozenset membership test before anything checks the region's type. Before this change, the first check was `RegionInstrument.__init__`'s `isinstance(region, str)` guard, which refused with `Refused(NO_REGION)`.

**Failure scenario.** `region_parts(port, frames, ["rod"])` or `region_parts(..., {"a": 1})` now raises `TypeError: cannot use 'list' as a set element`. A non-string that is hashable (`3`, `None`) still gets `Refused(NO_REGION)`. I measured both with `trust_probe1.py`. So the gate's contract (one exception type, a coded refusal, never a crash) now breaks for one class of input. `to_maxim_entity` inherits the same problem. Nothing in `src/` calls either function today, so the exposure is any host or lab that builds entities from names it did not write.

**Fix (verified).** Change the line to `if isinstance(region, str) and region in frames.latest.object_only:`. After that change, `trust_probe1.py` printed `Refused no_region` for a list and for a dict. `test_object_only`, `test_frames`, `test_sem_bridge` and `test_act_validation` then gave 261 passed, 1 skipped and 4 xfailed.

The fix adds a branch to a gate module, so it needs a test: `region_parts` with `["rod"]` should expect `Refused` with code `NO_REGION`. That test is also the red-first proof, because nothing in the current suite feeds `region_parts` an unhashable name.

### SHOULD-FIX 2: `scripts/gate_rows_fuel.py` `object_holds` row, and `src/simcore/core/fuel.py::object_holds`: the "no input" reasoning rests on a stage-1 check that does not exist, and the function raises OverflowError

**Defect.** The row's comment and O299's framing say that `object_holds` receives "a strike point stage 1 has judged finite and inside the extent". Stage 1 judges only that the point is finite (`Strike.__post_init__` calls `finite_vector`). Neither `parse_action` nor `Strike.check` checks the extent, and `outside_extent` is produced only by the scene loaders. I confirmed this: `parse_action("strike", {"point_m": [2.0, 1e154, 0.6]}, …)` is accepted.

`object_holds` itself is not total over finite points. The rod branch computes `(p - c) ** 2`, and float `**` raises `OverflowError` once the result passes about 1e308. I measured that `object_holds(tables, rod, (1e200, 0, 0))` and `(2.0, 1e200, 0.5)` both raise `OverflowError (34, 'Result too large')`.

**What protects it today.** Only the ordering inside `_on_region`: `if not inside(region, sigma_m): return False` runs before `owns` is called, so the point is already bounded by the target's footprint plus `max_sigma`. Through `act`, a strike on `wall_south` at y = 1e154 or x = 1e200 came back as a clean `not_on_region`, so no crash is reachable on the shipped path. The risk is that the row records a false reason. A reorder of `_on_region`, or a second caller (6.1's shape changes, S3, kindle-by-geometry in 6.1b), would crash on a value that the function's own documentation says is judged.

**Fix (verified).** Write the square as a product, `(p - c/UM) * (p - c/UM)`. An overflow then becomes `inf`, the comparison returns False, and the function never raises for any finite point. NaN and inf points also return False. After this change `trust_probe2.py` returned False for both 1e200 points, and the same four test files passed.

Then correct the row comment to say what actually guards the point: stage 1 makes it finite and the function is total over finite points. Optionally add a test point at 1e200.

### SHOULD-FIX 3 (needs an owner or architecture ruling): today's `kindle` still targets object-only regions, by their box

**Defect.** `kindle.target` (`src/simcore/core/kindle.py`) picks candidates from every `solid` region's `footprint.bounds_m`. A fuel object's region is `solid=True` (`grid.name_object`), so object-only regions are candidates. `held.kindle` then accepts the pilot on that region. Nothing there checks `object_only`, and `_check_region` is not on the body path.

I ran `trust_probe3.py` against the test scene:

| Point (mm) | `target` returned | What follows |
|---|---|---|
| (2000, 490, 600) | `['rod']` | the pilot is accepted on the rod. Its `region_id` is the rod's, and its source heats air. |
| (1982, 403, 600) | `['rod', 'wall_south']` | `ambiguous_point`, judged by the rod's box. O299 says a fuel object owns points by its shape. |

I did not run a full kindle act with a body and a torch.

**Why this matters.** `fire_solid.md` §2 says an act on an object-only region is refused, with the exception "but 6.1b's `kindle`". The consumer table row "`kindle`'s target | Today: none" is not true at this tree: today's 5b kindle does consult `solid` and the footprint box. So one act on the shipped path reaches object-only regions before 6.1b. An agent can light a pilot "on" a fuel object that nothing couples to yet.

**Fix (unverified), one of:**
- (a) Refuse `object_only_region` in `held._target`, at stage 2. Its receipt would be `accepted`, as the code already has.
- (b) Record the current behaviour as a Known gap, with its trigger (6.1b), and correct the §2 table row.

Which one to take is the owner's call, because the parenthetical exemption can be read either way.

### NIT 1: `src/simcore/core/refusals.py::CLASSES[OBJECT_ONLY_REGION]`: the reading-side producer is missing from the generated contract

The code is classed `_c(_2)` only. The second producer, `Frame.reading` (and `RegionInstrument.read` and `value` through it), is mentioned only in a source comment, so `docs/generated/refusals.md` shows readers a single stage.

This is not wrong under `Stage`'s vocabulary. No stage describes "an observer's read raises". `MEMBRANE` means a modulator's result, and it does not fit a sensor raising. `NO_REGION` and `NOT_SOLID` are classed `_M` because the bridge constructors raise them.

Leave it as it is, or add a note to the generated table, unless the owner wants a stage for observer reads. No test ties a stage to its producing site, so nothing checks this.

### NIT 2: `applier._check_region` and `_on_region`: cost per act grows with the number of regions times the number of objects (for the Performance lens, not measured)

- `_check_region` rebuilds `object_only(...)` for every region act: a Python pass over all regions plus a frozenset of all object ids.
- `_on_region`'s `owns` calls `object_holds` for every other solid region, and each call does `np.flatnonzero` over every object row.

At `max_objects: 2000` (`data/world/limits.yaml`), that is at least 2000 regions × 2000 rows per strike. The case is reached when a strike lands within sigma but outside its target's box, which an agent can choose to do. My estimate is milliseconds per strike, which I did not measure. It is bounded by the per-tick intent limits, but it is worth one profile run before 6.1 adds objects through `imagine`.

## What I checked and found sound

- **Check order in `_check_region` is right.** The order is unknown, then air, then object-only, then gone.
  - The `isinstance` check comes first, so no type trick reaches `object_only`.
  - An object region is always `solid=True`, so `not_solid` can't shadow the object-only check.
  - An object region has no cells, so the object-only check has to come before the gone check, and it does.
  - A gone cell region has no object row, so it stays `region_gone`. `test_a_gone_region_is_not_object_only_and_stays_region_gone` pins this.
  - A refusal leaves temperatures and sources unchanged (the test checks both), and the refusal is logged and derived from the store, so it replays.
- **`Frame.reading` keeps "one exception type".** The quantity and the region are validated first (`_region`'s `isinstance`), and only then does it check `object_only`. `Refused` is a subclass of `ValueError`. A reading can't return 0.0 or NaN for an object-only region.
- **No other route to a reading.**
  - `region_parts` and `to_maxim_entity` build nothing for an object-only region.
  - A `RegionInstrument` built directly on "rod" constructs fine, then raises `Refused` on `read`. That is acceptable for a lab-only class.
  - A `StructureModulator` built directly on "rod" returns a refused result, `object_only_region`, and does not crash.
  - An instrument built earlier cannot come to name an object-only region. Objects name new regions only (`name_object`, `new_row`'s `name_taken`), and 6.0b adds objects only at construction.
  - `region_names` still lists object-only regions, by design, and `Observation.object_only` lets a reader tell them apart.
- **Receipt kind.** `accepted`, like `region_gone`, `no_region` and `not_solid`, is consistent with D15's target-independent kinds in `sem_stimuli` §6.2.
- **The centroid default point** is authored and finite, and it is judged only against its own region's reach before any `owns` call.
- **NaN and inf points** are already refused by `Strike.__post_init__`. If one were passed anyway, `object_holds` would return False.
- **Only two shapes exist.** `Solid` is `Box | Cylinder`, so the `else` branch can't meet a third shape.
- **Coverage of the new code.** `fuel.py` is a gate module. `test_object_only` covers the None, Box and Cylinder branches of `object_holds`, and both the inside and outside cases of each.
- **`object_only` is a required keyword-only field on `Frame`,** so no publisher can leave it out. Both publishers, `__init__` and `_publish`, pass it.
- **The wire.** No closed code list on the client or in the protocol needs `object_only_region` added.

## What I did not check

- A full kindle act on a fuel object, with a body and a torch. SHOULD-FIX 3 rests on `target()`'s output and reading the code.
- The measured cost for NIT 2.
- Whether scene authoring can ever give an object region cells. I relied on name uniqueness, because `object_only` ignores cells and keys only on rows.
- The full gate and coverage run.
