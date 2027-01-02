# Wire integrity, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| W1 (round 1: a v3 scene with fuel passes `inputs.build`, then `from_documents` raises TypeError) | deferred (owner's (c)) | The trigger is the commit in which Simulation owns the store. `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is `xfail(strict=True, raises=TypeError)` and runs on the shipped path (`Simulation.from_documents`). Its reason now gives (c)'s date as 2026-12-24. It re-raises only its own precondition's TypeError. Ran: XFAIL. |
| Wd1 (SHOULD-FIX: "the header never names a scene the build refuses") | fixed, with a leftover copy (We2) | `inputs.py:160-162` now says what `build` judges (each entry against its recipe, before any grid) and that construction judges overlap, extent and the store's limits. The test docstring (`test_inputs.py:250`) says the same. The new holder of the claim is true: `recorder.header_of` takes a built `Simulation`, and it is the only producer of a new header in src and scripts (`Header.read` also appears in `intent_log.py:273`, a reader, and in `replay.py:123/154`, which compare a built simulation's header). The commit message corrects f35a6c7b first. But `store_fold.md`'s row still says it (We2). |
| Wd2 (SHOULD-FIX: `name_object` not in the ownership scans) | fixed | `test_ownership.py:691` `OUTCOME_CALLS` and `:752` `WORLD_EDITS` both list `name_object`. I planted `grid.name_object("x", None)` in `applier.py`, and both scans went red (2 failed). Restored. |
| Wd3 (NIT: the order check raised ValueError) | fixed | `topology.py:94` raises `TypeError`. `test_scene_fuel.py:321` expects `pytest.raises(TypeError, match="inserts come last")`. Passes. |
| Wd4 (NIT: §5.1 "slabs ≤ 2 mm") | fixed | §5.1 says "sizes ≤ 2 mm". `wc -w` gives 5,903. |
| Wd5 (NIT: stale index across `replace` at the same count) | fixed | `Tables.solids` is now a property keyed on the identity of the geometry column (`_Built`). `frozen_columns` returns a `MappingProxyType` over `frozen` arrays (immutable `bytes` memory), so `objects["geometry"]` is the same object on every read, and the same object means the same bytes. `dataclasses.replace` copies `_built` (an init field), and the identity check then rebuilds the index. `appended` seeds `_Built` with the new column. The only outside constructor, `test_fuel_objects.py:426`, omits `_built`. Both of the author's tests pass. |
| Wd6 (NIT: the red gate's assertion is weaker than its name) | deferred | Trigger: the commit in which Simulation owns the store. `docs/plans/checklists.md:355` says that commit's test also asserts the store holds the object (Wd6). The gate's assert is still only `"kindling" in …regions`. That is acceptable while the gate is red, and the checklist line holds it. |
| Ad1, Td1, Ed4 (same defect as Wd1) | fixed (as Wd1; set from my lens) | Same evidence as Wd1. |
| Ad2 (same defect as Wd2) | fixed (as Wd2) | Same plant. |
| Fd1 (author's `deferred`, on the owner's ruling) | deferred, confirmed | B94's body has the case and its numbers (4,096 × 4,095 = 16,773,120 exact tests, 94.8 s). Its `lands_with` names "the first scene or `imagine` batch from outside the repository (6.0b PR (4)'s `imagine`)", as ruled. `overlap_index.py`'s docstring no longer says "the few that pass" and points to B94. |
| Ed5 (a) (author's `folded`) | fixed (from my lens: caller, contract, docs, gate row) | Caller on the shipped path: `Scene.__post_init__` calls `_check_fuel` → `check_entries` → `_seen_by_overlap` for every scene, fuel or not, so `Scene.from_dict`, `inputs.build` and `from_documents` all reach it. One constant: `SEEN_EXTENT_UM` in `fuel_geometry.py`, imported by `fuel_catalogue` and `scene_fuel`. Refusal: `too_small` with `field="primitives"`, an existing code (`generated/refusals.md`: stage 2, load). No new code, so (c) holds. Gate row: `check_entries` keeps its `meets` row in `gate_rows_fuel.py`. Doc: §1.3 says "Fuel's and solid primitives' extents exceed 2 mm". The committed scenes (`alley_box`, `formats/v0–v3`) still read: the scene and replay modules pass. One stale reference is left in its docstring (We1). |
| Ed5 (b) (author's, to B67) | deferred, confirmed | `B67`'s `lands_with` is "the scene check in `dev_velocity.md` V6, or the first branch that adds a game scene (format fixtures don't count), whichever comes first (reworded, owner 2026-12-25)". That matches the ruling. Its body records the 2 mm floor and says it holds scenes only. The generated `standards_backlog.md` row matches the record. No B95 file exists (`ls docs/standards_backlog`). |
| P2 (author's `folded`; status touches my lens only for the doc) | doc half fixed | §1.2 reads "A rod's nodes are cylindrical shells."; "(DP probe f)"; "as a copy" dropped; 5,903 words. The test exists at `test_fuel_objects.py:522` and passes. Physics sets the test's status. |

## What I checked

- Read: the brief, `commit.txt`, `store_delta_fold.md`, my delta-1 report, the code-review charter's Wire row, the fold's 31-file diff, fire_solid §1.2, §1.3, §5.1–§5.3, the B67 and B94 records and their generated rows, and `checklists.md` Step 6's new lines.
- Producers and consumers outside the hunks, for each contract the fold touched (11 rows below). Greps over `src scripts tests docs`:
  - `name_object`;
  - `solids=`, `_built` and `.solids`, plus every `Tables(` constructor (2);
  - `Header.read`/`header_of(` (5 sites);
  - `origin_m`/`size_m` consumers of `Placement` (3 outside `fuel_geometry`);
  - `Scene(`/scene imports (5 modules);
  - `B95` (2 hits);
  - "never names a scene" (4 docs and 1 src);
  - scene files with `extent_m` (8).
- Ran from my copy, with `simcore` resolving inside it (`<venv>`):
  - `test_scene_fuel test_fuel_objects test_inputs test_overlap test_fuel_catalogue test_ownership test_lint_gates test_formats test_refusals test_replay test_imagination test_scene_v1`: 4,575 passed, 5 xfailed.
  - `test_records.py`: 110 passed, 1 failed (`test_lint_records_runs_alone_on_this_repository` needs git, so I couldn't verify it).
  - One plant (the Wd2 proof): 2 failed, then restored.
- Afterwards, `diff -r` of src, tests and scripts against `tree` was clean.

### Contract table (the fold's additions and changes)

| Contract (owner) | Producers before → after | Consumers before → after | What each gets |
|---|---|---|---|
| Solid primitive extent floor (fire_solid §1.3) | none → `scene_fuel._seen_by_overlap` via `check_entries` | `Scene.__post_init__` (every scene, every caller: `from_dict`, `inputs.build`, `from_documents`) | A v3 scene with a solid ≤ 2 mm is now refused `too_small`. Before, it was read. No committed scene is affected (suite green). Air is exempt. Imagined primitives are not held (B67 says so). |
| `SEEN_EXTENT_UM` | `fuel_catalogue` computed `2 * OVERLAP_TOLERANCE_UM` → one constant in `fuel_geometry` | `fuel_catalogue._seen_by_overlap`, `scene_fuel._seen_by_overlap` | The same 2,000 µm. One holder. |
| `check_entries(solids=…)` signature | `Sequence[Solid]` → `Sequence[tuple[str, Solid]]` | `Scene._check_fuel` (the only caller in src) and tests | Updated in both places. The name is `p.name or p.kind`. |
| `Tables.solids` | init field rebuilt on a count mismatch → a property cached on geometry identity | `FuelDraft._refuse_overlap`, `appended` | Always the index of the present objects. The constructor's keyword `solids=` was removed. No caller used it. |
| `Placement.origin_m`/`size_m` | as authored → normalised to whole µm in metres | `fuel_rows._geometry`, `fuel_rows` strips (`coordinate_um` again, idempotent), `scene_fuel.requests` range check (`:141`), `solid_of` | The same µm everywhere. The range check now compares the normalised value, a sub-µm change. |
| Topology order check | `ValueError` → `TypeError` | none in src catches either | No refusal path changed. |
| Ownership scans | `name_object` unseen → seen | `test_ownership` | Proven red by a plant. |
| `inputs.build`'s judgement | claim: a header never names a refused scene → claim moved to `recorder.header_of` | `from_documents`, `recorder` | The claim is now true on the shipped path. |
| Gate rows | `FuelDraft.append`, `FuelStore`, `node_thicknesses_m` `meets` → `no input`; `Tables.solids` added | `lint_gates` | `test_lint_gates` passes. |
| B67 trigger | "first branch that authors a scene" → "first branch that adds a game scene (format fixtures don't count)" | review | Matches the owner's 2026-12-25 wording. |
| B94 trigger/body | adds Fd1's worst case; trigger adds "from outside the repository" | review, PR (4) | Matches the ruling. |

## New findings

**We1, NIT: `src/simcore/core/scene_fuel.py::_seen_by_overlap`, its docstring: "The two-cell rule at read is B95."**
B95 went back to the pool (fold record, commit message), and no B95 record exists. The two-cell rule at read is B67's. Failure scenario: the next session that takes the free id B95 for an unrelated row turns this pointer into a wrong citation. Meanwhile a reader looking for the deferral finds nothing. `lint_ids` checks lesson and decision citations but didn't catch a `B` citation to a missing row. The comment fold drifted from the record fold in this very commit. Fix (unverified): "…is B67." No word budget applies, since it is code.

**We2, NIT: `docs/design/reviews/fuel_objects/store_fold.md`, the A1/W1/D3/E1/T1 row.**
The fold edited this row (the date of (c), 2026-12-25 → 2026-12-24) and left in the same row "so the header never names a scene the build refuses (T1's second half)". The commit and `store_delta_fold.md` withdraw that claim. The round-1 fold record now states, uncorrected, a claim the next commit calls false. The commit message also says "store_fold.md … corrected", which reads as if the row were whole. Failure scenario: a reader of the round-1 record, or a status pass that greps fold records, takes T1's second half as achieved. Fix (unverified): strike or qualify the clause in that row, e.g. "…each entry against its recipe (`scene_fuel.requests`); the header claim is withdrawn, see `store_delta_fold.md` Ad1". Or add one line to its corrections paragraph.

## Not findings

- §1.3's "Fuel's and solid primitives' extents exceed 2 mm" is unqualified, and `imagine`d primitives are not held to it. In §1.3's context, overlap judges fuel against "a scene's solid primitives as authored" (O280), so the sentence is about those. B67 records that the floor holds scenes only.
- `Placement`'s generators are built eagerly over `self.origin_m`/`self.size_m` before the `__setattr__`, so the normalisation reads the authored values. The refusal order is unchanged.
- The ruling dates agree across the red gate's reason, `store_fold.md`, B94's title and date, and the commit.
- B94's arithmetic: 4,096 × 4,095 = 16,773,120.
- The fold record's mutation counts for Ed5 (6, 7, 3, 1) agree with the test set I read (five at 2 mm plus the unnamed cylinder; plus the slat; the error-message matches for the radius mutation). I didn't rerun them. That is Executor's.
- The `fields.py` docstring's "no writer until the digest commit" agrees with `checklists.md`'s digest line (A2).

Statuses, 13 rows:
- 9 fixed: Wd1, Wd2, Wd3, Wd4, Wd5, Ad1/Td1/Ed4 (one row), Ad2, Ed5 (a) and P2's doc half.
- 4 deferred: W1, Wd6, Fd1 and Ed5 (b).
- 0 open, 0 rejected.
New: We1 NIT `scene_fuel.py::_seen_by_overlap` cites B95, which is returned to the pool (should be B67). We2 NIT `store_fold.md` A1/W1 row still asserts the withdrawn header claim, in a row this fold edited.
