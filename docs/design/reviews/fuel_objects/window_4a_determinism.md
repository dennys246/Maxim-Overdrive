# Step 6.0b PR (4a), the composed window: round 1, Determinism and replay lens

Reviewed: `w4a_full1.patch` against base 4fe800e3, in my own export (`<export>`), with the patch applied. The sealed
set was never read or searched.

## Verdict

I found no BLOCKER and no SHOULD-FIX in this lens. The new window cannot change the version, the digest or any tick's
bytes on a run that has no fuel writer. A rolled-back tick leaves the store, its version and the state digest exactly
as they were. Restore round-trips, and a restored store's window behaves like a fresh one's. Two NITs follow, both
about tests.

## What I checked, and how

1. **Runs with no fuel writer.** `FuelStore.drafting` bumps the version only when `draft.tables is not self._tables`.
   `FuelDraft.append` is the only thing that replaces `_tables`, and it always adds rows. In this PR nothing appends
   to the draft that `World.writing` opens: it throws the draft away (`with self._fuel.drafting():`). So every tick
   keeps the version, and `StateDigest._fuel` (`_held.refresh(name, fuel.version, …)`) rehashes nothing and counts no
   bytes. Construction still opens exactly one window around the whole scene build, just as the old draft/commit did,
   so a fuelled scene is still at version 1 and a scene with no fuel at 0. The existing goldens confirm this: the
   replay, checkpoint and tick-digest suites pass unchanged (results below).
2. **Rollback.** `drafting` commits after the `try/finally`, so when the body raises, the exception propagates past
   the commit and `_open` is reset. `World.writing` now holds the fuel window around the grid's. A raise in the body,
   or while the grid freezes its copies, therefore reaches `drafting` before its commit, and the sources commit after
   both. After a rollback, `Simulation.step`'s `except BaseException` calls `self._digest.rest(..., fuel=world.fuel)`,
   and the version has not moved.
3. **Restore.** `FuelStore.restored` goes through `__init__`, which sets `_open = False`. A checkpoint is taken only
   between ticks (`Simulation.checkpoint`), so no snapshot can capture an open window. Two stores restored from one
   snapshot share read-only `Tables` but each has its own `_open` and its own identity-based change test.
4. **Order and hash dependence.** The change adds no iteration over sets or dicts, no `hash()`, no clock and no
   randomness. The draft is built from `self._tables` when the window opens, and nothing changes the tables between
   then and the commit.
5. **Simulation-level probe (verified, written and then removed from my export).** This PR has no shipped fuel
   writer. So I monkeypatched `FuelStore.drafting` to append a rod to the draft whenever the window opens on a chosen
   tick. The world was six sticks from `fuelled_documents(SIX_STICKS)` at 0.2 m on T3, where ticks 1, 5 and 10 open a
   window. Three tests:
   - `no_fuel_writer`: 12 ticks, and the version stays at 1. Passed.
   - `rollback_then_retry`: at tick 5 the draft gets a rod, then `simcore.core.simulation.apply_batch` is patched to
     raise inside the window. Afterwards `world.fuel` equals the snapshot from before the tick, and
     `_state_members()` equal their values from before. The patch is then undone and ticks 5 to 12 are retried. Each
     tick's digest is byte-equal to an uninterrupted run's. Passed.
   - `committed_fuel_checkpoint_restore`: two runs each commit a rod at tick 5. Their digests are equal, they differ
     from a run with no rod, and the version is 2. One run is checkpointed at tick 9 and restored with
     `Simulation.restore(…, tables={})`. Both runs then commit another rod at tick 10. The digests of ticks 9 to 12
     are byte-equal between the restored and the live run, and both end at version 3 with 8 objects. Passed.
   - **Mutation to show the probe can fail:** I moved the commit into the `finally` block, so a window that raises
     still commits. My rollback probe went red, and so did `test_a_window_that_raises_changes_nothing_and_an_unchanged_one_keeps_the_version`,
     `test_a_world_window_that_raises_commits_no_fuel` and `test_the_fuel_commits_only_after_the_cells_have`
     (4 failed, 79 passed). I then restored the original file.

## Findings

### D1: NIT. `tests/test_fuel_objects.py::test_a_world_window_that_raises_commits_no_fuel` (and its siblings)

**Defect.** The new rollback tests work at the `World` level only. No test drives a `Simulation.step` that rolls back
while its fuel draft holds a change. That path is the one the determinism contract depends on: `step`'s rollback
handler calls `StateDigest.rest`, and the digest cache is keyed by version.

**Failure scenario.** Suppose a later change makes the digest's fuel refresh or `rest` depend on anything besides the
committed version, or moves the fuel commit out of `World.writing`'s nesting inside `_run`. A tick that rolls back
after PR (4b)'s `imagine` appended fuel could then leave `_state_members()` out of step with the state. A retry would
produce other digests than an uninterrupted run. No test in this PR would turn red, because no shipped path reaches a
drafted change yet.

**Severity and trigger.** It is a NIT here because 4a ships no writer. The trigger is PR (4b), which hands the draft to
`imagine`: 4b should add a simulation-level rollback-then-retry digest test.

**Suggested fix (verified).** My `rollback_then_retry` probe above passed on this tree and went red under the
commit-in-`finally` mutation. Once 4b has a real `imagine` record, that record replaces the monkeypatch.

### D2: NIT. `tests/test_ownership.py::test_the_world_window_has_one_owner_at_a_time_too`

**Defect.** The nested `w.writing(cells=False)` in this test is now refused by the fuel store's `_open` flag, not by
the grid. I checked this: the raised message is "the fuel store's window is already open: it has one owner at a
time". The test's `match="one owner at a time"` accepts either message. So the test no longer exercises the grid's
ownership check for a nested *world* window. It would stay green if `CellStore.holding`'s owner check were removed.
`test_the_grid_window_and_the_sources_window_share_one_owner` still covers `grid.writing` nested in a world window, and
`_ignite_inside_a_failing_grid_window` covers `holding` inside `constructing`.

**Failure scenario.** A later refactor drops or weakens the grid's one-owner check on `holding()`. This test keeps
passing on the fuel store's guard, so it can no longer fail for the reason its name gives. (This is mostly an Executor
concern; I include it because the world's one-owner rule is what makes a tick's rollback total.)

**Suggested fix (unverified).** Match the grid's message, or assert that the refusal comes from the grid, for
example by opening `w.grid.holding()` nested inside `w.writing(...)`.

## Checked and not a finding

- An asynchronous `BaseException` such as `KeyboardInterrupt` landing between the grid's commit and the fuel commit
  would leave the cells committed and the fuel not. The sources already have this exposure after the grid, so this
  PR does not create the class, and `step` re-rests the digest to the real state. Once 4b lets a tick write both
  cells and fuel, a half-applied tick could name a region whose rows never landed. That is worth one line in 4b's
  checklist, not a finding here.
- `World.writing` builds a `FuelDraft` on every tick that runs. It touches no `Work` counter and no digest byte count,
  so the work reports and tick digests are unchanged.

## What ran (in `<export>`, with the venv named in the brief, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`)

- Import proof: `simcore.__file__` resolved to `<export>/src/simcore/__init__.py`.
- `tests/test_determinism.py tests/test_replay.py tests/test_checkpoint.py tests/test_tick_digest.py tests/test_fuel_objects.py`
  with `-n 4`: 317 passed, 0 skipped, in 19.4 s.
- `tests/test_scene_fuel.py tests/test_scene_v1.py tests/test_constructors.py tests/test_ownership.py` with `-n 4`:
  340 passed, 2 xfailed (strict red gates that were already there), 0 skipped.
- The probe `tests/probe_d/test_probe_window.py`: 3 passed. Under the commit-in-`finally` mutation: 4 failed, 79
  passed. I restored the file afterwards and deleted the probe from the export.

## Counts

BLOCKER 0, SHOULD-FIX 0, NIT 2.
