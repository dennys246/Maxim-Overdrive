# 6.0b PR (4a), the composed window: delta round 1, Concurrency and lanes

Reader: Concurrency and lanes lens. Reviewed `FOLD_DIFF.diff` against the round-1 report, in my own export. The
interpreter imports the export's `simcore` (`simcore.__file__` =
`<export>/src/simcore/__init__.py`). The sealed set was not read, listed or searched. Every mutation was restored;
`diff -q` against the backups is clean.

Baseline: `test_fuel_objects.py`, `test_ownership.py`, `test_scene_fuel.py`, `test_scene_v1.py`, `test_checkpoint.py`
and `test_simulation.py` gave 465 passed and 2 xfailed (`-n 4`).

## Round-1 finding status (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| C1 (in-window readers read the committed store, not the draft) | **deferred** | Owner ruling O301, option (b) (`docs/design/decisions/fire_model/O301-…md`, amends O290). Reason: nothing inserts fuel mid-tick in 4a, so no shipped path could test a draft read. Trigger: PR (4b), when `imagine` first inserts fuel mid-tick. It is tracked in `docs/plans/checklists.md` under "Mid-tick fuel", which now cites 4a's C1/A2 and O301 and requires a real-path test (an `imagine` that inserts, then a read in the same tick, never a planted draft). |
| C2 (a draft outlives its window and accepts appends silently) | **fixed** | `FuelDraft.close` plus the `_closed` check in `FuelDraft.append` raise `WindowClosed`. `FuelStore._close_window` closes the draft on both commit and rollback. I proved the guard by mutation. M1, removing the `_closed` check, turned 3 tests red: `test_a_closed_draft_refuses_an_append_and_keeps_its_tables` and both `test_a_draft_takes_no_append_once_its_window_has_closed[committed/rolled-back]`. M2, removing the `.close()` in `_close_window`, turned both parametrized cases red. Window-less drafts stay a separate, explicit test helper (`tests/_fuel.py::draft_of`), and no store method takes a draft. |
| C3 (the one-owner check is single-thread only, and that is undocumented) | **fixed** | The `FuelStore` class docstring now says: "one owner at a time, on one thread, as the grid's". It doesn't point at where the lane is defined, which is acceptable. Nothing shipped opens the window off the loop thread (I re-checked: `drafting` is called only in `world.py` and `world_of_inputs.py`, and the ownership scan holds that). |
| C4 (the flag is cleared before the commit, and the commit is two statements) | **fixed** | The window's lifecycle is now `WindowOwner.writing`. The commit (`install`) runs in the `else:` before the `finally:` clears `_open`. `install` builds `(tables, version)` first and then stores both (`dis`: `SWAP`, `STORE_ATTR _tables`, `STORE_ATTR _version`). No eval-breaker point falls between the two stores, so no signal-raised exception can land there. The cross-store form of this gap (an interrupt between the grid's commit and the fuel's) is now tracked in the checklists row "PR (4b), the world window's first writer", which asks 4b to say whether it is accepted or closed. |

## What I checked in the fold, and what held

- **One window at a time, and re-entry** (probe script
  `<scratchpad>/w4a_d1/conc_probe.py`). Inside `drafting`, a nested `holding()`, `writing(writer=None)` or
  `drafting()` on the same store is refused with `WindowClosed`. The refusal comes from `_refuse_a_second_owner`,
  before `_open_window`, so the outer window's `_draft` is not overwritten (`s._draft is d` stays True), and the outer
  window still closes cleanly (`is_writing` False and `_draft` None afterwards). `drafting` inside `holding()` is also
  refused. `World.writing` inside `World.writing` is now refused by the fuel store first. The fold's new
  `test_the_grid_refuses_a_second_holding_while_one_is_held` keeps the grid's own `_held` refusal under direct test,
  so the fuel store's earlier refusal no longer masks it.
- **Commit and rollback order across the fuel and grid windows.** `World.writing` still holds `drafting` outside
  `grid.writing` and `grid.holding`, so an exception from the body or from the grid's `_prepare_commit` passes through
  the fuel window's `yield` into `except BaseException`. The fuel window rolls back, and the fuel's `_prepare_commit`
  never runs. M3 swapped the nesting (fuel inside the grid) and turned `test_the_fuel_commits_only_after_the_cells_have`
  red (the fuel committed before the planted freeze failure) plus the sources-only commit test. The ordering guard
  still bites after the fold. The fuel's `_prepare_commit` cannot raise (it only compares identities and adds one to an
  int), so after the grid's commit nothing can fail between the grid and the fuel on one thread.
- **An install step that raises halfway.** The fuel's install is the one paired store above. If the grid's install
  raised partway, the exception would reach the fuel's `yield`, so the fuel would roll back and the sources would not
  commit. The grid would be partly committed, which predates this PR and is the same class of problem as the 4b
  checklist row.
- **Abandoned windows and `BaseException`.** I entered `drafting`, appended, then called `cm.gen.close()` without
  resuming: the window closed, nothing was committed, version 0, and the draft was closed. A `KeyboardInterrupt` in the
  body gave the same result, and the draft was closed there too. Nesting the `drafting` generator around
  `WindowOwner.writing`'s generator passes `GeneratorExit` through correctly.
- **A draft that escapes its window.** C2 is now closed on both exits (above). The construction path
  (`world_of_inputs.constructed` hands the draft to `scene.build(fuel=draft)`) gains the same protection: anything
  that keeps that draft after construction now gets `WindowClosed` instead of a silent no-op. M3b, moving `close()`
  into `_prepare_commit` (closing before the install), left every test green. That ordering is harmless, not a missed
  guard: once `_prepare_commit` has run, nothing appends.
- **Readers racing a window.** Under O301, in-window readers (`World.fuel` → `snapshot()`) read the committed store,
  and the commit swaps `(tables, version)` after the grid's, on one thread. No reader can see a torn pair.
- **Server threads.** I re-checked: no new thread, executor or `to_thread` in the fold. The host still dispatches on
  its one asyncio loop.

## New findings

None at BLOCKER or SHOULD-FIX.

### N1 (NIT): `simcore/core/fuel.py::FuelStore`, which inherits `WindowOwner.writing` and `holding`

**Defect.** Making `FuelStore` a `WindowOwner` gives it two more public ways to open its window (`writing(writer=…)`
and `holding()`) beside `drafting`. `tests/test_ownership.py::OWNED_CALLS` restricts `drafting` alone. `writing`
cannot be restricted by name, because the grid and the world share that name. O301's text says the store changes
"only inside `FuelStore.drafting`".

**Failure scenario.** I checked, and it is weak. `store.writing(writer=None)` opens a window whose draft is reachable
only through the private `_draft` (SLF001), so it commits nothing (my probe left the version at 0). The `writer`
argument is accepted and ignored. The only harm is ownership: code holding a store could open `holding()` and make the
world's next window refuse. Today only `World` (privately) and `constructed` (locally) hold a store. So this is a
documentation mismatch, not a write path.

**Fix (unverified).** Either say in `drafting`'s docstring that the inherited `writing` and `holding` are the
lifecycle's, not write paths, or override them in `FuelStore` so they refuse when called outside `drafting`. The
owner can also leave it as is. I would not hold the PR on it.

## Not findings (recorded so no one re-checks)

- `checkpoint.take` and `CellFrame.of` refuse only `grid.is_writing`, which is False in a sources-only window (the
  grid is only `_held` there). A checkpoint or frame taken inside `World.writing(cells=False)` would therefore not be
  refused. This predates the PR: the sources had the same gap before 4a. Under O301 it reads the committed fuel, so
  the saved state is consistent. It is unreachable today, because `Simulation.checkpoint` runs between steps on the one
  loop.
- `FuelDraft.close` is public (it is in the gate rows). A holder that closes the draft in the middle of a window makes
  that tick's later appends raise, and the tick rolls back. That is loud, not silent.
- `test_no_public_method_of_the_store_takes_a_draft` can fail: an added `FuelStore.adopt(self, d: FuelDraft)` turned
  it red. It scans only the store's own `vars`, and the inherited methods take no draft.

## Counts

Round 1: C1 deferred (O301, trigger PR (4b)); C2, C3 and C4 fixed. New: BLOCKER 0, SHOULD-FIX 0, NIT 1 (N1).
