# Delta round 2, Wire integrity: step 6.0b PR (3) occupancy (uncommitted)

I read the export `occ_d2/x-wire` against `fold2.patch`, with `full3.patch` for context. I set every status below from the tree and from runs, not from the fold table's claims. The import was proved first: `simcore.__file__` resolved inside the export.

## Statuses (the reviewer's)

| Id | Status | Reason, read from the tree |
|---|---|---|
| DW-1 | fixed | The comparison moved out of `check_fuel` into `Simulation._adopt`. It runs after `self._state_members() != members`, and before `physics.warm` and `grid.adopt()`, so a refusal still leaves the cells free. Probed: a `region_id` bump, a missing `region_id` column and a string `region_id` now give "does not match its digests", with and without documents. The old order gave a frame-blame ValueError, a KeyError and an int ValueError. The new `test_inputs` case "an object's region" pins the order: with the check planted back before the digest comparison, both of its parametrizations went red. |
| DW-2 | deferred, reason and trigger given | The false claim ("every tick that changes the fuel tables … publishes") is gone from `check_fuel`, and no other copy is left in src, tests, scripts or docs (grep, reviews/ excluded). The checklist's "Mid-tick fuel" line (PR (4)) now names the raised-publication case. Trigger: PR (4)'s mid-tick `imagine`. Today it is unreachable: no tick after construction changes `objects.region_id`. Probed: a fuelled run whose running tick's publication raised restores, and republishes the frame the run showed. |
| DW-3 | fixed for the contract's owner, with a new defect in the same sentence (DW2-2) | §2's lead and the bridge row now say the builders and `to_maxim_entity` refuse, the latter pending the owner. That matches `_refuse_object_only`'s three call sites. `subcell_solids.md` rows 261 and 447 still say only "`Frame.reading` and `region_parts`" and "an act … or a reading". Under the one-owner rule these are pointers, not the contract, so this is a NIT (DW2-5). |
| DW-4 | deferred (the owner's Bio SF1 ruling), with an inaccurate reason | Not acted. The fold says its return "serves a direct caller", but the only caller in `src/` or `scripts/` is `to_maxim_entity`, which refuses first. The direct callers are tests. Deferral to SF1 is acceptable, and the trigger is the owner's ruling. The one-line docstring note I asked for (the entity refuses before this is reached) cost nothing and was not made. |
| W-4 | deferred (mid-run half), reason and trigger given | The builder half was fixed in delta 1. The mid-run half, "an entity or instrument built before its region gained an object row keeps reading cells", is now in the checklist's "Mid-tick fuel" line, PR (4), "decide both with it". |

## New findings on the fold's lines

**DW2-1. SHOULD-FIX. `simulation.py::Simulation._adopt` (the object-only check) and `tests/test_checkpoint.py::test_a_checkpoint_whose_parts_disagree_is_refused[object-only]`: the direction that reads an object as 0.0 is untested.**
The only case forges a fuel-free world's frame to add a cell region. That is the "refuse a cell region's readings" half of W-2. The half W-2 was raised for is a fuelled frame that drops its object-only name, so that `Frame.reading("rod", …)` returns a measurement. No test covers it.
- Plant: I made the check one-sided (`if not first.object_only <= object_only(...)`). `test_checkpoint.py`, `test_object_only.py` and `test_inputs.py` all stayed green (135 passed).
- Under that plant, a fuelled checkpoint whose frame had `object_only=frozenset()` restored, and `restored.frames.latest.reading("rod", "integrity")` returned **0.0**. That is exactly the failure fire_solid §2 forbids ("never 0.0").
- Without the plant the same forge is refused with the intended ValueError.

Fix (verified): add to `tests/test_object_only.py`:
```python
def test_a_restore_refuses_a_frame_that_drops_an_object_only_region() -> None:
    sim = _sim()
    sim.step(())
    good = sim.checkpoint()
    forged = dataclasses.replace(good, frame=dataclasses.replace(good.frame, object_only=frozenset({"board", "dowel"})))
    with pytest.raises(ValueError, match="other object-only regions than its fuel store"):
        Simulation.restore(forged)
```
It passes on the tree and goes red under the one-sided plant; both files were restored afterwards. A fuelled `object-only-dropped` parametrization in `test_checkpoint.py` would do the same job.

**DW2-2. SHOULD-FIX. `docs/design/fire_solid.md` §2, the lead: the fold dropped the `kindle` exception, so the contract's owner now says every act on an object-only region is refused, which the code does not do.**
- The base read "An act (but 6.1b's `kindle`, `torch_pilot.md` §3) … is refused". The fold reads "An act or a reading on an object-only region … is refused … `kindle`'s target is the row below's".
- The row below says "`kindle`'s target | solid regions' boxes, objects' too | 6.1b". It does not say kindle is exempt from the refusal.
- In the code, `kindle.target` picks any solid region's box and never consults `object_only`. The checklist's "Kindle's target" line says it outright: "a kindle can light a pilot on an object-only region".
- `subcell_solids.md` row 71 still reads "an act but `kindle`", so the owner and its pointer now disagree.

Failure scenario: a reader of §2 (the owner of O215's contract) concludes kindle is refused on objects and builds on that, for example in PR (4) or in the owner's kindle ruling. The code lights it.

Fix (unverified, text only): restore the exception, "An act (but `kindle`, whose target is the row below's and the owner's to rule, checklist 'Kindle's target') or a reading …". It is about the same word count. The rewritten line is also about 170 characters where its neighbours wrap near 118; rewrap it.

**DW2-3. NIT. `simulation.py::Simulation._adopt`: the check derives from `first.cells.regions`, where the removed `check_fuel` version used `checkpoint.regions`. A frame forged consistently (its regions without "rod", `object_only` empty) now restores.**
- Probed: the restore succeeds. A reading of "rod" is then "no region", not `object_only_region`, while acts still reach the world's regions.
- I judge the frame's own regions the right source for a legitimate checkpoint. A publication that raised after a topology edit leaves the frame's regions behind the world's, and object-only is derived at publication from the frame's regions.
- The frame's cell arrays are undigested anyway, so a forged frame can already show any reading. This is not a new class of hole.

Fix: none needed in code. Consider one clause in the check's comment saying the frame's own regions are used on purpose (the frame is read as published), so a later fold doesn't "fix" it to `checkpoint.regions`.

**DW2-4. NIT. `simulation.py::Simulation._adopt`: the comparison is `!=`, so a frame whose `object_only` is a mutable `set` passes, and the restored run republishes a `Frame` whose `object_only` is mutable.**
Probed: `object_only=set({"rod"})` restores, and `restored.frames.latest.object_only` is a `set`. `Frame.object_only` is typed `frozenset`, and nothing checks the type at restore. The frame's types were unchecked before this PR, so this is pre-existing in kind, but this field is new. Fix (unverified): `type(first.object_only) is not frozenset or first.object_only != …`, under the same ValueError or a TypeError, as `check_fuel` does for the store.

**DW2-5. NIT. `docs/design/subcell_solids.md` lines 261 and 447, pointers to fire_solid §2, are now stale.**
- Line 261 says "refused by `Frame.reading` and `region_parts`", but `region_parts` returns empty parts, and it is the builders and the entity that refuse.
- Line 447, the registry row, reads "an act but `kindle`, or a reading"; the membrane's builders are missing from it.

Fix: have both point to §2 rather than restate it, in line with the one-owner rule.

**DW2-6. NIT. `scripts/gate_rows.py`, the row `bridge.py::region_parts`, names `tests/test_act_validation.py`, but `region_parts`'s object-only branch is tested in `tests/test_object_only.py::test_region_parts_gives_an_object_only_region_nothing`.**
N4 moved each builder's test next to its row; this branch wasn't moved. Fix: move that test (or the branch's assertion) into `test_act_validation.py`, or accept the split and say so in the fold table.

### Checked and found correct

- **Construction.** `__init__` builds frame 0 with `_frame`, which derives `object_only` from the same tables and `cells.regions` that `_adopt` compares against, so construction always passes. `fuelled_sim([ROD])` publishes frame 0 with `{"rod"}`, and the new test files use it successfully.
- **The raised-publication test** still holds, for two reasons. It runs on a fuel-free scene, where `object_only` is empty on both sides. And in a fuelled world `objects.region_id` never changes after construction, so the stale frame's set equals the store's. I probed the fuelled case, where a running tick's publication raised: the restore republishes the shown frame with `{"rod"}`. A quiet tick doesn't publish, and it doesn't write the store either.
- **The forged region table** (the rod renamed): "does not match its digests" (member digests).
- **The bridge's `_object_only`** doesn't change what non-string names get. `["rod"]`, `{"a":1}`, `7`, `None` and `b"rod"` each get `Refused no_region` from both `region_parts` and `to_maxim_entity`, which is what delta 1's behaviour was. A string object-only name gets `object_only_region` from the entity and `{}, {}` from `region_parts`.
- **`check`'s docstring (N3)** names `check_fuel` and `_adopt` correctly.
- **The checklist's DW-2 sentence** ("restore's check refuses") is true of the code as it stands.
- **The builder tests.** The three moved tests are each in the file their gate row names (`test_frames.py`, `test_validation.py`, `test_act_validation.py`). The deleted `test_the_membranes_builders_refuse_an_object_only_region` is now named only in historical review reports.

## What I ran

- Probes (`occ_d2/wire_probe/`, outside the tree) on the export's code:
  - restore of a good checkpoint, with and without documents;
  - the frame's object-only set dropped, a cell region added, as a `set`, as a `tuple`, as `None`;
  - a `region_id` bump, a missing `region_id` column and a string `region_id`, each with and without documents;
  - the region table renamed;
  - a frame with consistently forged regions;
  - bridge non-string names;
  - a fuelled raised publication, on a quiet tick and on a running tick.
- Plants, each restored with `diff -q` clean:
  - A: the check placed before the digests. The two "an object's region" cases went red.
  - B: the check made one-sided. Nothing went red, and the forge read 0.0. The proposed test went red.
  - C: the check deleted. `[object-only]` went red.
- `pytest` (serial), each part green:
  - `test_object_only`, `test_checkpoint`, `test_inputs`, `test_frames`, and the two moved single tests: 151 passed;
  - `test_sem_bridge`, `test_refusals`: 43 passed;
  - the proposed test: passed.
- `ruff check` on the nine touched Python files: clean. `mypy` on `bridge.py`, `checkpoint.py` and `simulation.py`: clean.

## Not checked

- The full suite, `lint_standards.py` (the export is not a git checkout), the full gate and `lint_gates.check_gates`. The gate rows are unchanged in this fold, so I didn't rerun the last.
- `test_replay.py` and `test_act_validation.py` as a whole, beyond the one moved test.
- Whether §2's lead, once DW2-2 is fixed, still fits the word budget. The fold reports 5,891 words against 5,901.
- The Physics-lens text (§3.1's guard, the known gap, `holds_m`'s reworded docstring), apart from confirming that the docstring change is prose only.
