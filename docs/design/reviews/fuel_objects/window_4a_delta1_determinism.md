# Step 6.0b PR (4a), the composed window: delta round 1, Determinism and replay lens

Reviewed: `FOLD_DIFF.diff` (the fold-only diff), in my own export (`<export>`), against my round-1 report. I never
read or searched the sealed set or `spikes/specgen1b`.

## Verdict

The fold adds no BLOCKER and no SHOULD-FIX in this lens. `FuelStore` now runs on `WindowOwner`'s lifecycle. The
version still bumps only when the draft's tables differ by identity. A raising window installs nothing. A restored
store starts closed with no draft. Every digest golden, replay suite and checkpoint suite passes unchanged.
Three mutations of the new code each turned a test red. My round-1 simulation-level probe, rewritten against the
folded code, passes. One new NIT: a citation in the checklist row that carries D1 points to a report that is not in
the tree.

## Round-1 findings: status read from the tree

| Finding | Status | Evidence in the tree |
|---|---|---|
| D1 (NIT): no simulation-level rollback-then-retry test with a drafted fuel change | **deferred**. Reason: 4a ships no fuel writer, so only a monkeypatch could reach the path. Trigger: PR (4b), `imagine` as the window's first writer. | `docs/plans/checklists.md`, the new row "PR (4b), the world window's first writer (4a's round 1)". It names D1's contract: the store, its version and the digests match an uninterrupted run's. It also carries my asynchronous-interrupt note as a decision for 4b. One defect in how it cites the evidence: see DD1 below. |
| D2 (NIT): the nested-world-window test no longer reaches the grid's one-owner check | **fixed** | New test `tests/test_ownership.py::test_the_grid_refuses_a_second_holding_while_one_is_held` opens `grid.holding()` inside `grid.holding()`. The world-level test has a comment saying the fuel store's refusal comes first. **Proven:** I dropped `or self._held` from `WindowOwner._refuse_a_second_owner`. The new test went red, together with `test_the_grid_window_and_the_sources_window_share_one_owner` (2 failed, 199 passed). I then restored the file and confirmed it byte for byte with `cmp`. |

## The fold, checked against this lens

1. **Does the version bump only on a real change?** Yes. `FuelStore._prepare_commit` returns a no-op when
   `self._open_draft().tables is self._tables`. Otherwise it returns an install of `(tables, version + 1)`, where
   `version` was read at prepare time under the one owner. The only other thing the install step runs is an
   assignment, so the commit cannot half-apply. This is the same identity test as before the fold, so a tick that
   changes no fuel still leaves member 10 cached. `test_ticks_that_leave_the_store_rehash_none_of_member_10_...`
   passes.
2. **Rollback.** `WindowOwner.writing` calls `_prepare_commit` only after the body returns. It calls the install only
   in `else:`. `FuelStore._roll_back` is a no-op, which is correct because nothing is installed before the commit. A
   nested `drafting` is refused in `_refuse_a_second_owner` *before* `_open_window`, so the outer window's `_draft`
   is not replaced. A refused second window therefore cannot swap the draft the outer window commits. The pre-fold
   code had the same property through its own `_open` check.
3. **Closing the draft** (`FuelDraft.close`, the `_closed` check in `append`). `_close_window` runs in `finally`, so
   the draft closes on commit and on rollback alike. A draft kept after its window can no longer grow tables that
   reach no store. This tightens the contract and moves no byte: no shipped path appended after close.
4. **Restore and replay.** `FuelStore.restored` goes through `__init__`, which calls `WindowOwner.__init__`
   (`_open = _held = False`) and sets `_draft = None`. A checkpoint is still taken only at rest. `checkpoint.take`
   checks `grid.is_writing` only, but no path that can reach `Simulation.checkpoint` holds the fuel window open
   without the grid's or the world's window. The world opens the fuel window immediately before the grid's or the
   holding. Construction holds it while no `Simulation` exists yet.
5. **Hidden nondeterminism.** None added. There is no iteration over a set or a dict, no `hash()`, no clock and no
   randomness. `_referenced` in the test scan walks the AST in a fixed order. `_same_store` in the tests compares by
   identity, which is exact here: before the fold, `==` passed only because tuple comparison short-circuits on
   identity.
6. **Asynchronous interrupts.** The gap between the grid's commit and the fuel's commit has the same shape as before
   the fold: generator resume, prepare, install. A `KeyboardInterrupt` landing in that gap still leaves the cells
   committed and the fuel not. The checklist now carries this to 4b as a decision.

## New findings

### DD1: NIT. `docs/plans/checklists.md` row "PR (4b), the world window's first writer", and O301's `Source:`

**Defect.** The row cites the evidence that D1's deferral depends on as "its reader's probe,
`reports/round1_determinism.md`, is a verified candidate". That file is not in the tree. `find docs -path '*reports*'`
finds nothing. `docs/design/reviews/fuel_objects/` holds no `window_4a_*` report either, though O301 cites
`reviews/fuel_objects/window_4a_*.md`. The two citations also disagree on where the round-1 reports live. I deleted
the round-1 probe's code from my export, as my round-1 report says. Today it exists only as prose in a scratchpad
report, which a reboot can wipe.

**Failure scenario.** 4b's session opens the checklist row to write the rollback-then-retry digest test. It follows
the citation, finds nothing, and writes a weaker test, for example a `World`-level one that never calls
`StateDigest.rest`. That test cannot catch a cache keyed on something other than the committed version. O301 is
immutable once merged, so a `Source:` glob that matches no committed file cannot be repaired except by a new record.

**Suggested fix (unverified as a doc edit).** Commit the round's reports into `docs/design/reviews/fuel_objects/`
under names that match O301's `window_4a_*.md` glob before hand-off, as the earlier rounds were committed (for
example `raw4_determinism.md`). Then point the checklist row at the committed determinism report. To make the
candidate durable, this report carries the probe (below and in `<export>/PROBE_test_probe_window.py`).

No other new defects.

## What ran

All runs were in `<export>`, with the venv named in the brief, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1` and
`-p no:cacheprovider`.

- **Import proof.** `simcore.__file__` was `<export>/src/simcore/__init__.py`.
- **Related suites.** `tests/test_determinism.py tests/test_replay.py tests/test_checkpoint.py
  tests/test_tick_digest.py tests/test_fuel_objects.py tests/test_scene_fuel.py tests/test_scene_v1.py
  tests/test_constructors.py tests/test_ownership.py` with `-n 4`: 664 passed, 2 xfailed (strict red gates that were
  already there), 0 skipped, 17.9 s. Round 1 ran the same files: 657 passed and 2 xfailed. The +7 are the fold's new
  tests.
- **Probe, rewritten for the folded code** (`<export>/PROBE_test_probe_window.py`). It monkeypatches
  `FuelStore.drafting` to append a rod on chosen ticks, on six sticks at 0.2 m on T3. Its three tests passed:
  - `no_fuel_writer`: 12 ticks, and the version stays at 1.
  - `rollback_then_retry`: a rod is drafted at tick 5 and `apply_batch` raises. Afterwards the store's tables are the
    same object as before, the version is unchanged, and `_state_members()` is unchanged. Ticks 5 to 12 are then
    retried, and the 12 digests are byte-equal to an uninterrupted run's.
  - `committed_fuel_checkpoint_restore`: rods are committed at ticks 5 and 10. One run is checkpointed at tick 9 and
    restored. Its digests for ticks 1 to 12 equal the live run's. They differ from a fuel-free run from tick 5 on.
    Both runs end at version 3 with 8 objects.
- **Mutations**, each restored afterwards and checked with `cmp`. The suite for each was the probe plus
  `test_fuel_objects`, `test_determinism`, `test_replay`, `test_checkpoint`, `test_tick_digest` and
  `test_scene_fuel`.
  - **M1, the version bumps on every window** (the identity short-circuit removed): 9 failed. Among them were both
    golden tick-digest tests, `test_ticks_that_leave_the_store_rehash_none_of_member_10_and_a_restore_steps_on_bit_for_bit`
    and the probe's `no_fuel_writer`.
  - **M2, a rollback installs the draft** (`_roll_back` runs `_prepare_commit()()`): 6 failed. Among them were
    `test_a_world_window_that_raises_commits_no_fuel`, `test_the_fuel_commits_only_after_the_cells_have`,
    `test_a_refused_entry_leaves_the_store_unchanged` and the probe's `rollback_then_retry`.
  - **M3, the `_closed` check removed from `FuelDraft.append`**: 3 failed, all three of the new close tests.
  - **M4, `or self._held` removed from the one-owner check**: 2 failed (see D2).

## The probe, for 4b

This is verified on this tree. 4b should replace `_plant` with a real `imagine` record.

```python
def _plant(monkeypatch, sim, ticks, ys):
    real, it = FuelStore.drafting, iter(ys)
    @contextmanager
    def planted(self):
        with real(self) as draft:
            if sim.tick in ticks:
                draft.append(draft.admit(_new(_rod_at(next(it)))), region_id=9, token=topology._TOPOLOGY)
            yield draft
    monkeypatch.setattr(FuelStore, "drafting", planted)

def test_rollback_then_retry(monkeypatch):
    ref = fuelled_sim(SIX_STICKS); ref_d = [ref.step([]).digest for _ in range(12)]
    sim = fuelled_sim(SIX_STICKS); d = [sim.step([]).digest for _ in range(4)]
    _plant(monkeypatch, sim, {5}, [0.3])
    before_fuel, before_m = sim._world.fuel, sim._state_members()
    monkeypatch.setattr(simmod, "apply_batch", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom")))
    with pytest.raises(RuntimeError):
        sim.step([])
    assert sim._world.fuel.tables is before_fuel.tables and sim._world.fuel.version == before_fuel.version
    assert sim._state_members() == before_m
    monkeypatch.undo()
    d += [sim.step([]).digest for _ in range(8)]
    assert d == ref_d
```

## Counts

New: BLOCKER 0, SHOULD-FIX 0, NIT 1 (DD1). Round 1: D1 deferred (trigger PR (4b)), D2 fixed.
