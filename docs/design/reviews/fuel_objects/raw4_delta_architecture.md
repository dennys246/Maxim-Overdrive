# Architecture, delta round on cc2f1d54: the raw-4 fold

Reader: Architecture lens (A). Copy: `<scratchpad>/delta_raw4/architecture` (export of cc2f1d54). Interpreter:
`<venv>/bin/python`, `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1`; `simcore.__file__` confirmed inside the copy.
All test runs were single files, serial, with no `-n`. Probes are in `<scratchpad>/delta_raw4/architecture-scratch/`.
**I made three plants in `simulation.py`, and all three are restored (`cmp` against the saved original).**

## Statuses

- **Ar1: fixed.**
  - *Place.* The bit is the trailer of member 5 (`records`). That member is the one rehashed every tick and the one
    `PER_TICK` keeps out of a checkpoint. A run decision is a per-tick fact, not state, so this is the right member.
    It also costs a constant 8 bytes a tick (`RAN_BYTES`, which the quiet-tick byte test now counts).
  - *Stated once.* sim_core §9 item 5 says "trailer: ran (§4), 1 or 0". It points at §4 and doesn't restate the
    causes. `Simulation.step` passes `ran=runs`, and `runs` is `bool(batch) or physics or self._ticking or
    self._store_due() or self._busy(tick)`. That is §4's four causes plus its "a per-tick law with no store runs every
    tick", so code and design agree.
  - *The test gates it.* `test_replay_names_the_first_tick_the_recording_left_quiet_when_its_run_rule_differs`
    passes on the tree (it plants cause (3) through `_store_due`). I then planted the bit away
    (`_tick_digest(..., ran=True)` in `step`) and it went red with `assert None == 32`. Restored.
  - *Construction seed.* `_adopt`'s `ran=True` is a seed of a member that is never combined, as its comment says.
    I checked whether `rest` could replace it. It can't: with `rest` both tick-1 goldens move, because seeding
    `records` at adoption fixes its place in member order. So the `update` call is load-bearing and the comment is
    accurate. Plant restored.
  - *The gap is closed.* The gap file is deleted. `lint_records.generated`, run over the copy's `docs/**/*.md`
    (595 records), reports no stale generated file, so `docs/known_gaps.md` is its regeneration. No text outside
    `reviews/` still cites the gap's slug or a "quiet tick" drift (grep of `docs`, `src`, `tests`, `scripts`).
    O282's decision record names no gap, so nothing in it went stale.
- **Ar2 (= Tr1): fixed.** I ran `bypass2.py` against the fold. Results:
  - Assigning `draft.tables` is refused: `AttributeError`, no setter.
  - `object.__setattr__(draft, "tables", …)` is refused: `AttributeError`. The property is a data descriptor.
  - `draft.__dict__["tables"] = …` and then `commit` changes nothing (0 objects, version 0). The property shadows the
    instance dict.
  - A hand-built `FuelDraft(...)` committed after `store.draft()` is refused: `TypeError`, "handed out last".
  - So are a superseded draft, a `copy.copy` of the issued draft, and a second commit of the same draft.
  - Two routes still get through, and both write private names: `object.__setattr__(d, "_tables", …)` and assigning
    `store._issued`. Ruff's `SLF001` is selected for `src` and `scripts` (`pyproject.toml`), so neither can be written
    in shipped code except through a string `setattr`. Every private in the project has that same residual, so I
    raise no finding.
  - Shipped callers are unaffected. `draft()` and `commit()` have exactly one shipped caller pair
    (`world_of_inputs.constructed`, adjacent lines), and `Checkpoint.world` builds a fresh store through
    `FuelStore.restored`, so no store is shared across two simulations' drafts.
  - Both new tests pass, along with all of `tests/test_fuel_objects.py` and `tests/test_inputs.py` (161 passed). The
    gate row `FuelDraft.tables` was added.
- **Ar3: fixed.** fire_solid §5.4 now says "as `sim_core.md` §9's member 10 says, its one owner". It keeps only two
  clarifications, and neither restates §9's list:
  - `contact` stays out (derived). §9 says "as declared", and the registry declares it.
  - The skins' nodes are fuel-table columns.

  §9 dropped its back-link, so neither section lists the other's contents. `tick_digest.py`'s member-10 header now
  cites §9. A grep for `member 10` and `fuel_store` over `docs/design/*.md` finds no other list. The dropped phrase
  "empty or not" is still implied, because §9 lists member 10 unconditionally and O290 gives every world a store, so
  no rule was lost.
- **Ar4: deferral accepted.** Trigger: the next part's type check, or the size lint, at which point the checks move
  to `Checkpoint.check`. `simulation.py` is now 494/500 lines (486 before the fold), so the next check will almost
  certainly trip the hard lint, and the trigger enforces itself. The two idioms are also still mixed (`isinstance` for
  bodies, `type(...) is` for fuel), and they belong in the same move.
- **Ar5: deferral accepted, with Ax1 below.** The trigger (PR (4)'s ownership scan) is the right moment. But the PR
  (4) checklist row doesn't carry it, so the deferral currently lives only in the fold note.
- **`Simulation.restore`'s new type checks: sound.** They are two `type(...) is` checks, with no `getattr` in the
  core, and `test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism` passes. I removed the `Tables`
  check as a plant, and all four `test_a_restore_refuses_a_fuel_snapshot_whose_tables_are_not_tables` cases went red
  with `AttributeError` on `.nodes`. Restored. The new gate row (`Simulation.restore`, "no input", step 9's loader as
  the trigger) is consistent with Tr5.
- **Word counts.**
  - sim_core.md is 3,737 words before the fold and 3,737 after. I counted with `wc -w` on the parent, rebuilt by
    reverse-applying the fold's hunks.
  - fire_solid.md went from 5,903 to 5,901. The scratchpad's `fs_origin_main.md` also counts 5,903, so it is below
    main.
  - I did not verify "3,737, same as main" for sim_core: I had no main export and may not run git against the
    repository.
  - The three cuts in sim_core were "its own" → "a", the §12 rewording, and the dropped back-link. None of them
    drops a rule: §12 still says the commit names each break.

## New findings

### Ax1, NIT: Ar5's trigger is in the fold note but not on the PR (4) checklist row that it names
`docs/plans/checklists.md` (the "PR (4), the composed window" bullet), `src/simcore/core/world_of_inputs.py` (module
docstring)

The fold note defers Ar5 to "PR (4)'s ownership scan, which already lists `FuelStore.commit`'s callers.
`constructed` and `check_documents` join it there". The checklist bullet at about line 437 names only
`FuelStore.commit`'s callers.
Failure scenario: PR (4)'s author works from the checklist, writes the scan for `FuelStore.commit` alone, and the
claim in `world_of_inputs`'s docstring ("`Simulation` calls both; nothing else does") stays unchecked past its
trigger. Nobody notices, because the deferral lives only in a review document.
Fix (unverified): add ", and `world_of_inputs.constructed` and `check_documents`' callers (review Ar5)" to that bullet.

0 BLOCKER, 0 SHOULD-FIX, 1 NIT
