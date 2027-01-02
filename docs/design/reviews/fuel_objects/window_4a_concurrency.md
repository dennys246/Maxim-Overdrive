# 6.0b PR (4a), the composed window: round 1, Concurrency and lanes

Reader: Concurrency and lanes lens (charter `docs/code_review.md`, situational lenses). Diff: `w4a_full1.patch`
against 4fe800e3, applied in a private export (`<export>`). Interpreter proven to import the export's `simcore`
(`simcore.__file__` printed a path inside `<export>`). The sealed set was not read or searched.

## What I checked, and what held

- **Threads and the host's loop.** `simcore/host/server.py` runs `dispatch` synchronously on the one asyncio loop
  (no `to_thread`, no executor; its module docstring says so). The only threads in `src/` are
  `host/agent_channel.py`'s stderr drainer, which touches no world. `src/simcore/adapters/` and `src/maxim_overdrive/`
  hold no `World`, `FuelStore` or `FuelDraft` (rg over `src/`, `scripts/`). The SEM bridge gets a port and a frame
  view. So only the simulation lane opens the store's window today.
- **Who can open the window.** `FuelStore.drafting` is called in `simcore/core/world.py` and
  `simcore/core/world_of_inputs.py` only; `tests/test_ownership.py::OWNED_CALLS["drafting"]` scans every `src/` module
  for it. `checkpoint.py::Checkpoint.world` builds a fresh store per call (`FuelStore.restored`) and keeps no
  reference; `constructed`'s local `store` dies with its frame. No reader holds a store.
- **Flag reset on every exit path** (probe script, run in the export):
  - body raises (`RuntimeError`, and `KeyboardInterrupt`, a `BaseException`): `_open` False, tables and version
    unchanged;
  - `__enter__` then `cm.gen.close()` without resuming: `_open` False, nothing committed;
  - entered and abandoned (refcount drop): closed at once, nothing committed; abandoned inside a reference cycle: stays
    open until `gc.collect()`, then closes, nothing committed (the grid's `WindowOwner` has the same property);
  - `break` out of the `with`: commits (correct: a normal exit);
  - the second window is refused *before* `try`, so the refusal does not reset the first window's flag;
    `self._open, draft = True, FuelDraft(...)` evaluates the draft before setting the flag, so a draft constructor
    that raised would not leave the flag stuck.
- **Ordering grid, then fuel, then sources.** `World.writing` holds `drafting` around `grid.writing`/`grid.holding`;
  an exception from the body or from the grid's `_prepare_commit` passes through the fuel generator's `yield`, so the
  fuel commit (after the `finally`) never runs. The patch's
  `test_the_fuel_commits_only_after_the_cells_have` plants a freeze failure and holds it. Between the grid's commit,
  the fuel's and the sources', only attribute assignments run on one thread, so no reader can interleave there.
- **Re-entrancy.** `World.writing` inside `World.writing` is now refused by the fuel flag before the grid's `holding`
  check is reached. I checked that the grid's `_held` guard is still proven elsewhere:
  `test_the_grid_window_and_the_sources_window_share_one_owner` opens `grid.writing` inside `World.writing(cells=False)`
  and needs `_held`.
- **Rollback and the digest key.** `tick_digest.py::StateDigest._fuel` rehashes member 10 on `fuel.version` alone. A
  rolled-back window neither swaps the tables nor bumps the version, so each version names one committed table set;
  unlike the grid no `_rollbacks` counter is needed. `Simulation.step`'s rollback handler rehashes at rest from
  `world.fuel`, which is the unchanged store.
- Touched modules pass: `test_fuel_objects.py`, `test_ownership.py`, `test_scene_fuel.py` — 249 passed, 2 xfailed
  (`-n 4`).

## Findings

### C1 — SHOULD-FIX — `simcore/core/world.py::World.fuel` (readers at `simcore/core/applier.py::Applier._body_act`, `Applier._check_region`, `Applier._on_region`)

**Defect.** Inside the open world window, the grid's readers see the window's own state (Topology's paints and
`name_object` happen on the in-window copy), but `World.fuel` returns `self._fuel.snapshot()`: the store as it
stood *before* the window, not the window's draft. The composed window composes the commit but not the reads. Three
in-window readers depend on the fuel tables matching the grid's regions: `_body_act` passes
`self._world.fuel.tables` into `held.kindle`'s target test, `_check_region` refuses acts on object-only regions via
`object_only(self._world.fuel.tables, regions)`, and `_on_region` reads object shapes from it.

**Probe (ran).** Six-sticks world, the patch's own `_six_sticks_world` hook; inside `world.writing(cells=True)`,
append a rod to the window's draft, then read `world.fuel` inside the window: `(version, objects_count,
draft objects_count) = (1, 6, 7)`. The in-window reader sees 6 objects while the draft (and, in 4b, the grid's named
region) holds 7.

**Failure scenario (from 4b on).** One tick's batch holds `imagine` (creates the crate: the grid names region
`crate` in-window, the fuel draft gains its rows), then a later record `ignite crate` or a body `kindle` at a point
inside it. `_check_region` runs `object_only(committed tables, in-window regions)`: the crate has no fuel row in the
committed tables, so it is not object-only, and the act lands on cells, which the same act one tick later is
refused (`the crate is a fuel object`). Same records, outcome depends on whether they share a tick; a replay
reproduces it, so determinism holds, but the world's rule does not. Today no in-window writer reaches the draft
(`World.writing` yields no draft), so it is latent in 4a; it is a property of the window 4a defines, and the 4b
checklist row in the patch does not mention it.

**Fix (unverified).** Decide the contract in this PR: either `World.writing` exposes the draft to in-window readers
(and `World.fuel` refuses, or reads the draft, while the window is open), or the 4b checklist row records that
in-window readers must read the tick's draft, with a test of "imagine then act on it in one batch". Which of the two
is an owner/design call.

### C2 — SHOULD-FIX — `simcore/core/fuel.py::FuelDraft.append` (with `FuelStore.drafting`)

**Defect.** A draft outlives its window and keeps accepting appends silently. After the window closes (commit or
rollback), `append` on it succeeds, moves the draft's tables, and reaches no store; used inside a later window of the
same store, it is ignored there too. Probe (ran): window opened and closed with no change, then `_insert(d, …)` on
the kept draft → store `(open, objects, version) = (False, 0, 0)`, draft holds 1; then the stale draft appended to
inside a new window → store still `(False, 0, 0)`. No error either way. The patch's tests assert the "reaches no
store" half (`test_a_window_that_raises_changes_nothing…`, `test_a_draft_built_outside_the_stores_window_reaches_no_store`)
but nothing refuses the write.

**Failure scenario (from 4b on).** The window's draft is handed to the applier or Topology for `imagine`. Any caching
of it across ticks (an attribute set when the window opens, a missed refresh on the sources-only path, a closure
built once) makes tick N+1's insert go into tick N's draft: Topology names the object's region on the in-window grid,
which commits, while the fuel rows go into a dead draft and vanish. The committed world then holds an object-only
region with no fuel object — a cross-store inconsistency the one-rollback design exists to prevent, and silent.

**Fix (unverified).** The window marks its draft closed in its `finally` and `append` refuses a closed draft
(`WindowClosed`), keeping window-less drafts (`tests/_fuel.py::draft_of`) as their own explicit kind if tests need
them. This is the AGENTS.md "push silent-failure invariants into types" case.

### C3 — NIT — `simcore/core/fuel.py::FuelStore.drafting` (the `_open` flag)

**Defect.** "One at a time" is a plain check-then-set on a boolean, so it holds for one thread only; the docstring and
`world.py`'s module docstring don't state that precondition. Probe (ran): two threads opening the same store's window
behind a barrier, `sys.setswitchinterval(1e-6)`, 300 trials: 2 trials where neither was refused and one commit
overwrote the other (one rod lost, version bumped twice). No shipped path does this (single asyncio loop, see above),
and `window.py::WindowOwner` has the identical pattern, so this is not new risk — but a lane that ever steps or
constructs off the loop thread gets silent lost commits, not a refusal.

**Fix (unverified).** One sentence in `drafting`'s docstring (or `world.py`'s) that the window's one-owner rule
assumes the simulation lane's one thread, pointing at where that lane is defined; no lock.

### C4 — NIT — `simcore/core/fuel.py::FuelStore.drafting` (commit after `finally`)

**Defect.** The window reports itself closed (`_open = False`) before it commits, and the commit is two statements
(`_tables`, then `_version`). On one thread nothing can run between them, so nothing observes it today. An
asynchronous exception landing between the two assignments would leave new tables under the old version, and
`StateDigest._fuel` would then serve the old member hash for them. Under `asyncio.run` SIGINT cancels at the next
`await` rather than mid-`dispatch`, so I could not construct a shipped path; noted for symmetry with the grid, whose
`_prepare_commit`/`commit()` split builds first and installs in one step.

**Fix (unverified).** Commit before clearing the flag, or hold `(tables, version)` as one attribute assigned once.

## Not findings (recorded so the author does not re-check)

- After `World.writing` commits, `Simulation._run` commits exposure, bodies and standing outside the world window;
  if `BodyState.commit` raised, `step`'s handler would treat a committed world as rolled back. Pre-existing (grid and
  sources already sat on that side), unchanged by this diff, and `BodyState.commit` has no raising path in normal
  use.
- The `OWNED_CALLS` scan is name-based (`partial(store.drafting)` or `getattr(store, "drafting")` would pass it);
  that is the Architecture lens's question, and no such code exists.

## Counts

BLOCKER 0, SHOULD-FIX 2 (C1, C2), NIT 2 (C3, C4).
