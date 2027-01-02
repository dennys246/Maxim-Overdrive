# Executor, delta round on 2a46e74a

Copy: `<scratchpad>/review_own_d1/executor`, run with `<venv>/bin/python`, `PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider`; `simcore.__file__` resolved inside the copy. Mutation harness:
`<scratchpad>/review_own_d1/executor_work/run.sh` (one exact-match replacement through `mut.py`, the named tests run,
the file copied back from `tree/` and `diff -q` checked). After all runs, `diff -r` of `src`, `tests` and `scripts`
against `tree/` is clean.

## Statuses

| id | status | evidence |
|---|---|---|
| Eo1 | fixed in part; the rest deferred | `src/simcore/core/simulation.py::_check_documents` now calls `_fuel_fits`, which refuses `content_mismatch` unless the checkpoint's fuel is present, its `limits == catalogue.limits` and its `components == component_order(catalogue.chemistry)`. `tests/test_inputs.py::test_a_restore_refuses_a_fuel_store_its_documents_do_not_build` covers all three of my original probes except the version (`[no store]`, `[limits]`, `[components]`), and each case goes red on its own mutation (below). The forged **version** is still adopted. It is deferred to the raw-4 digest commit, which is recorded in `docs/plans/checklists.md` (the digest-commit item: "adopts its tables and version unchecked … tests: a restore with one fuel column changed, or its version, is refused"). The reason is that documents hold no version to compare against. The trigger is the digest commit after O275. I accept the deferral. |
| Eo2 | fixed | `tests/test_fuel_objects.py::test_a_snapshot_keeps_the_store_it_was_taken_from_and_restores_it_at_its_version`: `assert back.snapshot().limits is taken.limits`. My original O3 mutation (`restored` passing `replace(s.limits, max_objects=1)`) is now red, with 2 failed. |
| Eo3 | fixed | `Simulation.from_scene` no longer takes `catalogue` and passes `catalogue=None` to `_constructed`. Grep finds no `from_scene(..., catalogue=` in `src`, `scripts` or `tests`. The docstring's TypeError claim is held by `scene.build` (`tests/test_scene_fuel.py:293,295`). |
| Eo4 | fixed | `tests/test_inputs.py::test_a_world_built_twice_holds_the_same_fuel_tables` compares `(shape, dtype, tobytes())` and builds `SIX_STICKS` (720 orders). Because of the six sticks, ordering mutations now reach it (P4 and P5 below). |

## Findings

None. I made 13 mutations on the fold's changed lines and the commit's claims. Every valid one went red, and every
claim I checked held (see below).

## What I checked

- **Baseline:** `test_fuel_objects`, `test_inputs`, `test_checkpoint` and `test_scene_fuel` gave 193 passed and
  2 xfailed. With `test_replay` and `test_simulation` added, 291 passed and 2 xfailed. `test_lint_gates` together
  with all of `test_determinism` gave 159 passed. mypy (strict config) on the 6 changed Python files: no issues. ruff on
  `src/simcore/core` and the 4 changed test files: clean.
- **The commit's mutation proofs: all 6 reproduced red.**
  - P1, `World.fuel` returning the live store: red, 4 failed. Among them is the reader test
    `test_a_reader_of_a_worlds_fuel_holds_a_value_and_cannot_change_the_worlds_store`. The other three fail because
    `Checkpoint.take` now stores what `World.fuel` returns.
  - P2, `_check_documents` without the fuel check: red. All 3 forged-restore cases failed, as the message says.
  - P3, `FuelStore.restored` with `max_objects=1`: red, 2 failed. The snapshot test is one of them. The other is the
    reader test, whose `FuelStore.restored(seen)` then refuses its insert.
  - P4, `requests` returning `random.sample(out, len(out))`: built-twice red in 3 of 3 runs, on an assertion
    (`AssertionError: objects`), not an exception.
  - P5, `requests` returning `sorted(out, key=id)`: built-twice red in 3 of 3 runs.
  - P6, `requests` ordered through a list of a set of region names: the hash-seed test's `[fuel-0.2]` case was red at
    `PYTHONHASHSEED=0`, while built-twice in the same run stayed green, which is right because one process holds one
    seed. I reproduced the count claim too: planted, seeds 0–11 gave 12 distinct `seeded("fuel", 0.2)` digests;
    unplanted, seeds 0–3 gave 1.
- **My own mutations (7). Six were valid and all six went red; one is discounted.**
  - M1, `_fuel_fits` without the limits comparison: red, 1 failed (`[limits]`).
  - M2, without the components comparison: red, 1 failed (`[components]`).
  - M3, `fuel is None or …`, so a missing store passes: red, 1 failed (`[no store]`).
  - M4, limits compared with `is`, which refuses every honest restore: red, 4 failed. Three are in `test_replay`
    (`bar_4 … from_a_checkpoint`, `restored_state_that_differs`, `inherits_its_runs_documents`) and one is the
    `test_inputs` gate. So the check can't over-refuse an honest restore without a test noticing.
  - M5, `if True:`, which always refuses: red, with the same 4 failures.
  - M6, `World.fuel` reporting version 1 always: red, 1 failed (`test_a_world_whose_scene_has_no_fuel_holds_an_empty_store`).
  - M7, `World.fuel` handing out a copied-table snapshot: discounted. My spelling of the `Tables` constructor was
    probably wrong, so the 7 failures may be construction errors rather than proofs.
- **Docs:** the checklist's digest-commit item and its new PR (4) item name what the fold leaves open: the
  version and tables are adopted unchecked, and `World._fuel` can be reached with no scan on `FuelStore.commit`.
  `world.py`'s docstring no longer claims that `test_ownership` holds the fuel. Both match the code.
- **Not run:** the full suite, the 0.05 m tier, `prepush.sh`, and anything that needs `git ls-files`. I did not check
  sim_core's 3,752-word count, which is the Architecture lens's job.

## Not findings

- `differ = differ or ["fuel store"]`: if the identity differs too, the refusal names only the identity. The restore is
  still refused with the same code, so the masking only changes the message. It is the existing pattern for materials
  and limits.
- The hash-seed test reads the checkpoint's fuel, not tick digests, because no tick digest covers fuel until raw-4.
  `fuel_digest`'s docstring and the checklist say so, and the plant proves that the fuel case can fail.
- The reader test's `now.tables is seen.tables` pins the sharing of read-only tables, which the snapshot's docstring
  claims. It is stricter than the behaviour needs, but deliberate.
- `from_scene` with fuel entries has no test of its own: it passes `catalogue=None` straight to `scene.build`, whose
  TypeError is tested.
