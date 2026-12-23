# Performance delta review: step 5b PR (3a), the fold 5bbb6b2c..a581d600

## What I read and ran

I read `BRIEF.md`, `commit.txt` and the fold's hunks for `walk.py`, `imagination.py`, `applier.py`, `body/stage2.py`,
`tests/test_walk.py`, `tests/test_walk_perf.py` and `docs/plans/checklists.md`. I read my round-1 report and
`fold.md`'s Performance table, and I read `body/world.py` (`Navigation.solids`), `WalkGrid.astar`, `blocked_at` and
`supported_at` at a581d600.

I ran everything in `<D>/work-performance`, a copy of the tree. The base is `<D>/work-performance-base`, the tree with
`fold.diff` applied in reverse. Two files were deleted by the fold and could not be restored that way: `held_rows.py`
and its test. I loaded only the base's `walk.py`, which has no imports beyond numpy. I used the venv's Python 3.14, and
the import check printed my copy. Benchmarks are in `work-performance/bench/`.

**Timing caveat.** The machine was heavily loaded: load averages ran from 62 to 142 while other readers were running.
Absolute times are about 5 to 6 times my round-1 times, so I compare **ratios** only. I could not reproduce the commit's
absolute milliseconds under that load.

- `bench/build.py` times `WalkGrid.build` on the alley, base against head, at 0.2, 0.1 and 0.05 m, standing (stride
  140) and crouched (stride 70). It also checks that the base and head agree on `free`, and where the legs differ.
- `bench/percall.py` compares the batched build with the same leg filter making one call per footfall, and checks that
  the outputs are identical.
- `bench/nobody.py` counts `Solids.of` calls on imagine ticks in a scene with no body, and traces their call sites.
- pytest: I ran `tests/test_walk_perf.py` with `tests/test_walk.py` (baseline: 33 passed) and the `room_for` and
  imagine tests in `tests/test_bodies.py` (5 passed).

Plants, each restored and confirmed with `diff -q`:

- **A.** In `build`, judge every node's legs (`_toward` replaced by all-true). The new perf test went red at both 0.2
  and 0.1 m. **The exact count can fail.**
- **B.** Call `_walkable_points` on every node 10 more times, without counting the calls. The perf test **stayed
  green** (5 passed). See NIT 1.
- **B with fix.** I moved the `grid_points` increment into `_walkable_points`, which takes `tally`. The fix alone:
  green. The fix plus plant B: **red** at both spacings.
- **N3 probe.** I moved `room_for`'s `now = t.solids()` below the no-body return. It still built one `Solids` per
  imagine. The trace shows that build comes from `motion._rest`, and `room_for` reuses it from the cache.

## Status of round-1 findings

| Finding | Status | Reason (read from the tree) |
|---|---|---|
| SF-1 the legs multiply the walk-grid build | fixed | `build` judges every node once, then only the footfalls of legs toward a free in-grid neighbour, in one batch. Head against base: 0.1 m crouched 1256 → 524 (2.4×; commit 82.5 → 35.5, 2.3×), standing 552 → 204 (2.7×; commit 2.0×), 0.05 m crouched 3103 → 966 (3.2×; commit 1.9×). Points judged: 16,800 standing and 40,800 crouched, against 4,800 for main's nodes alone, so the build stays above main, as the fold says. `free` is identical to the base's. Legs differ only toward non-free or off-grid neighbours (7,200 standing), and `astar` never reads those (`self.free[n] and self.legs[k, i, j]`). Legs from a non-free start node are still judged, which is right because `astar` may start on a blocked node. The guard is real: plant A goes red. The hole in it is NIT 1 |
| SF-2 every primitive voxelized three times | fixed | `_occupies` returns the union, read-only, in `Judged.cells`. `solid_cells` and `requests` reuse it. `p.mask(grid)` is now called only in `_occupies` and in `requests`'s paints: two per primitive, as on main |
| N3 a full-grid `Solids` per imagine with no body | fixed | `room_for` returns before `Solids.of(now.solid \| solid)`. The remaining `now = t.solids()` is served from `Navigation`'s cache, which `motion._rest` builds each tick at the current material version. The probe shows no extra build from `room_for` |
| N4 member 8's Python float rows | deferred, accepted | Its trigger exists in `docs/plans/checklists.md`, in the "Deferred from PR (3a)" section under PR (3b): "member 8's form decided before that re-record … (Performance N4)". No need ships before 3b |
| N5 tile §2.3 says 50 mm samples | fixed (outside my lens; Wire W2 owns it) | The fold diff touches `tile_and_client.md`. I did not re-read that section for exact wording; the Wire reader owns the status |

## New findings

BLOCKER 0, SHOULD-FIX 0, NIT 2.

### NIT 1. `walk.py::WalkGrid.build`: `grid_points` counts the calls `build` chooses to count, not the work done

`tally.grid_points` is incremented by hand next to the two `_walkable_points` calls (`+= xs.size`, `+= x.size`).
Nothing counts inside `_walkable_points`, `blocked_at` or `supported_at`.

Failure scenario: a later edit adds an evaluation to `build`. Examples: rejudging `free`, or a cheaper "pre-filter"
that calls `blocked_at` over every footfall. The perf test's exact count stays equal and the test passes. In plant B, 10
uncounted full evaluations of every node left `test_a_walk_grid_judges_each_node_once…` green. This is the same blind
spot round 1 found with ten times the legs' work.

Fix, *verified*: move the increment into `_walkable_points`, which takes `tally` (it has no other caller). With that
change the test passes unchanged, and plant B goes red at both spacings. A plain `blocked_at` call added to `build`
would still go uncounted, but that is a narrower hole.

### NIT 2. `tests/test_walk_perf.py::test_a_walk_grid_judges_each_node_once_and_only_the_footfalls_of_legs_toward_free_nodes`: a several-second test, not marked `slow`, whose cost is a duplicate check

Under this load the test took 29.1 s at 0.1 m and 12.7 s at 0.2 m. The next-slowest walk test took 2.5 s. Its last
line, `np.array_equal(grid.legs, reference_legs(...))`, judges 40,800 footfalls one by one with scalar `walkable`
calls, and that line is about 95% of the cost. Without it the two cases took 1.4 s and 1.0 s.

Scaled by the factor of about 5.6 between my build timings now and in round 1, the test should take about 7 s on a quiet
machine. That is over CLAUDE.md's "a few seconds", and the test is not marked `slow`. The leg-equality check is already
`tests/test_walk.py::test_every_leg_mask_is_its_footfalls_walkable_one_by_one`, on random floors with four
stride/radius cases including the new 150 mm one. What the perf test adds is the alley at 0.1 m.

Failure scenario: every default `pytest` run pays about 7 s of serial time for a check made elsewhere. That cuts
against the velocity work (O180).

Fix, *verified* (timing only): drop the `reference_legs` assertion from the perf test and keep the exact count, which
needs only `reference(s, 400, c)`. Alternatively, keep the assertion at 0.2 m only, or mark the 0.1 m case `slow`.

## Checked, no finding

- **Batching.** One batch against one call per footfall, with the same filter and identical output: 41.5 against
  53.6 (standing) and 89.4 against 139.9 (crouched). Most of the gain is the filter, not the batching. The docstring's
  "a call per footfall made a crouched build 6x slower" really describes the old 13 calls over every node, which the
  perf test's own docstring states correctly. This is wording only, so it is not a finding.
- **No intermediate footfalls.** With a stride of at least 142 mm, `points` is empty and `ok` is never bound. The
  `if n else True` guard protects it, and the 150 mm case in the leg-mask test runs that path.
- **`_walkable_points`.** It judges support only where the body fits, which is the same decision as
  `~blocked & supported`. `free` matched the base at all six grid and posture combinations.
- **Memory.** `Judged.cells` holds one full-grid `bool` mask from `judge` until `requests`. Before the fold, `requests`
  built the same union, so the peak is unchanged. In the spec generator's `validate`, the mask is dropped with
  `Judged`.
