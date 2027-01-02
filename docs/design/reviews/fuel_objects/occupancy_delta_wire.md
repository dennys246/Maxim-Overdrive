# Delta round, Wire integrity: step 6.0b PR (3) occupancy (uncommitted, base b0bea6ac)

Read in the export `occd_wire` against `occ_delta.patch`. I set every status below from the tree, not from the fold table.

## Round-1 statuses (the reviewer's)

| Id | Status | Reason, read from the tree |
|---|---|---|
| W-1 | fixed | `region_parts` now tests the object-only set only for a `str` name, so `["rod"]` or `{"a":1}` reaches `RegionInstrument` and is refused `no_region`. `to_maxim_entity` guards the same way. Pinned by `test_region_parts_gives_an_object_only_region_nothing` (list name, `NO_REGION`). |
| W-2 | fixed, with a new defect in the fold (DW-1) and an unmet caveat (DW-2) | `Checkpoint.check_fuel` refuses a frame whose `object_only` is not `object_only(fuel.tables, regions)`. The `object-only` case in `test_a_checkpoint_whose_parts_disagree_is_refused` covers it. |
| W-3 | fixed | `CLASSES[OBJECT_ONLY_REGION] = _c(_M, _2)`, and `docs/generated/refusals.md` row 87 reads `membrane, stage 2`. This is honest: the builders raise it at construction, as they raise `no_region` and `not_solid` (both `_M, _2`). The one `Frame.reading` caller in `src/` is `RegionInstrument.value`/`read`, which is also the membrane. A membrane refusal has no receipt kind (`receipts._refused` raises TypeError), so it never reaches an agent as a receipt. |
| W-4 | fixed (builder half); the mid-run half is deferred, NIT | `_refuse_object_only` runs in both constructors and in `to_maxim_entity`, tested by `test_the_membranes_builders_refuse_an_object_only_region`. The fold points the mid-run trigger at D2's checklist line ("Mid-tick fuel", PR (4)). That line names `Frame.object_only` reads, not an entity built before its region gained an object row. This is unreachable while every fuel insert names a new region, so the line could add "and an entity built before its region gained a row". |

## New findings on the folded lines

**DW-1. SHOULD-FIX. `checkpoint.py::Checkpoint.check_fuel` (called from `Simulation.restore`): the new frame check runs before the state digests are compared. A forged fuel store is now refused by a derived-set comparison, or crashes, where the base refused it with the digest ValueError.**
Restore used to go: `check()`, then the documents, the bodies type, the fuel types, then `_adopt`, which recomputes member 10 and refuses `does not match its digests`. The fold inserts `object_only(fuel.tables, …)` between the fuel type checks and `_adopt`. `object_only` reads `tables.objects["region_id"]` before anything has checked that column. The documents-then-fuel-types order itself is unchanged.
Failure scenario (probed in the export, with and without documents, using `tests/test_inputs.py`'s `_forged`/`_column`):

| forge (Tables of the right type) | base order (frame check removed) | folded tree |
|---|---|---|
| `objects.region_id[0] += 1` | ValueError `does not match its digests` | ValueError `frame names other object-only regions than its fuel store` (blames the frame, not the forged store) |
| `objects` without `region_id` | ValueError, digests | **KeyError `'region_id'`** (uncoded crash) |
| `region_id` as `["x"]` | ValueError, digests | ValueError `invalid literal for int()` |
| `objects=None` | AttributeError | TypeError (pre-existing: malformed columns wait for step 9's loader) |

The Tr4 test docstring defers malformed columns to step 9's loader. At the base, though, the digest refused these three cleanly, so the fold made them worse. This is the same trap the fold table notes for its first attempt (the check in `Checkpoint.check`), moved one step later.
Fix (verified): keep the type checks in `check_fuel`. Move the frame comparison into its own method, called in `restore` after `cls._adopt(...)` returns (the digests have then held the store), before `return sim`; a raise there discards the new instance. With this change all three forges refuse `does not match its digests` again, and `test_checkpoint.py`, `test_inputs.py`, `test_object_only.py` and `test_replay.py` pass (173 passed), the `object-only` parametrized case included. Placing it inside `_adopt`, after the members check, works too. Add a forge of `objects.region_id` to `test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold`, so the order is pinned.

**DW-2. SHOULD-FIX. `Checkpoint.check_fuel` docstring and its invariant: "Every tick that changes the fuel tables applies a record, so it publishes". That is false when a publication raises, and round 1's W-2 caveat was not recorded.**
`test_a_restore_after_a_publication_that_raised_republishes_the_frame_the_run_showed` supports exactly this: a tick commits, its publication raises, and the checkpoint carries the previous frame. Today no tick after construction changes the tables, so the equality holds in 6.0b. Once PR (4)'s `imagine` inserts fuel, a tick whose publication raises leaves a frame without the new object-only name while the store holds it, and restore refuses a legitimate checkpoint. The checklist's "Mid-tick fuel" line (PR (4)) covers reads of the draft, not this. Fix (unverified, text only): correct the docstring ("holds while no tick after construction changes the tables, 6.0b") and add to the PR (4) line: "restore's frame check then compares with the tables as of the frame's tick, or re-derives; a publication that raised must still restore".

**DW-3. SHOULD-FIX. `docs/design/fire_solid.md` §2 (the contract's owner, O215) no longer says where the code arises.**
§2 says `object_only_region` is refused "an act at stage 2, a reading as `Frame`'s one exception type. `region_parts` gives it nothing", and the consumer table's bridge row says "no instruments or modulators". In the code, though, both constructors and `to_maxim_entity` now raise it at the membrane, and `to_maxim_entity` refuses where `region_parts` returns empty parts. A host that builds an entity per region name (the contract it depends on) would read §2 and expect an empty entity, then get a `Refused`. `subcell_solids.md` §447's registry row ("an act … or a reading") has the same omission. Fix (unverified): in §2, replace "`region_parts` gives it nothing" with "the membrane builds nothing for it: its builders and `to_maxim_entity` refuse it, `region_parts` returns no parts (pending the owner, Bio SF1)". That is about the same number of words as the text the fold cut from the paragraph, so it doesn't break the budget.

**DW-4. NIT. `bridge.py::region_parts`'s object-only `return {}, {}` has no shipped caller that reaches it.**
`to_maxim_entity`, the only `src/` caller, refuses a string object-only name before calling `region_parts`. The branch is now reached only from tests, and it disagrees with `to_maxim_entity` on the same input (empty parts against a refusal). When the owner rules on Bio SF1, one of the two behaviours should go. Until then, say in `region_parts`'s docstring that `to_maxim_entity` refuses first.

**D15 and the membrane (the question put to me).** No code reaches an agent. The builders' refusals are raised to the host code that builds parts, just as `no_region`/`not_solid` are today; they are not a `ModulatorResult`. No `StructureModulator` can exist on an object-only region, so its `execute` can't return the code as agent text. A modulator on a cell region reaches stage 2 only for its own region, which is not object-only. The membrane stage's registered reply ("the modulator's result") is, for constructor refusals, the same pre-existing approximation `no_region` already carries. It is not new in this fold.

**Gate rows (`scripts/gate_rows_fuel.py`).** Honest. `holds_m` is registered under `_OBJECT_ONLY`, "no input". The comment's "of any size … squares to inf and compares False" matches the products in `holds_m`, and "none of them raises" holds for a 3-vector point, which stage 1 guarantees (`zip(strict=True)` would raise only on another length). `check_gates` over the export's `src`, `scripts` and `tests` returns `[]`.

**Callers.** `_refuse_object_only` is called by `RegionInstrument.__init__`, `StructureModulator.__init__` and `to_maxim_entity`. `Checkpoint.check_fuel` is called by `Simulation.restore`, `fuel_geometry.holds_m` by `fuel.object_holds`, and `simulation._frame` by `__init__` and `_publish`. All are on the shipped path. `Frame.reading` now resolves the region first (unknown is still ValueError), then refuses an object-only region, so the behaviour is unchanged.

## What I ran

- The probe above (with and without the new check, then restored; the probe file was deleted).
- DW-1's fix applied and then reverted (copies restored; `diff -q` clean).
- `pytest -n 4` on `test_object_only`, `test_refusals`, `test_stimuli_rows`, `test_frames`, `test_sem_bridge`, `test_act_validation`, `test_checkpoint`, `test_inputs`, `test_digest_numbers` and `test_replay`: 555 passed, 1 skipped, 4 xfailed (all pre-existing).
- `lint_gates.check_gates` on the export's files.

## Not checked

`lint_standards.py` as a whole: the export is not a git checkout, so `git ls-files` fails. I also didn't run mypy, ruff or the full gate, and I didn't regenerate `refusals.md` myself (I relied on `test_refusals`). I didn't check the geometry of `holds_m`/`owns` (the Physics lens) or the other lenses' folds.
