# Step 6.0b PR (3) occupancy: delta round 2, Executor lens (also Trust boundary, Determinism and replay)

The reviewer sets these statuses from the export tree (`<export>` = `<scratchpad>/occ_d2/x-executor`). The fold
table's actions were read as claims and checked against the tree.

## Delta-1 findings: status

| Id | Status | Evidence from the tree |
|---|---|---|
| DW-1 (ordering) | **fixed**, with a new defect in the fold (S-1 below) | `Simulation._adopt` compares after the member-digest check and before `physics.warm` and `world.grid.adopt()`. `check_fuel` keeps only the type checks. I probed the three forges from DW-1 (`region_id` bumped, the `region_id` column dropped, `region_id` as `["x"]`), each with and without documents. All six refuse with `does not match its digests`. Nothing refuses after the cells are adopted: `grid.adopt()` is still the last statement, and `restore` returns right after `_adopt`. |
| region_id forge test | **fixed, and it pins the order** | `test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold[… an object's region]`. Plant: I moved the comparison above the digest check. Both new cases went red with `the first frame names other object-only regions…`, and the other 14 stayed green. Restored. |
| `_adopt` comparison itself | **guarded** | Plant: I deleted the two lines. `test_checkpoint.py::test_a_checkpoint_whose_parts_disagree_is_refused[object-only]` went red (DID NOT RAISE), and the other 44 cases in `test_checkpoint.py` and `test_object_only.py` stayed green. Restored. |
| DW-2, S1, SF-1 | **fixed** (the false docstring claim is gone). The checklist text that now carries the case is inaccurate (NIT N-1) | `check_fuel`'s docstring no longer states the invariant. Checklist "Mid-tick fuel" names the case for PR (4). |
| NIT-1 | **fixed** | Checklist lines 467–469 ("No shipped fuel before PR (3)") and 475–477 ("Kindle's target") both make the owner's kindle ruling a precondition of the first shipped fuel. |
| N4 | **fixed** | Each moved test sits in the file its gate row names. `StructureModulator` has `_VAL`, and its test is in `test_validation.py`. `RegionInstrument` has `tests/test_frames.py`, and its test is in `test_frames.py`. `to_maxim_entity` has `_ACT`, and its test is in `test_act_validation.py`. I planted each `_refuse_object_only` call away separately (bridge.py lines 97, 157, 260). Each turned its own test red with `DID NOT RAISE Refused`, not by another code. The rod region is solid, so `StructureModulator` passes its `not_solid` check and reaches the object-only refusal. Restored (`diff -q` clean). |
| N5 | **fixed** | There is one `isinstance` site, `_object_only`, in `bridge.py`. `_refuse_object_only`, `region_parts` and `to_maxim_entity` all go through it. A name that isn't a string falls through to the constructors' `no_region`, as before. |
| D-N2 | **fixed** | `holds_m`'s docstring and O299 point (8), in both the record file and the generated `fire_model.md` row, now say "exact against the float nearest each µm bound". The Physics lens's aside, that the curved side is "five roundings, not one", was not acted on. That is Physics's call, not mine. |

## New findings

### S-1 SHOULD-FIX: `simulation.py::Simulation._adopt` now compares against the frame's own region map, so a consistently forged frame passes

Round 1's comparison was `object_only(fuel.tables, dict(self.regions))`: the checkpoint's regions, which build the
grid and are digested (the `solid` case refuses `does not match its digests`). The fold moved the comparison and also
switched the map to `first.cells.regions`, the frame's own map, which nothing digests or checks. The fold table says
only that "the comparison moved"; the change of map is not mentioned. Both sides of the comparison now come from the
frame, except the region ids in the tables, so a forger who edits the frame's map and its object-only set together
passes.

**Failure scenario (probed):** `fuelled_sim([ROD])`, `checkpoint()`. I swapped `rod` (id 7) and `floor` (id 1) in
`frame.cells.regions` and set `object_only={"floor"}`, with the state and digests untouched. `Simulation.restore`
accepts it. The restored frame then gives `reading("rod", "integrity")` = **1.0**, a number for an object-only
region, which is exactly W-2's harm. `reading("floor", …)` raises `object_only_region` for a cell region. Round 1's
map would have refused this, because `object_only(tables, grid regions)` = `{"rod"}` ≠ `{"floor"}`. The forgery lasts
until the next publication.

The frame's map being unchecked is older than this PR: a name swap on any checkpoint already misreports readings at
the base. This fold, though, is what lets the swap defeat the check W-2 added, and it shares that root cause (the
restored frame's map is never held to the digested grid). Under the charter's rule it is folded here, not filed.

The frame's map is still the right one to derive from, and better than round 1's for DW-2. A frame published before a
region was named lacks that region, so `object_only(tables_now, frame regions)` leaves it out and a legitimate
checkpoint is not refused. What is missing is one invariant: **every region the frame names is the grid's, with the
same id.** Regions are only ever added (`grid.py` has no removal path), so the frame's map is a sub-map of the grid's.

**Fix (verified):** in `_adopt`, after the digest check and before the object-only comparison:
```python
named_ids = {name: entry.id for name, entry in world.grid.regions.items()}
if any(named_ids.get(name) != region.id for name, region in first.cells.regions.items()):
    raise ValueError("the first frame names regions its grid doesn't")
```
Verified in my export. The swap probe refuses with that message. `test_checkpoint.py`, `test_object_only.py`,
`test_inputs.py` and `test_replay.py`: 174 passed. Then reverted. The fix still needs a test case (a region swap in
`test_a_checkpoint_whose_parts_disagree_is_refused`) and a plant. **Size caution:** `simulation.py` is 497 lines
against the 500 limit, and three more lines put it at the limit exactly. Give the two frame checks their own helper,
ideally outside `simulation.py` (for example a `first_frame_holds(frame, grid, tables)` beside `fuel.object_only` or
in `checkpoint.py`), rather than growing `_adopt`. Whether the check belongs in `_adopt` (it runs at construction
too, where it holds trivially) or only on the restore path is an Architecture call. Construction pays for one dict
comprehension.

### N-1 NIT: `docs/plans/checklists.md` "Mid-tick fuel": "which restore's check refuses (delta DW-2)" is no longer true for the tree as folded

With the frame's map (S-1), a frame published before an object's region was named does not name that region, so the
comparison still holds and restore accepts the checkpoint. I probed this: the frame with `rod` removed from its map
and `object_only` empty restores. The line tells PR (4) to fix a refusal that, as far as this tree shows, no longer
happens. It is true only if PR (4) names an object's region in one tick and inserts its row in a later one.
**Fix (unverified, text only):** "… leaves the last frame's `object_only` behind its store. Restore accepts it while
the frame's map predates the object's region (`_adopt` derives from the frame's own map); check this holds once
`imagine` names and inserts in one tick."

### N-2 NIT: `tests/_fuel.py` has grown from fixture data into a builder

It now imports `Simulation` and `tests._sim`. That is **no cycle:** `_sim` imports neither `_fuel` nor `_log`, and
`_log` already imported `_sim` and the simulation. Cold import time is 0.46 s for `tests._fuel` against 0.42 s for
`tests._sim`, so collection barely slows. I'm noting it only because ten test modules import `_fuel`, and each now
pulls in the whole engine at collection. That was already true through `_log`. No action needed.

### Determinism
Nothing new can vary between runs. The new comparison is a frozenset equality over `int(region_id)` and the names in
the map, with no ordering, hash or clock. The membrane's `_object_only` is a set membership test.

### Trust boundary
The gate rows and their named tests now line up (N4). The object-only refusals in the builders are proved by plants.
The restore path's only trust gap left in the fold is S-1.

## What I ran

- Import proof: `simcore.__file__` was the export's `src/simcore/__init__.py`.
- Targeted pytest, no `-n`. Object-only, digest, fuel and region-instrument subsets of `test_object_only`,
  `test_checkpoint`, `test_inputs` and `test_frames`: 65 passed. `-k object_only` in `test_validation` and
  `test_act_validation`: 2 passed (pymaxim present).
- Plants, each restored from a copy and checked with `diff -q`:
  - the comparison moved above the digest check: 2 red, in `test_inputs`;
  - the comparison deleted: 1 red, `test_checkpoint[object-only]`;
  - each of the three `_refuse_object_only` calls planted away: the matching moved test red every time.
- Forge probes: three `region_id` forges × with and without documents, all with the digest refusal. The region-swap
  and region-drop frame probes (S-1, N-1).
- S-1's fix applied, probed, and `test_checkpoint`, `test_object_only`, `test_inputs`, `test_replay`: 174 passed,
  then reverted.
- `ruff check` and `ruff format --check` on the ten changed Python files: clean. `lint_sizes.check_sizes` on the four
  changed `src` files: clean.
- Import-time check of `tests._fuel` against `tests._sim`.

## Not checked

- mypy, not even on the changed files: I was told not to run it on the tree.
- The full suite and the gate.
- `lint_standards.py` as a whole: the export is not a git checkout.
- The docs-only folds: P1, A4, D-N3, DW-3, DW-4 and N3's wording. These belong to other lenses. I looked at N3's
  docstring only in passing.
- Whether `physics.warm` can raise. It did before the fold too, and the new check runs ahead of it.
- Whether PR (4)'s `imagine` will name a region and insert its row in one tick (N-1's condition).
