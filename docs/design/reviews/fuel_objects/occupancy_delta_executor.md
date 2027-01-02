# Delta round, Executor lens (also ruling on Trust and Determinism round 1): 6.0b PR (3) occupancy

Reviewer: Executor, delta. Export `occd_executor` (imports checked: `simcore.core.fuel` and `simcore.adapters.sem.bridge`
resolve to the export; `HAVE_MAXIM` True). Read: `occ_delta.patch` (the fold), the round-1 reports of the Executor, Trust
and Determinism lenses, and `occupancy_fold.md`. The fold table's statuses are the author's. The statuses below are
mine, read from the tree. Nothing under `spikes/specgen1b` was read.

## Statuses

| Id | Status | Reason, read from the tree |
|---|---|---|
| E1 | deferred (owner) | `kindle.target` unchanged. It still gives `['rod']` at (2000, 480, 600) and `['rod', 'wall_south']` at CORNER (re-probed). The texts now say so honestly: §2's row "solid regions' boxes, objects' too", O299 point (4), the test module's docstring, and checklist "Kindle's target". The trigger is missing: see NIT-1. |
| E2 | fixed | `owns` is `inside(name, 0.0) and object_holds(...) is not False`. Footprint = `box_um()/1e6` = `solid_of`'s bounds, and a cylinder's centre ± radius is exactly its box, so the gate changes no ruling. The old-`owns` mutant stays green on 7 files, as it should for an equivalent rewrite. |
| E3 | fixed | As T SF1. |
| E4 | fixed | DOWEL has r = 1/64 m. `<=`→`<` in `holds_m` goes RED in two tests (my run). |
| E5 | deferred | Checklist "Mid-tick fuel" (PR (4), trigger: `imagine` inserts fuel mid-tick). `InsertFuel` has one producer, `scene_fuel.py:148`, so construction only. |
| T SF1 | fixed | `isinstance(region, str) and ...` in `region_parts`. The new test expects `NO_REGION` for `["rod"]`. Removing the `isinstance` goes RED (my run). |
| T SF2 | fixed | `holds_m` squares as products. I probed (1.3e154, 1.3e154), (±1e308), inf and nan: all False, no raise. The 1e200 and 1e300 cases are tested. The gate row comment no longer claims an extent check, and `holds_m` has its own row. `check_gates` is clean. |
| T SF3 | deferred (owner) | As E1. |
| T N1 | fixed | `_c(_M, _2)` matches the precedent of `no_region`/`not_solid` (bridge constructors). `refusals.md` row "membrane, stage 2". Reverting to `_c(_2)` goes RED on the byte-for-byte artifact test. The code comment's pointer to `Frame.reading` as a producer was dropped. §2 still states that readings are refused, so this is acceptable. |
| T N2 | fixed | The dominant term (`object_holds` per other solid) is now box-gated (E2). The per-act `object_only` rebuild in `_check_region` is left: I measured 0.40 ms at 4,000 regions / 2,000 objects, against a 100 ms tick. Not a defect. |
| D1 | fixed | No `**` in `holds_m`. A `**` regression goes RED via the overflow cases (my run: `d ** 2`, `r ** 2`, two tests). A pure rounding regression with no overflow (say `math.pow`) would also overflow-raise, so it is covered too. `numpy.square` would not be. |
| D2 | deferred | As E5, same checklist line. |
| D3 | fixed | `Checkpoint.check_fuel` refuses a frame whose `object_only` is not its store's. The `[object-only]` case goes RED with the check off, and also when restore skips `check_fuel`. The type checks moved intact. `test_inputs.py` passes. The fold introduced a new problem, though: SF-1 below. |

On the owner-pending items, as the brief asked:
- **§3.1 guard wording.** The checklist says "pending the owner". It is honest.
- **Kindle.** Stated honestly in four places. It is not yet given a trigger (NIT-1).
- **O299's points.** The record says "pending" and now names where each point lives. It is honest.
- **`to_maxim_entity` refusing.** This is stated only in a code comment and in the fold table (NIT-2).

## New findings on the changed lines

No BLOCKER.

### SF-1 SHOULD-FIX `src/simcore/core/checkpoint.py::Checkpoint.check_fuel`: its stated invariant is false on the raised-publication path, and it will refuse a legitimate checkpoint once fuel is inserted mid-run

The docstring says: "Every tick that changes the fuel tables applies a record, so it publishes: the last frame saw the
tables as they stand." This misses a path the project supports on purpose.
`tests/test_checkpoint.py::test_a_restore_after_a_publication_that_raised_republishes_the_frame_the_run_showed` commits
a tick whose `_publish` raises. The checkpoint then carries the previous frame by design ("republishes the frame the
run showed"). If that tick had named a fuel object, the stale frame's `object_only` would lack it. `check_fuel` compares
it with the current tables and regions, so it would raise `ValueError`, refusing a checkpoint that round-1 D1's contract
says restores.

**Failure scenario:** PR (4)'s `imagine` inserts a rod at tick 11, tick 11's publication raises, and `restore(checkpoint())`
is refused. No failure today: `InsertFuel` is produced only at construction (`scene_fuel.py:148`), so `object_only` is
constant after frame 0. This is why it is a SHOULD-FIX and not a BLOCKER. The fold introduced the claim and the check,
and the D2/E5 checklist line that carries PR (4)'s mid-tick work doesn't mention it, so PR (4) would inherit a false
invariant.

**Fix (unverified):**
1. Correct the docstring to say the check is exact while fuel is placed only at construction, and name the
   raised-publication path.
2. Add to checklist "Mid-tick fuel" that `check_fuel` must then compare against the state the frame was published from,
   or give way to deriving the set on restore (round-1 D3's other option).

### NIT-1 `docs/plans/checklists.md` "Kindle's target" and "No shipped fuel before PR (3)": the kindle deferral has no trigger

"No shipped fuel before PR (3)" argues that fuel may ship after PR (3) "which refuses acts and readings on objects".
Kindle is not refused (E1), and the "Kindle's target" line names no trigger.

**Failure scenario:** the first scene with `fuel:` entries ships while the owner's ruling is still open, and a body's
kindle lights a pilot on an object-only region in shipped content.

**Fix (unverified):** make the kindle ruling a precondition of the first shipped fuel placement, in either line.

### NIT-2 `src/simcore/adapters/sem/bridge.py::to_maxim_entity`, `_refuse_object_only`: a contract change and an owner-pending choice that the contract's owner doesn't state

`fire_solid.md` §2 owns the rule. It still says only "`region_parts` gives it nothing". The fold made each builder
(`RegionInstrument`, `StructureModulator`) and `to_maxim_entity` raise `object_only_region`. The last of these is marked
"pending the owner" only in a code comment, with no checklist row.

**Failure scenario:** a membrane or host author reads §2, expects `to_maxim_entity("rod")` to give an empty entity, and
gets `Refused`. Or the owner's ruling is lost, because nothing tracks it outside this PR's review files.

**Fix (unverified):** one clause in §2 (builders and the entity refuse), and a checklist line for the owner's entity
choice. A change to §2's word count may need a cut elsewhere (word budget).

Checked on the changed lines and found sound:
- `holds_m` is pure and total over floats. Its µm→m conversions match the footprint's, and its `zip(strict=True)` axis
  order matches `solid_of`.
- `object_holds` is reduced to lookup plus `holds_m`.
- `Frame.reading` validates the name before refusing, and reads cells only after the check.
- `_frame` is the single frame builder for both publication sites.
- `StructureModulator`'s order is no_region → not_solid → object_only.
- `to_maxim_entity` leaves a non-string name to the builders' `no_region`.
- DOWEL sits clear of the other fixtures. The scene builds, and every `{"rod", "board"}` assertion was updated.
- ruff check, ruff format, and mypy are clean on the changed modules. Sizes: `simulation.py` is 495 lines. `check_sizes`,
  `check_gates` and `check_contracts` return no findings.

## What I ran

All runs used the fuel-occupancy venv, with `PYTHONPATH=src`, `-p no:cacheprovider` and `-n 4`.
- Pytest, 7 files: `test_object_only`, `test_checkpoint`, `test_refusals`, `test_sem_bridge`, `test_frames`,
  `test_act_validation` and `test_stimuli_rows`. Result: 423 passed, 1 skipped, 4 xfailed.
- Pytest: `test_inputs`, `test_replay`, `test_determinism`, `test_fuel_objects` and `test_sem_compat`. Result: 344 passed.
- `test_records`: 111 passed, 1 failed. The failure is `test_lint_records_runs_alone_on_this_repository`, and it is
  environmental: the export has no `.git`, so `git ls-files` exits 128.
- Mutations, each applied alone against the 7 files and restored, with `PYTHONDONTWRITEBYTECODE=1`. The script is
  `occd_exec_tools/mutate.py`. Results:

  | Mutation | Result |
  |---|---|
  | curved `<` | RED |
  | `**` | RED |
  | `region_parts` without `isinstance` | RED |
  | instrument, no refusal | RED |
  | modulator, no refusal | RED |
  | entity, no refusal | RED |
  | `check_fuel` frame check off | RED |
  | restore skips `check_fuel` | RED |
  | old `owns` | GREEN (equivalent, expected) |
  | refusal class `_c(_2)` | RED |

- Probes:
  - `holds_m` at huge, inf and nan points.
  - `kindle.target` at E1's points.
  - The `object_only` cost at 4,000 regions.
- ruff, mypy, and `check_gates`, `check_sizes` and `check_contracts` in-process.

## What I didn't check

- The full suite and `prepush.sh`.
- The 0.05 m tier and Godot.
- `records.py index` freshness and `lint_records`, which need git.
- `diff_cover`.
- The known-gap and physics prose (the Physics lens's).
- Word budgets.
- The fold's other lenses' findings (Bio, Wire, Physics, Architecture).
- A cross-machine `pow` check (impossible on one machine).
- An end-to-end body kindle.
