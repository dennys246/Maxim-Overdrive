# Executor, round on c5905641: the world owns the fuel store

Copy: `<scratchpad>/review_own/executor`, run with `<venv>/bin/python`, `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1`;
`simcore.__file__` resolved inside the copy. Mutation harness: `<scratchpad>/review_own/executor_work/mut.sh` (a single
exact-match string replacement, the four touched modules `test_fuel_objects.py test_inputs.py test_checkpoint.py
test_scene_fuel.py` run, then the file is copied back from `tree/`). After all runs `diff -r` of `src`, `tests` and
`scripts` against `tree/` is clean.

## Findings

### Eo1 SHOULD-FIX: `src/simcore/core/simulation.py::_check_documents` (with `checkpoint.py::Checkpoint.world`, `fuel.py::FuelStore.restored`)

The checkpoint's `FuelSnapshot` carries the store's `limits`, `components` and `version`, and `restore` adopts all three
without checking them against the documents, even when it is given the documents. The commit names "restore adopts a
checkpoint's fuel unchecked", but the test the checklist names to close it ("a restore with one fuel column changed is
refused") covers only the tables. The digest members will cover the tables, not the limits or the components, and not
whether a store is there at all. So after the digest commit, part of this stays open, and no item names it.

Failure scenario, run (`<scratchpad>/review_own/executor_work/probe.py`). A world built by `from_documents(_fuelled())`
is checkpointed. Then `Simulation.restore(cp', documents=_fuelled())` is called with:
- `cp' = replace(cp, fuel=replace(cp.fuel, limits=replace(limits, max_objects=1)))`: adopted; the restored store holds
  `max_objects == 1`, so a later `imagine` is refused against limits that no document says.
- `cp' = replace(cp, fuel=None)`: adopted; a world whose documents carry a catalogue now has no store, so later fuel
  inserts would hit `_insert_fuel`'s TypeError.
- `cp' = replace(cp, fuel=replace(cp.fuel, version=99))`: adopted at version 99. Version is the key the digest
  members are rehashed on (sim_core §9), so a forged version can make a cache look current when it isn't.

`_check_documents` already compares the material table and the action limits with the checkpoint for exactly this
reason. A7's "the catalogue is the one holder of the limits and components" also gets a second holder again, in the
checkpoint.

Proposed fix (unverified): in `_check_documents`, refuse `content_mismatch` unless `checkpoint.fuel` is present and its
`limits == inputs.catalogue.limits` and `components == component_order(inputs.catalogue.chemistry)`. Or drop `limits`
and `components` from `FuelSnapshot` and rebuild them from the catalogue at restore. Either way, widen the checklist's
digest-commit line to name these checks, not just a changed column.

### Eo2 SHOULD-FIX: `src/simcore/core/fuel.py::FuelStore.restored` (the limits it passes on)

No test notices when the restored store loses its limits. Mutation O3: `restored` builds the store with
`replace(s.limits, max_objects=1)` instead of `s.limits`. Result: 189 passed, 2 xfailed, all green. The new snapshot
test asserts `tables`, `version` and `components` after a restore, but not `limits`. The `inputs` gate test checks only
`tables` and `version`. The commit lists "restored resetting the version" as a proven guard. The limits, which are
half of what A7 is about, have no guard. Proposed fix (unverified): add
`back.snapshot().limits is taken.limits` (or `==`) to
`test_a_snapshot_keeps_the_store_it_was_taken_from_and_restores_it_at_its_version`.

### Eo3 NIT: `src/simcore/core/simulation.py::Simulation.from_scene` (`catalogue=`)

The new `catalogue` parameter of `from_scene` has no caller: nothing in `src`, `scripts` or `tests` passes it (grep).
Mutation O6, `from_scene` passing `catalogue=None` to `_constructed`: 189 passed, all green. The fuel branch of
`_constructed` is exercised only through `from_documents`. This is capability with no caller ("A fix ships with a
caller"). Its docstring promise, that a scene with fuel and no catalogue is refused, is tested only via
`scene.build`. Proposed fix (unverified): either a test that builds `from_scene(..., catalogue=CATALOGUE)` with a fuel
entry and asserts the store holds it, or drop the parameter until a caller needs it.

### Eo4 NIT: `tests/test_inputs.py::test_a_world_built_twice_holds_the_same_fuel_tables`

The test compares `tobytes()` of each column but not shape or dtype. An empty `(0,)` column and an empty `(0, 0)`
column both give `b""`, which is the exact bug this commit fixes. With today's one-stick scene the columns aren't
empty, so this is weak, not wrong. Proposed fix (unverified): also compare `a[k].shape` and `a[k].dtype`.

## What I checked

- **Baseline:** the four touched test modules gave 134 passed (`test_fuel_objects`, `test_inputs`, `test_checkpoint`),
  and with `test_scene_fuel` added, 189 passed and 2 xfailed. `test_replay.py` + `test_simulation.py`: 98 passed.
  `test_lint_gates.py`: 24 passed.
- **The commit's five mutation proofs:** I reproduced all five, and all five went red.
  1. `empty_columns` back to the width-0 encoding: red, 2 failed. The failures were the new zero-component test and
     `test_inputs.py::test_an_identity_cannot_be_rewritten_through_its_document`, as the message says.
  2. `_constructed` building no store: red, 4 failed. These were the gate and the three new `inputs` tests.
  3. The draft never committed (`store.commit` deleted): red, 1 failed (the gate).
  4. `Checkpoint.world` dropping the fuel: red, 1 failed (the gate).
  5. `FuelStore.restored` resetting the version: red, 2 failed.
- **My own mutations (7):**
  - O1 `checkpoint.take` omitting the fuel: red, 3 failed.
  - O2 `World.fuel` returning None: red, 3 failed.
  - O3 `restored` changing the limits: **green** (Eo2).
  - O4 `restored` reversing the components: red, 1 failed.
  - O5 `snapshot` reporting version 0: red, 2 failed.
  - O6 `from_scene` dropping the catalogue: **green** (Eo3).
  - O7 `FuelStore.of` taking limits other than the catalogue's: red, 2 failed.
- **Gate rows:** `lint_gates.check_gates` over `src`, `scripts` and `tests` returns `[]`. Deleting each of the four
  new fuel.py rows (`FuelSnapshot`, `FuelStore.of`, `FuelStore.restored`, `FuelStore.snapshot`) one at a time gives
  exactly one problem each ("is an entry point with no row"), so every row is needed. There are 30 `fuel.py` rows in
  total.
- **The probe for Eo1:** I ran three restores with documents and a tampered `fuel`; all three were adopted.
- **The red gate's flip:** `test_a_world_with_fuel_runs_with_its_fuel_in_the_store` is no longer xfail, and it
  passes. Its assertions hold the store's object, its region id, the density width, the version across checkpoint,
  step and restore, and that the tables are shared (Wd6).
- **Not run:** the full suite, the 0.05 m tier, `prepush.sh`, and anything that needs `git ls-files` (the export has
  no git).

## Not findings

- The `after.tables is taken.tables` identity assertion asks for more than the behaviour needs, since a copy would be
  just as correct. It is deliberate, though: it pins the "shared, read-only" claim in the docstring.
- The order of `_constructed`'s commit, after the build's window: when the build refuses, the store is a local and is
  dropped, so nothing outside can see it. A mutation that commits before the build is the same as proof 3 (no
  inserts), and that one is red.
- `check_ambient` now runs on every `from_documents` build because a catalogue is always passed, but `inputs.build`
  already ran it, so behaviour is unchanged.
- The named gap (no member digest covers the fuel, so replay's tick digests don't see it) is stated in the commit, in
  `Checkpoint`'s comment and in the checklist, and the owner's ruling (c) bounds it. Eo1 is only about the part that the
  named closing test would leave open.
