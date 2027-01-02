# Step 6.0b PR (4a), the composed window: round 1, Executor lens

Reviewed: `w4a_full1.patch` against base 4fe800e3, applied in a private export (`<export>`). Nothing under
`spikes/specgen1b/` was read or searched; every search excluded it.

## What I ran

- Import proof: `python -c "import simcore; print(simcore.__file__)"` printed `<export>/src/simcore/__init__.py`.
- Touched modules: `tests/test_fuel_objects.py tests/test_scene_fuel.py tests/test_scene_v1.py tests/test_ownership.py`
  (`-n 4`): **362 passed, 2 xfailed**.
- Neighbouring modules, one at a time: `test_checkpoint` 34 passed, `test_constructors` 58, `test_laws` 75,
  `test_simulation` 62, `test_tick_digest` 22, `test_replay` 46, `test_golden_fuel` 33, `test_fuel_fixtures` 24.
  None failed.
- `ruff check`, `ruff format --check` and `mypy` (repo config) on the ten changed Python files: clean.
  `scripts/lint_standards.py`: PASS, 0 findings. The export has no git history, so the ratchet checks had no base to
  compare with.
- Removed-API search (`rg` over `src scripts tests spikes`, excluding specgen1b) for `FuelStore.draft`/`.commit`,
  `store.draft()`, `_issued`: **no caller left**. The remaining `.draft()`/`.commit(` hits are the body stores
  (`body/world.py`, `simulation.py`), which aren't part of this change. `FuelDraft(` is built in src only inside
  `drafting`. The old names still appear in historical records only (the O290 decision, review reports, a closed
  checklist line at `checklists.md:425`). That's correct for records.
- Mutation probes. Each was planted, the four touched modules were run, and the plant was then restored:

| Plant | Result |
|---|---|
| M1 commit inside `finally` (commit even when the body raises) | red: 4 tests (window-raises, refused scene entry, world-window-raises, fuel-after-cells) |
| M2 `_open` never reset | red: 15 tests |
| M3 second-window guard removed | red: `test_the_store_has_one_window_at_a_time` |
| M4 fuel window moved inside the grid's window | red: `test_the_fuel_commits_only_after_the_cells_have`, sources-only case |
| M5 `World.writing` without the fuel window | red: 4 world tests |
| M6 always commit and bump the version | red: 3 tests |
| M7 `"drafting"` dropped from `OWNED_CALLS` | red: `test_the_token_scan_catches[fuel-window]` |
| M8 fuel window held only on the cells branch | red: `...draft_holds[sources-only]` |

Every new branch in `drafting` and `World.writing` runs under a test that can fail: the open guard, a raising body,
an unchanged draft, a changed draft, and both the cells and sources-only branches.

## Failure-path reading (no defect found)

- **Body raises:** `contextmanager.__exit__` throws into the generator at `yield`, `finally` resets `_open`, and
  the exception propagates before the commit lines. M1 shows the tests catch a regression here.
- **Failure while the grid's window closes:** `grid.writing.__exit__` raises inside `World.writing`'s generator.
  That exception propagates through `drafting`'s `__exit__`, so nothing commits. The planted `frozen` failure covers
  this, and M4 proves that test can go red.
- **Nested window:** `drafting` refuses it before building a draft. `FuelDraft(...)` is evaluated before `_open` is
  assigned, because the right-hand tuple is built first, so a raising draft constructor can't leave the store locked.
- **GeneratorExit:** this arrives only if an enclosing generator, such as `World.writing`, is closed while suspended.
  It goes down the same path as a raise: `finally` runs and nothing commits. A body that raises `StopIteration` is
  handled by `contextlib` (PEP 479 handling) and propagates, with no commit.
- **Exception during commit:** the commit is two attribute assignments on already-built, read-only `Tables`, so
  nothing realistic raises there. `_open` is already false by then.
- **A draft kept past its window:** `Tables` are rebuilt on every `append` with frozen columns, so later appends to
  an escaped draft never alias the store's tables. `test_a_window_that_raises_...` checks this.
- **Order in `Simulation._run`:** grid commits, then fuel, then sources, then (after the world's window) the body
  stores and standing. A failure in `self._body.commit(t)` would leave cells and fuel committed. That's the same
  pre-existing shape the sources and cells already have, not something this change introduces. I note it only
  because the §1.1 rollback "across both stores" covers the grid and fuel, not the body store.

## Findings

### E1 SHOULD-FIX: the fuel window now fires first on a nested world window, so the grid's held-inside-held guard has no test
`tests/test_ownership.py::test_the_world_window_has_one_owner_at_a_time_too`, `src/simcore/core/window.py::WindowOwner.holding`

**Defect.** `World.writing` now opens `self._fuel.drafting()` before `self._grid.holding()`. In the test's nested
`w.writing(cells=False)`, the fuel store raises `WindowClosed("the fuel store's window is already open: it has one
owner at a time")`, and that matches the test's `match="one owner at a time"`. The test no longer reaches the grid's
refusal of a `holding` inside a `holding`, the `_held` half of `_refuse_a_second_owner`. No other test opens
`holding` twice: `holding()` and `writing(cells=False)` appear only in `test_ownership.py` and `test_fuel_objects.py`.

**Failure scenario, verified.** I replaced `holding`'s `self._refuse_a_second_owner()` with a check of `_open` only,
so a held window no longer refuses a second hold.
- With the patch: `tests/test_ownership.py` gave **114 passed**.
- With `World.writing` reverted to its base body (no fuel window), the same plant turned
  `test_the_world_window_has_one_owner_at_a_time_too` **red**.

The patch therefore silently retired a guard. If a later change lets the grid take a second sources-only owner, as
in a code path that reaches `grid.holding()` directly without the world, no test sees it.

**Fix, verified.** A test that opens the grid's window directly:
`with w.grid.holding(), pytest.raises(WindowClosed, match="one owner at a time"), w.grid.holding(): pass`.
It passes on the patch and goes red under the plant above; I ran it as a throwaway module in the export and then
removed it. The existing world-level test can stay as the fuel window's own integration check, with a narrower
`match` naming the fuel store so it says which guard it holds.

### E2 NIT: `test_a_draft_built_outside_the_stores_window_reaches_no_store` can't fail on the path its name claims
`tests/test_fuel_objects.py::test_a_draft_built_outside_the_stores_window_reaches_no_store`

**Defect.** The test builds a forged draft and opens a window, but never hands the forged draft to anything. Its
`draft is not forged` check is true by construction. What Ar2 and Tr1 guarded was the old `commit(draft)` refusal,
and that is now guarded structurally: there is no public path in. This test doesn't check that structure.

**Failure scenario, by reading; not run.** A later change re-adds a public `FuelStore.commit(draft)` or
`drafting(draft=...)`. The test stays green. It goes red only under an unrelated version-rule plant (M6 turned it red
because an unchanged window bumped the version).

**Fix, unverified.** Assert the store's public surface directly, for example that
`{"draft", "commit"} & set(dir(FuelStore)) == set()`. Or fold the version check into the test that already owns the
version rule and drop this one.

### E3 NIT (outside this lens; for the Architecture reader): a second window protocol beside `WindowOwner`
`src/simcore/core/fuel.py::FuelStore.drafting`

`window.py`'s module docstring says the window lifecycle (one owner, commit whole or roll back whole) "lives once".
`drafting` re-implements the one-owner flag and the commit-on-return rule by hand, with its own message. The
behaviour is correct (M1 to M3 are all caught). But the two copies can drift: `WindowOwner` exposes `is_writing` and
the fuel store doesn't, and their refusal messages differ. Whether the store should be a `WindowOwner` is a layering
question for the Architecture lens. I'm raising it here only so it isn't lost.

## Claims checked

- `drafting` replaces the public `draft`/`commit`, and no caller is left in src, scripts, tests or spikes (outside
  the sealed set): **true**.
- It commits only if the body returns and the draft changed: **true** (M1, M6).
- It refuses a second open window: **true** (M3).
- `World.writing` holds it around the grid's window, so fuel commits only after the cells: **true** (M4, plus the
  planted freeze failure).
- `constructed` holds it around construction: **true**. `scene.build` opens `constructing(grid)` inside the draft's
  window. A refused build leaves a local store that is discarded.
- `OWNED_CALLS` restricts `drafting` to world.py and world_of_inputs.py, and `constructed` and `check_documents` to
  simulation.py: **true**, and each plant goes red (M7 for `drafting`; the `constructed` and `check-documents` plants
  are in the parametrized scan). The scan covers `src/` only, which is its existing scope, and it can't see calls
  through aliases or `getattr`, the same for every other entry.
- The world's window hands its draft to no one yet, as the checklist says: true. In shipped play, every tick builds
  and drops one `FuelDraft`, which is negligible. The window's only effect in 4a is ownership and ordering; 4b's
  `imagine` is its first writer.

## Counts

BLOCKER 0, SHOULD-FIX 1 (E1), NIT 2 (E2, E3).
