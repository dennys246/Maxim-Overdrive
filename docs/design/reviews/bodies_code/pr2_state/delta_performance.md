# Performance delta review: step 5b PR (2), the fold

## What I read and ran

Read: my first-round report (`pr2_state/performance.md`), the author's `fold.md`, O224 (R7, R10), `fold.diff` for
`core/walk.py`, `core/work.py`, `core/body/{world,paths,motion}.py`, `core/simulation.py`, `tests/test_walk_perf.py`,
`tests/test_walk.py`, and the fold's edits to `sim_core.md` and `tile_and_client.md` §2.3; `sim_core.md` §10,
B5's row, checklists.md step 5b.

Ran, in `<scratchpad>/review-pr2-delta/performance-copy` (imports confirmed from the copy's `src`; scripts in
`<scratchpad>/review-pr2-delta/perf-delta/`; every plant restored, `diff -r` against `tree/` clean):
- `bench.py`: `WalkGrid.build` against `tests.test_walk.reference` (the old node-by-node predicate) on the shipped
  alley fixture at 0.2/0.1/0.05 m, equality asserted.
- `bench2.py`: five `move_to`s through `Simulation.step` at 0.1 and 0.05 m with the shipped `pruned` and with the
  pre-fold unbounded rule swapped in, counting `walk.blocked` calls and CPU time; round 1's serpentine.
- `bench3.py`: 200 bodies: `BodyState.busy`, `_rest` after an `imagine`, construction's `Solids.of`.
- `bench4.py`: serpentine on a 40×25 m tile at 0.1 m and a 16×8 m tile at 0.05 m (build, A\*, prune).
- Plants: S1 (disc test `<` → `<=`; window − 1), S2 (pruning unbounded), S3 (no feed into `WorkCounters`; no
  `clear_calls` count; walk-grid cache removed).

**Timing caveat.** The Mac was at load average 29 on 8 cores throughout, so wall times are inflated several-fold
against round 1. I compare counted work (`blocked` calls, `clear` calls, A\* expansions) and CPU time
(`process_time`), and give ratios, not absolute budgets.

## Statuses (set from the tree)

| Finding | Author | Status | Evidence |
|---|---|---|---|
| S1 walk-grid build | fixed | **fixed** | `blocked_at` + `Solids.band_columns`; grids `np.array_equal` with the node-by-node reference on the shipped alley at all three grids. CPU, loaded: 0.2 m 505 → 4.0 ms, 0.1 m 672 → 27.6 ms, 0.05 m 3,793 → 104 ms; 40×25 m at 0.1 m: 78 ms (round 1: 3,554 ms). Ratios match or beat the author's 90.1 → 7.1 ms. Plant `< r*r` → `<= r*r`: 4 tests red. Plant window − 1: green, but it is an equivalent mutant today (nodes sit at 50 mm offsets, so the extra square lies exactly at distance r and never counts), not a guard gap. |
| S2 pruning cost | fixed (R7) | **fixed** | Round 1's case (`move_to (10500,1000)` at 0.1 m): 1,322 → 221 `blocked` calls, 93 → 29 ms CPU (author: 66.9 → 13.8 ms; consistent). `(11000,3500)`: 4,119 → 233 calls, 279 → 18 ms. Serpentine at 0.1 m: 13,790 → 630 calls, 867 → 40 ms; 40×25 m, 4,571 waypoints: 77 s (round 1) → 0.57 s CPU, 559 clears. Plant unbounded: `test_walk.py` red (1). On an open straight path the bound costs slightly more work (197 → 202 calls), as expected. Residual: a turning plan at 0.05 m on a 16×8 m tile still costs 242 ms CPU (loaded), the per-sample constant of N4. |
| S3 no planning meter | fixed | **fixed in part** | `WorkCounters.planning` exists and is fed on the shipped path (`Simulation.step` diffs `navigation.tally`); plant "no feed" → `test_walk_perf` red; plant "no `clear_calls` count" → 2 red. "At most one plan per actor per tick" is listed open in checklists.md step 5b (a real trigger: the step's close). But the test's cache half can't fail (new SF-1), and §10 doesn't name the counter (new SF-2). |
| N1 rollback drops caches | deferred | **open** (deferral untracked) | The trigger "the B5 budget pass" exists only in `fold.md`; B5's row, the checklist and the roadmap name none of N1, N2, N4. A deferral with no trigger in a tracked record is not one. Fix: one line in B5's owed rows. |
| N2 `Solids` memory/copies | deferred | **open** (as N1) | as N1; the fold adds a construction-time build (new N-2). |
| N3 no A\* cap | deferred | **fixed** (by contract) | tile §2.3 now reads "cap = the grid's nodes" and `astar`'s docstring states it; code complies. Cost on a 10⁵-node tile remains (58,006 expansions, 440 ms CPU loaded), visible now in `planning.astar_nodes`. |
| N4 per-body predicate cost | deferred | **open** (as N1) | as N1. |

## Counts of new findings

BLOCKER 0, SHOULD-FIX 2, NIT 3.

Per-tick cost the fold added, measured and acceptable: `busy` with 200 bodies 11–18 µs; re-resting 200 bodies after
an `imagine` 0.26 ms (0.1 m) to 0.75 ms (0.05 m) beyond the `Solids.of` the alley's scene item already forced;
`check_placements` itself (one `blocked` per spawn, one lookup per item) is negligible. A topology change made in
the physics step (after the motion step) makes the next tick run for the re-rest, as resting items already did.

## New findings

### SF-1. SHOULD-FIX: `tests/test_walk_perf.py::test_a_steady_walk_builds_no_grid_and_a_topology_change_builds_one`

It can't fail on the regression it is named for. A steady walk never plans, so it never asks for a walk grid, and
the only second plan in the test follows a topology change, where a rebuild is right either way. Plant: replace
`self._grids.get((z, cylinder))` with `None` in `Navigation.walk_grid` (every plan rebuilds): `test_walk_perf.py`
3 passed, and `test_bodies.py`, `test_bodies_guards.py`, `test_walk*.py`, `test_replay.py`, `test_determinism.py`
289 passed, 1 xfailed. Failure scenario: a change that loses the cache key (round 1's S3 scenario) puts a full grid
build (27.6 ms CPU at 0.1 m, 104 ms at 0.05 m, loaded) into every `move_to` and passes the gate; `grid_builds` is
deliberately outside `WorkCounters`, so nothing else sees it.

Proposed fix, *verified*: after the quiet ticks, issue a second `move_to` on the unchanged topology and assert
`tally.grid_builds == builds`. With it the test passes clean and goes red under the plant above (I used `seq=4` and
it passed, but the next free seq is the cleaner choice).

### SF-2. SHOULD-FIX: `docs/design/sim_core.md` §10 (vs `src/simcore/core/work.py::WorkCounters.planning`)

§10 owns the `WorkCounters` list and says each is held to exact expected values and identical on replay. The fold
adds `planning` (plans, A\* nodes, segments tested) without a line in §10, and decides in a code docstring
(`walk.WalkTally`) that walk-grid builds stay out of `WorkCounters` although §10 lists "rebuilds, per cache". Failure
scenario: B5's budget pass, which §10 says reads these counters, works from §10 and misses the planning meter; a
reviewer reading §10 flags `grid_builds` missing from `rebuilds` and "fixes" it, breaking a restored run's equality
on replay (which is the docstring's reason). The one-owner rule puts this in §10. Also `test_walk_perf` holds
`planning` to bounds, not exact values as §10 states. Proposed fix, *unverified*: one bullet in §10 ("planning: plans,
A\* nodes expanded, segments pruning tested; walk-grid and `Solids` builds are cache-dependent and stay out") and an
exact-value assertion for the alley's first `move_to` (its counts are deterministic: 98 or 532 nodes etc. as above).

### N-1. NIT: `src/simcore/core/walk.py::pruned` reaches 17 waypoints, tile §2.3 says 16

`ahead = min(len(rest) - 1, PRUNE_AHEAD)` tests `rest[16] … rest[1]`, so the farthest keepable point is the 17th
waypoint after `here` (the test confirms it: `kept == (waypoints[16], …)`), while tile §2.3 and R7 read "the farthest
of the next 16 waypoints". It tests at most 16 segments, as the docstring says, so the cost bound holds; the
contract's wording and the code's waypoints differ by one. Since `prune_ahead` is digested, pick one wording now
("tests at most 16 later waypoints beyond the next") rather than after another golden.

### N-2. NIT: `src/simcore/core/simulation.py::Simulation.__init__` builds `Solids` for every world

`check_placements(state.content, state.navigation.solids(world.grid))` runs for every construction, including worlds
with no spawns and no items (every heat or fire test, every 0.05 m verification grid). Measured on the alley: 0.6 ms
and 0.9 MB at 0.1 m, 5.6 ms and 7.4 MB (`below` alone) at 0.05 m; about 20 ms and 25 MB at the max profile (round 1's
`Solids.of` figures). The cache keeps it for the world's life. Skip the call when the content has no spawns and no
items (the check is vacuous then). Small; fold with N2's B5 row.

### N-3. NIT: `src/simcore/core/walk.py::WalkTally.clear_calls` counts segments, not samples

A `clear` costs 1 to about 46 `blocked` calls (a 16-node diagonal at 50 mm samples), so the meter is not proportional
to pruning's work: round 1's straight path was 1 clear and 197 `blocked` calls; the bounded one 6 clears and 202
calls. A regression in per-sample cost (the disc window, `SAMPLE_MM` density is digested, but `blocked` itself is not)
moves no counter. Count samples (or `blocked` calls in `clear`) beside, or instead of, segments.
