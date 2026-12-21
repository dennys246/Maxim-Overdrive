# Performance review: step 5b PR (2), world state and formats

## What I read and ran

Read: `docs/code_review.md` (Performance lens), `docs/standards_backlog/B5`, `tile_and_client.md` §1.1, §2.3, §3.4,
`bodies.md` §11, `realtime_lanes_coop.md` §2 (the profiles: truth grid 0.1 m, max 0.05 m on a 16×10×4 m tile, about
5×10⁶ cells; tick 100 ms), the plan `5b_code.md` and the checklist's 5b section. Code: `core/walk.py`,
`core/body/{motion,paths,stage2,world,store,digest_rows,part}.py`, `core/simulation.py` (`step`, `_run`,
`_tick_digest`, `_publish`), `core/tick_digest.py`, `core/frames.py`.

Ran (in my own copy, `<scratchpad>/review-pr2/performance-copy`, imports confirmed from the copy's `src`; no source
was mutated; scripts in `<scratchpad>/review-pr2/perf-bench/`), on this Mac, wall-clock `perf_counter`, single runs
unless a median is given:
- `micro.py`: `Solids.of`, `WalkGrid.build`, `blocked`, `slide`, A\* and `pruned` on the alley at 0.2/0.1/0.05 m, a
  16×8×4.8 m tile at 0.05 m (4.92×10⁶ cells, the max profile) and a 40×25×4.8 m tile at 0.1 m (4.8×10⁶ cells).
- `worst.py`: A\* to a walled-in goal (`no_path`) and pruning a serpentine path (walls across the alley every 2 m).
- `sim.py`: `Simulation.step` on the alley fixture (`tests/_log.documents()`, T3) with 1, 50 and 200 bodies: idle,
  first and second `move_to`, N `move_to` in one tick, walking, held direction into a wall.
- `prof.py`, `prof2.py`: cProfile of a cached-grid `move_to` tick and of a 200-body walking tick.
- `proto.py`: a vectorised predicate (a per-(z, height) column mask plus a disc test over all points), checked for
  equality against `walk.blocked` and `WalkGrid.build`, and a vectorised `clear`/`pruned`.

## Counts

BLOCKER 0, SHOULD-FIX 3, NIT 4.

No finding is a correctness defect: everything below is cost. I did not rate any of it BLOCKER because B5 has no
budget yet and the world stays correct when a tick runs long (the dial reports dilation, `realtime_lanes_coop.md` §2).
The owner may weigh S1 and S2 higher: at the truth grid on the shipped alley a single ordinary `move_to` already costs
most of a 100 ms tick, and a `move_to` after any topology change costs more than one.

## Measurements (the numbers the findings cite)

| Case | 0.2 m alley | 0.1 m alley (truth) | 0.05 m alley | max: 16×8×4.8 m at 0.05 | 40×25×4.8 m at 0.1 |
|---|---|---|---|---|---|
| cells | 2.9×10⁴ | 2.3×10⁵ | 1.84×10⁶ | 4.92×10⁶ | 4.8×10⁶ |
| `Solids.of` | 0.1 ms | 0.9 ms | 6.8 ms | 20.7 ms | 11.7 ms |
| `WalkGrid.build` (one posture) | 58 ms | 131 ms | 438 ms | 1,544 ms | 3,554 ms (10⁵ nodes) |
| `blocked`, one call | 15 µs | 51 µs | 180 µs | 129 µs | 35 µs |
| A\* along the open alley | 0.7 ms | 1.3 ms | 0.6 ms | 1.0 ms | 2.4 ms |
| `pruned`, open straight path | 4 ms | 7 ms | 53 ms | 43 ms | 26–114 ms |
| `pruned`, serpentine path | 190 ms | 533 ms | 1,789 ms | — | 76,912 ms (4,572 waypoints) |
| A\* `no_path` (whole component) | — | 17 ms | 17 ms | — | 1,067 ms |

`Simulation.step` on the alley fixture (medians of 10–20 ticks where given):

| Case | 0.1 m | 0.05 m |
|---|---|---|
| quiet tick, no bodies | 0.05–0.09 ms | 0.05 ms |
| first `move_to` (builds the standing grid) | 129–177 ms | 372–408 ms |
| second `move_to`, grid cached | 65–79 ms (93% in `pruned`, profiled) | 171–184 ms |
| 50 `move_to` in one tick | 403 ms | 1,602 ms |
| 200 `move_to` in one tick | 3,329 ms | — |
| 1 body walking, non-physics tick | 0.24 ms | 0.29 ms |
| 50 walking, non-physics / physics tick | 2.9 / 7.9 ms | 8.2 / 44 ms |
| 200 walking, non-physics / physics tick | 21.6 / 29.7 ms | 48.7 / 98.3 ms |
| 200 held into a wall, non-physics | 11.9 ms | 23.3 ms |

What I checked and found sound: a tick that only moves bodies opens no cell window (`cells=False` unless physics, a
cell-writing per-tick law or an `edits_cells` record), so it copies no cells; `_publish` holds the grid's read-only
owners and copies nothing, so a busy tick with one body costs about 0.2 ms; idle bodies don't make a tick run (`busy`
checks `motion`, a due pilot and an unrested item); `Solids` is cached per `(field_version("material"),
topology_version)` and walk grids per `(z, cylinder)` under it, so a steady walk never rebuilds; `_rest` is gated by
`rested_version` and costs nothing on a quiet topology; the digest rehashes a body member only when its table's
`version` moved; the frame's bodies part is O(rows) numpy construction (about 1 ms a tick at 200 bodies, profiled).

## Findings

### S1. SHOULD-FIX: `src/simcore/core/walk.py::WalkGrid.build` (called from `core/body/world.py::Navigation.walk_grid`)

The walk grid is built node by node in Python, each node running the full `blocked` predicate (a Python double loop
over the disc's cells, each a `band_solid` call). It is rebuilt inside `Simulation.step`, inside the tick's window, on
the first `plan` after anything moves `topology_version` or the material version: any `imagine`, any strike that
destroys a cell, a burn-through, and a rolled-back tick (N1). One grid per posture height, so a `posture` change on a
live path builds a second one in the same tick (`stage2.posture` → `replan` → `plan`).

Failure scenario: on the shipped alley at the truth grid (0.1 m), an `imagine` at tick T, then a `move_to` at T+1:
tick T+1 takes 129–177 ms (measured), more than one 100 ms tick at 1×, and about 30 ticks of budget at the rig
profile's 20× dial. At 0.05 m it is 372–408 ms; on a max-profile tile 1.5 s (16×8 m at 0.05) to 3.6 s (40×25 m at
0.1), per posture, after every topology change. A fire that destroys cells every physics tick while NPCs re-path
pays it every time.

Proposed fix, *verified* (`proto.py`): compute, once per `(z, height)`, the 2-D column mask
`col = below[:, :, k_hi] - below[:, :, k_lo] > 0` (exactly `band_solid`'s test), then evaluate the disc-against-square
test for every node at once over the `(2r/dx + 2)²` window offsets in numpy, with the same integer arithmetic and the
same `i ≤ (x + r)//d` bounds. Equal to `walk.blocked` on 20,000 random points at each of 0.2/0.1/0.05 m (random
solids, 0.2% fill plus a floor), and the walk grids are identical (`np.array_equal`) at all three and on the 40×25 m
tile. Build time: 59 → 1.6 ms (0.2 m), 124 → 6.2 ms (0.1 m), 2,806 → 62 ms (40×25 m at 0.1 m). It is integer-exact,
so it changes no decision and no digest; the column mask can be cached in `Navigation` beside the grid and also
serves single-point `blocked` (N4).

### S2. SHOULD-FIX: `src/simcore/core/walk.py::pruned` and `::clear` (called from `core/body/paths.py::plan`)

Pruning tries, from each kept point, every later waypoint from the farthest down until one is clear, and each `clear`
samples the segment every 50 mm, each sample a full `blocked` call. Cost is O(W² · L/50 · (2r/dx + 1)²) for W A\*
waypoints and segment length L, with no cap, and it runs inside the tick for every `move_to`, every posture replan
and every motion-step replan.

Failure scenarios, measured:
- An ordinary `move_to` across the shipped alley at 0.1 m with a cached grid: 65–79 ms per plan, 93% of it in
  `pruned` (cProfile: 1,346 `blocked` calls from 9 `clear`s). 50 bodies each issuing a `move_to` in one tick: 403 ms
  at 0.1 m, 1.6 s at 0.05 m; 200 bodies: 3.3 s at 0.1 m. The protocol's flood guard (`move_to` ≤ 10/s per session,
  tile §3.4) bounds a session, not the tick: N NPCs at their cap each tick is N plans.
- A path that turns (here a serpentine of walls across the alley, the kind a few `imagine` records can build): 533 ms
  at 0.1 m and 1.8 s at 0.05 m for one plan; on a 40×25 m tile at 0.1 m, 77 s for one plan of 4,572 waypoints.
  A replan triggered in the motion step pays it again.

Proposed fix, *unverified*: this is in the contract, not only the code. EX-S6's "farthest later waypoint whose
segment is clear" is quadratic by construction, since clearness isn't monotone along the path. I tried the obvious
exact speed-up, the vectorised predicate from S1 applied to each segment's samples: it gives identical waypoints
(`pruned` equal on the serpentine at 0.1 and 0.05 m) but is *slower* (834 → 2,004 ms at 0.1 m), because most tried
segments fail within a few samples and numpy's per-call overhead dominates. So the fix needs a ruling: either a per-plan
work cap stated in tile §2.3 (samples or `clear` calls, with a refusal or a fall-back to the unpruned node path,
counted as a B5 meter), or a linear-time pruning rule (for example greedy forward extension, or pruning on the walk
grid's own free mask with one final predicate check per kept segment), which changes the waypoints and so the replay
golden. The single-point speed-up in N4 cuts the constant by about 2–3× without changing a waypoint but leaves the
quadratic.

### S3. SHOULD-FIX: no B5 meter for planning or motion (`src/simcore/core/work.py::WorkCounters`)

`bodies.md` §11 owes "bodies, A\* and need laws per tick … as B5 meters on the alley fixture, measured at 5b's code",
and tile §3.4 (WT-S4) says "at most one plan per actor per tick, a B5 meter". This PR ships A\*, walk grids and
pruning, but `WorkCounters` counts none of them (no walk-grid builds, A\* expansions, `clear` calls or plans per tick),
so the costs above are invisible to every gate and replay report. The core also doesn't hold the one-plan-per-actor
rule: one batch can carry a `move_to` and a `posture` for the same actor (two plans), and the motion step can replan
it a third time; only the host's latest-wins coalescing (step 7) would bound it. Failure scenario: a later change that
doubles plan cost (or loses the walk-grid cache key) passes every gate, since `WorkCounters` comparisons (bar 6) see no
difference. Proposed fix, *unverified*: add counters (walk-grid builds, A\* nodes expanded, predicate calls in
`clear`, plans) to `WorkCounters` at the `Navigation`/`plan` sites, and a test that a steady walk builds no grid and a
`move_to` after an `imagine` builds exactly one. If the author defers it to PR (3), it needs a named trigger in the
checklist, since §11's wording puts it at 5b's code.

### N1. NIT: `src/simcore/core/body/world.py::Navigation.solids`: a rollback throws the caches away

The key includes `field_version("material")`, which moves on every rolled-back window (`grid.field_version` returns
the rollback count). A tick that raises and rolls back leaves the material unchanged but invalidates `Solids` and
every walk grid, so the next `move_to` pays S1's rebuild. Harmless for correctness (conservative); worth a comment, or
keying on the topology version and the material owner's identity instead, if rollbacks become common.

### N2. NIT: `src/simcore/core/walk.py::Solids.of`: memory and copies per topology change

`below` is `int32` per cell plus one: about 20 MB at 5×10⁶ cells, beside a fresh `bool` copy of `grid.solid` (5 MB),
which is itself a fresh mask (`material != AIR_ID`) copied again by `np.array` in `solids_of`. Rebuilt on every
topology change: 12–21 ms at the max profile, measured. `uint16` suffices for any column under 65,536 cells (halves
it), and `np.asarray` avoids the second copy. Small; record it with B5's row.

### N3. NIT: `src/simcore/core/walk.py::WalkGrid.astar`: no expansion cap

Tile §2.3 states "cap = the grid's 4,800 nodes"; the code has no cap and relies on the alley's grid being 4,800
nodes. On a larger tile a `no_path` explores the whole component: 1,067 ms at 10⁵ nodes (40×25 m), measured. Fine for
Phase 1's alley; name the cap in code (or in the design as "the grid's node count") before a larger tile lands.

### N4. NIT: per-body, per-tick predicate cost in `core/body/motion.py::_hold` and `::_follow`

Each moving body runs `blocked` once (path) or up to three times (`slide`) a tick, each up to `(2r/dx + 1)²`
`band_solid` calls: 180 µs a call at 0.05 m. 200 bodies walking cost 21.6 ms a non-physics tick at 0.1 m and 48.7 ms
at 0.05 m (98 ms on a physics tick, at the edge of a 100 ms tick on the 1.84×10⁶-cell alley). The S1 column mask,
cached per `(z, height)`, turns each `band_solid` into one array lookup. `_hold` also recomputes `step_of(held_dir,
stride)` every tick and `BodyContent.archetype`/`posture` build a list per call; trivial at these counts. The
actors digest member rehashes the whole table when any body moves (O(N) rows a tick, about a third of the 200-body
tick under the profiler); acceptable, and worth a B5 row.
