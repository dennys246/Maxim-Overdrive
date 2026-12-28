# Architecture, delta round on 2a46e74a

Lens: Architecture (`docs/code_review.md` row). Diff `c5905641..2a46e74a` (`<scratchpad>/review_own_d1/diff.patch`),
read and run in `<scratchpad>/review_own_d1/architecture` with `<venv>/bin/python`; `simcore.__file__` confirmed
inside the copy.

## Statuses

| Id | Status | Evidence |
|---|---|---|
| Ao1 | fixed | `src/simcore/core/world.py::World.fuel` returns `self._fuel.snapshot()` (a `FuelSnapshot`, whose `Tables` columns are `MappingProxyType` over read-only arrays, `fuel_rows.py::frozen_columns`), so the host plant of the round (`world.fuel.draft()` ... `commit`) no longer has a store to call. The PR (4) checklist line asked for is at `docs/plans/checklists.md:371–373` ("the world-level window ... takes the fuel store, with a rollback across both stores, and an ownership scan holds `FuelStore.commit`'s callers to it"). The module docstring no longer claims `test_ownership.py` holds the fuel ("holds that for them", the cells and sources). Guard proved: with `World.fuel` returning the live store, 4 tests go red (`test_fuel_objects.py` reader test, `test_inputs.py` fuel run and two forged-restore cases); restored. The stated limit is imprecise (Ad1). |
| Ao2 | deferred (owner, O290) | `docs/design/decisions/fire_model/O290-world-hands-readers-a-fuel-snapshot.md` ("Deferred (Ao2)"), reason: no observable split before fuel digest members exist; trigger: the digest commit, recorded at `docs/plans/checklists.md:366–368` ("The fuel catalogue becomes required (`from_scene`, `World`) ... (Ao2, O290)"). The `None` branches remain (`world.py::World.__init__`, `checkpoint.py::take`/`Checkpoint.world`, `simulation.py::_constructed`), as the deferral says. |
| Ao3 | fixed | `src/simcore/core/simulation.py::Simulation.from_scene` has no `catalogue` parameter; it calls `_constructed(..., catalogue=None)`, and its docstring says a scene with fuel raises and `from_documents` builds the store. |
| Ao4 | fixed | `docs/design/sim_core.md` §2, `World` row: "`topology_version`, fuel (`fire_solid.md` §1.1)": a link, not a restatement. |

## Findings

### Ad1 NIT: the named limit names a path the lint already closes and misses the one that is open
`src/simcore/core/world.py` (module docstring), `docs/plans/checklists.md:372–373`, O290 ("The limit").

All three say core code "can still reach `World._fuel`/the private store". Ruff's `SLF001` is selected for `src/`
(`pyproject.toml` line 86; only `tests/**` waive it). Planted `world._fuel.commit(world._fuel.draft())` in
`src/simcore/core/applier.py`: ruff reports two `SLF001` errors, so the gate is red on it; only a method of `World`
itself, or a `noqa`, gets through. The path no check sees is a different one: core code that builds a `FuelStore`,
hands it to `World(grid, limits=..., fuel=store)` and keeps the reference, then commits later. Planted
`w = World(grid, limits=limits, fuel=store); store.commit(store.draft())` in `applier.py`: `ruff --select SLF001`
passes, and nothing in `test_ownership.py` names `commit`. `_constructed` and `Checkpoint.world` already have this
shape (both legitimately commit or restore before the hand-off).
Failure scenario: PR (4)'s author, reading the limit as "`_fuel` access", writes a scan for `World._fuel` (already
held by ruff) and leaves an aliased store committed after `World.writing` closes, the Ao1 rollback scenario again.
The checklist's planned guard ("an ownership scan holds `FuelStore.commit`'s callers to it") does cover the real path,
so the harm is to the record's accuracy, not to the plan.
Fix (unverified): in `world.py`'s docstring and the checklist line, state the limit as "code that hands `World` a
store keeps its reference, and no scan sees a `FuelStore.commit` outside construction; `World._fuel` itself is held
by ruff's SLF001". O290's wording is the record of the ruling; the author can note the correction in the fold
report rather than rewrite the ruling's text.

### Ad2 NIT: `_fuel_fits` restates what store a catalogue builds, which A7 gave one holder
`src/simcore/core/simulation.py::_fuel_fits`, `src/simcore/core/fuel.py::FuelStore.of`.

`FuelStore.of`'s docstring: "the catalogue is the one holder of both (review A7)", deriving
`components = component_order(catalogue.chemistry)` and `limits=catalogue.limits`. `_fuel_fits` derives the same two
values again. Failure scenario: a later change to how `of` derives the store's shape (components with a variant's
extra column, limits clamped by a scene) makes restore compare against a store no catalogue builds. In the loud
direction the positive restore test (`tests/test_inputs.py:276`) goes red; in the quiet direction (`of` gains a
field `_fuel_fits` doesn't compare) a checkpoint whose store differs in it passes.
Fix (unverified): compare against `FuelStore.of(catalogue).snapshot()`'s `limits` and `components`, so the
expectation comes from the one builder.

### Ad3 NIT: the checkpoint's `fuel` comment is stale after the fold
`src/simcore/core/checkpoint.py::Checkpoint.fuel` (comment, lines 66–67): "no member digest covers it, so
`Simulation.restore` adopts it unchecked". Since this fold, restore given documents checks its presence, limits and
components (`_check_documents`); only its tables and version are adopted unchecked (as `checklists.md:364–365` now
says correctly). Failure scenario: a reader of the checkpoint concludes the shape check doesn't exist and adds a
second one, or the digest commit's author removes the wrong caveat. Fix (unverified): "adopts its tables and version
unchecked (restore with documents checks its shape)".

## What I checked
- The diff, 12 files; the commit message's Architecture claims (O290 carried out, the limit named in three places,
  Ao2 deferred with its trigger, sim_core held at 3,752 words).
- O290 as recorded: `World.fuel` returns a `FuelSnapshot` (a value: `Tables` frozen, columns `MappingProxyType` over
  read-only arrays); `_constructed` commits the draft (`store.commit(draft)`) before `World(grid, ..., fuel=store)`;
  `Checkpoint.take` reads `world.fuel` (the snapshot). The limit appears in `world.py`'s docstring, O290 ("The
  limit") and `checklists.md:371–373`.
- One owner: searched `src tests scripts docs` for `O290`, `World.fuel`, `World._fuel` outside `reviews/`: hits are
  O290, its generated index rows, `checklists.md` (360, 368, 371; pointers citing O290), `world.py` and the test.
  fire_solid and sim_core restate nothing of O290; sim_core's World row only links fire_solid §1.1. No restatement.
- sim_core word count: the hunk's removed lines and added lines are 75 words each (`str.split`, the count
  `scripts/records.py::words` uses); the file is 3,752 words. Not grown.
- The cut ", publishing frame 0" (of `Simulation(world)`): still said in §2 by the Frames row ("construction
  (frame 0)"), and in §3 ("Tick 0 is construction ... publishes the authored world"), which `Simulation(world)` adopts
  "at tick 0".
- Tests: `tests/test_fuel_objects.py tests/test_inputs.py tests/test_checkpoint.py tests/test_ownership.py`: 246
  passed.
- Plants, 3, each restored: `World.fuel` returning the live store (4 red); `world._fuel.commit(...)` in `applier.py`
  (ruff SLF001 red, 2 errors); an aliased store committed after `World(...)` in `applier.py` (ruff SLF001 green).
  Afterwards `diff -r` of `src`, `tests`, `scripts` against `<scratchpad>/review_own_d1/tree`: clean.
- Size: `simulation.py` is 485 lines of 500; noted, not a finding.

## Not findings
- `_check_documents` growing a fuel clause: the function's one job is "are these the run's documents"; the store's
  shape is part of what the documents build, so it belongs there. Its `differ or [...]` pattern names only the first
  kind of difference, as before.
- `Simulation.restore` without documents adopts any fuel shape: the same trust it gives materials and limits ("trusted
  until step 9", sim_core §2); not new.
- `tests/_fuel.py` now imports `tests._log`: test helpers only; no cycle (`_log` doesn't import `_fuel`).
- The checklist bullet's heading "Simulation owns the store" still names `Simulation`; its body says the world holds
  it. Loose name accepted in the last round; unchanged.
- `FuelSnapshot` shares its tables with the store: safe, since a commit replaces the store's `Tables` rather than
  mutating them, and the columns are read-only.
