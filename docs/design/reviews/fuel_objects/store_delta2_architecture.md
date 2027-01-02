# Architecture, delta round 2: 6.0b PR (2)'s fold (c4b58c4a)

## Statuses

| Finding | Status | Evidence from the tree |
|---|---|---|
| A1 (BLOCKER) shipped path crashes, store has no caller | deferred (owner's ruling (c)); trigger: the commit in which Simulation owns the store | Strict red gate `tests/test_inputs.py::test_a_world_with_fuel_runs_with_its_fuel_in_the_store` ran XFAIL; its reason now dates (c) 2026-12-24. No new refusal code |
| A2 (BLOCKER) no declared writer for the fuel tables, `fuel_pending` not retired | deferred (owner's (c)); trigger: the digest commit | `fields.py` still reserved with no writer, as (c) allows. It is now held by `docs/plans/checklists.md` Step 6, "The digest commit (after O275)", which says each item is read by a test |
| A3, A4, A5 | fixed (unchanged since delta 1) | No regression in the fold's diff |
| A6 (NIT) two overstated claims | fixed | `fuel.judge`'s docstring says "before they are stored … the rows … are already built". fire_solid §1.3 says "checked before storing" |
| A7 (NIT) limits and components have two holders | deferred; trigger: Simulation owns the store | Now on the checklist ("the store is built from the catalogue, so the limits and components have one holder (A7)") |
| Ad1 (SHOULD-FIX) "the header never names a scene the build refuses" | fixed (claim withdrawn and replaced by a true one) | `inputs.build`'s comment names what it judges and points to `recorder.header_of`. grep shows `header_of` is the only writer that builds a header (`Header.read` of `world_of(simulation)`). Everything else reads one (`replay.py`, `intent_log.py`). Residual: see Ae3 |
| Ad2 (SHOULD-FIX) `name_object` unknown to the scans | fixed | `name_object` is now in `OUTCOME_CALLS` and `WORLD_EDITS` (`tests/test_ownership.py`). I checked the 2-failed mutation proof in delta 1 |
| Ad3 (NIT) A2's and A7's deferrals have no holder | fixed | `fields.py`'s docstring is now true ("no writer here until the commit that gives Topology the store's token"). `checklists.md` lists A2, A7 and Wd6 against their commits. That was one of the two fixes I offered |
| Ad4 (NIT) Topology's order refusal raised ValueError | fixed | `topology.apply` raises `TypeError` with "a programming error" |
| Ad5 (NIT) red gate's `raises=TypeError` widened | fixed | The gate's body re-raises only a TypeError whose message contains "built with the fuel catalogue and the fuel store's draft". Any other TypeError becomes an AssertionError, which `raises=TypeError` does not accept, so the gate fails |
| Ad6 (NIT) `Tables.solids` stale at the same row count | fixed | `Tables._built` keeps the index together with the geometry array it was built from. `solids` rebuilds when `objects["geometry"] is not` that array. `appended` passes the grown index together with the new column. Columns are read-only, so identity is a sound staleness test. Both directions are tested (the author reports both mutations as red, and the tests pass here) |
| Ed5 (other lens, its fold touches mine) | (a) folded; I am not setting Executor's status | I set no status. Placing the floor in `scene_fuel.check_entries` raises Ae1 and Ae2 below |

## What I checked

- I read `BRIEF.md`, `commit.txt`, `store_delta_fold.md` (including the owner's rulings) and my delta-1 report. I read all 12 code, script and test hunks of `diff.patch` and the doc hunks (fire_solid §1.2, §1.3, §5.1, B67, B94, checklists, the `store_fold.md` row).
- I also read `scene.py` (`_check_volume`, `Box`/`Cylinder.__post_init__`, `Scene._check_fuel`), `overlap.py`'s `Solid` union, `imagination.py`'s imports of the scene primitives, `refusals.py`'s `TOO_SMALL` class, `subcell_solids.md` §11.3, `data/world/limits.yaml`, `world_limits.py`, `fuel_catalogue._within_limits`/`_seen_by_overlap`, `torch_pilot.md`'s 2 mm slab floor, and `recorder.header_of` with every `Header.read` site.
- I confirmed that `simcore.__file__` resolves inside my copy.
- I ran 9 modules: `test_inputs`, `test_scene_fuel`, `test_fuel_objects`, `test_overlap`, `test_fuel_catalogue`, `test_fields`, `test_ownership`, `test_lint_gates`, `test_refusals`. Result: 473 passed, 3 xfailed, 0 failed.
- I ran 1 mutation and restored it: `if not entries: return` at the top of `check_entries`. One test fails (`test_an_unnamed_thin_solid_is_named_by_its_kind_and_thin_air_is_read`), so the "with or without fuel" claim is guarded by one test. `diff -r` of `src`, `tests` and `scripts` against `<R>/tree` is clean.
- I checked file sizes: `scene_fuel.py` 148 lines, `fuel.py` 222, `fuel_geometry.py` 187, `scene.py` 495 (unchanged by the fold apart from one line, and already near the 500-line limit). `lint_sizes.py` reported nothing.

## New findings

### Ae1 SHOULD-FIX: a new `too_small` producer that subcell_solids §11.3, the owner of S1's recoding, says will not exist
`src/simcore/core/scene_fuel.py::_seen_by_overlap`, `docs/design/subcell_solids.md` §11.3.

§11.3 says "**`too_small` is produced by nothing.** Its producers are recoded", and it lists three: the cell-centre test, `scene._check_volume`'s zero volume (which becomes `out_of_range`) and `_voxelize`'s outside-the-world branch. The fold adds a fourth producer that S1 must keep, because the 2 mm floor is about authored geometry in metres, not about representation. That makes the code and the contract's owner disagree.

Failure scenario: the S1 branch follows §11.3, recodes the three listed producers and retires `too_small` (or its class) as unused. The scene floor then either fails to compile against the removed code, or it is quietly recoded under review pressure. In the second case a scene refused `too_small` before S1 is refused under another code after it, and §11.3 says a code change like that is a replay break to record.

Fix (unverified): give the floor the code S1 already plans for the analogous zero-volume case (`out_of_range`, which is also what a fuel entry below its range gets). Alternatively, say in §11.3 that the scene's 2 mm floor keeps `too_small`. That is a word-budgeted edit to a design that doesn't grow, so the first option is cheaper.

### Ae2 NIT: a primitive's thickness is judged in the fuel-entry module, not where primitives are made
`src/simcore/core/scene_fuel.py::check_entries`, `src/simcore/core/scene.py::Scene._check_fuel`.

The floor is a property of every solid primitive. It holds with no fuel at all. Yet it runs inside `check_entries`, whose job is the scene's fuel entries, and `_check_fuel`'s docstring now mixes the two jobs. CLAUDE.md says geometry "is validated where primitives are made", and B67's two-cell rule will land there (`scene.py`, beside `_check_volume`, which already raises `too_small` for primitives). The result would be two thickness checks on primitives in two modules, one of them inside the fuel module.

Failure scenario: a later change narrows `check_entries` to scenes that have entries. That is a natural refactor, and I planted exactly that mutation. Only one test then holds the floor. If that test is also edited, thin primitives in fuel-free scenes pass silently, while §1.3 still claims every solid primitive exceeds 2 mm.

Fix (unverified): make it its own `Scene._check_...` step in `scene.py`, run over `self.primitives` (scene only, because `Box`/`Cylinder.__post_init__` would also catch imagined primitives, which ruling (a) leaves out). Keep `SEEN_EXTENT_UM` as the shared constant. The gate row moves with it.

### Ae3 NIT: two stale pointers left by the fold
- `src/simcore/core/scene_fuel.py::_seen_by_overlap`'s docstring ends "The two-cell rule at read is B95." B95 went back to the pool. The row is B67 (commit message, `store_delta_fold.md`, the B67 body).
- `docs/design/reviews/fuel_objects/store_fold.md` row A1/W1/D3/E1/T1: the fold edited this row (the date) but kept "so the header never names a scene the build refuses (T1's second half)", the causal claim that Ad1 found false and the commit withdraws. The correction lives only in `store_delta_fold.md` and the commit message, so a reader of `store_fold.md` gets the false reason.

Fix (unverified): change "B95" to "B67". In the row, cut the clause or point it to `store_delta_fold.md` (Ad1).

## Not findings

- **The 2 mm in `limits.yaml` and `SEEN_EXTENT_UM` are two rules, not one contract in two places.** `min_slab_thickness_m: 0.002` is torch_pilot §3's slab floor: data, slabs only. `SEEN_EXTENT_UM = 2 * OVERLAP_TOLERANCE_UM` is derived in code from the overlap tolerance and covers every extent. They have different bases and only coincide in value; each has one owner. fire_solid §1.3 states the overlap rule once. §5.1's "sizes ≤ 2 mm" and line 327's "2 mm slab floor" point to them and do not restate them. The two `_seen_by_overlap` functions (catalogue ranges in metres, scene solids in µm) apply one rule to two input shapes through the one constant. That is acceptable, though sharing a name invites confusion.
- **`Placement` normalising in `__post_init__`** moves the whole-µm rule to the one type every table is built from, and `fuel_rows._geometry` no longer repeats it. That is the push-invariants-into-types fix.
- **`Tables._built` as a lazily set cache on a frozen dataclass** is excluded from `compare` and `repr`. The identity test is sound because columns are read-only. A caller could pass a mismatched `_built` with the same geometry array, but the only constructor that passes it is `appended`, and the name is private.
- **`_extents_um`'s `isinstance(Box)` / else-cylinder** is exhaustive over `Solid = Box | Cylinder`. mypy would flag a third member that lacks `radius`.
- **Gate-row moves** (`FuelDraft.append`, `FuelStore`, `node_thicknesses_m` to `no input`; `Tables.solids` added) match their reachability, and the future paths are on the checklist.
- **The red gate's narrowing** keeps `raises=TypeError` at the narrowest type and adds a message check in the body, so the gate stays strict.

Statuses: 10 fixed (A3, A4 and A5 unchanged; A6 and Ad1–Ad6 newly fixed), 3 deferred (A1, A2, A7), 0 open, 0 rejected.
New: Ae1 SHOULD-FIX `scene_fuel.py::_seen_by_overlap` adds a `too_small` producer that subcell_solids §11.3 says S1 leaves at none; Ae2 NIT the primitive floor lives in the fuel-entry check, not where primitives are made; Ae3 NIT stale "B95" pointer and `store_fold.md`'s withdrawn header claim.
