# Performance review: step 5b PR (3a), phase1/bodies-physics at 5bbb6b2c

## What I read and ran

Read: the charter's Performance row, BRIEF.md, the diff for `walk.py`, `body/paths.py`, `body/motion.py`,
`body/store.py`, `body/needs/run.py`, `body/digest_rows.py`, `body/stage2.py::room_for`, `applier.py::_imagine`,
`imagination.py::solid_cells`, `physics.py::run_tick`, `simulation.py`, `tick_digest.py`, `tests/test_walk_perf.py`;
`docs/standards_backlog/B5`; the PR (2) fold table (`docs/design/reviews/bodies_code/pr2_state/fold.md`, Perf S1–S3);
tile §2.3 (`docs/design/tile_and_client.md`).

Ran (all in `<R>/work-performance`, a copy of the tree, and `<R>/work-performance-base`, the same tree with
`pr3a.diff` reverse-applied by `patch -R`, i.e. base 4f47fa6a's source; venv python 3.14, read-only; import check
printed the copy). Benchmarks are in `<R>/bench-performance/`. Times are best-of-N wall time on this Mac, one process.

- `session.py`: the 74-tick alley session (`tests._log.session`), per-tick time, base vs head, 0.2 and 0.1 m.
- `build.py`: `WalkGrid.build` alone on the alley at 0.2/0.1/0.05 m, standing (stride 140) and crouched (70).
- `plan.py`: a `move_to` tick on a cached walk grid, base vs head.
- `imagine.py`, `imagine32.py`: an imagine tick with 1 and with 32 primitives, base vs head.
- `roomfor.py`: `room_for`'s `now.solid | solid` plus `Solids.of` at 1.84×10⁶ and 5×10⁶ cells.
- `store.py`, `store_p.py`: the per-tick store path (draft, the probe need and coupling narrowed and stepped,
  commit, member 8's rows hashed) at K actors and P points per field. `m8alt.py`: member 8 as record rows vs one array.
- `pytest tests/test_walk_perf.py` (3 passed), and one plant (below). No full-suite baseline: I ran no test whose
  outcome I count other than that file.

Plant (restored, `diff -q` against the tree clean): `WalkGrid.build` evaluating its legs 10 times over. The crouched
0.1 m build went to 1,280 ms; `tests/test_walk_perf.py` stayed green (3 passed).

## Counts

BLOCKER 0, SHOULD-FIX 2, NIT 3.

## Findings

### SHOULD-FIX 1. `walk.py::WalkGrid.build`: the legs multiply the walk-grid build 2.6× standing, 6–8× crouched, undoing PR (2)'s Perf S1; nothing guards it

`build` now calls `walkable_at` once for the nodes and once per intermediate footfall of each of the 8 legs: 1 + 4
(the diagonals) = 5 full vectorised evaluations standing (stride 140), 1 + 4·1 + 4·2 = 13 crouched (stride 70). Each
evaluation is the whole windowed disc test of `blocked_at` and `supported_at` over every node, which the profile shows
is all the cost (13 calls each, 35 + 32 ms of 83 ms at 0.1 m crouched).

Measured, alley (4,800 nodes), base → head:

| grid | standing | crouched |
|---|---|---|
| 0.2 m | 3.8 → 9.8 ms | 3.3 → 26.8 ms |
| 0.1 m | 10.4 → 31.2 ms | 15.4 → 93.6 ms |
| 0.05 m | 40.2 → 86.5 ms | 34.1 → 225.6 ms |

On the shipped session this is the dominant change: total time for 74 ticks at 0.1 m went 78.5 → 299.0 ms, the
worst tick 11.1 → 79.8 ms (tick 20, the crouch); at 0.2 m 21.9 → 126.7 ms, worst 2.9 → 29.7 ms. The median tick is
unchanged (0.26 → 0.23 ms at 0.1 m): the cost lands on every tick that plans after a topology or material change.

Failure scenario: a crouched body asked to `move_to` on the 0.1 m grid after any edit (an imagine, a strike, thermal
damage changing `material`) spends ~94 ms building its grid, nearly the whole 100 ms tick, on a 12 × 4 m alley; the
build is linear in nodes, so a tile with 10× the floor area takes ~0.9 s at 0.1 m and ~2.3 s at 0.05 m crouched
(extrapolated, not measured). PR (2) recorded this exact cost as fixed (`fold.md`: "Perf S1: walk-grid build | fixed |
vectorised; 90.1 → 7.1 ms at 0.1 m"); the crouched build is back at 93.6 ms. The commit message reports none of it.

The guard: `tests/test_walk_perf.py` counts `grid_builds`, A* nodes and clear calls; `WalkTally` has no counter for
footfall evaluations in a build, and nothing times. Plant above: 10× the legs' work, test green.

Fix, *unverified*: one of (a) evaluate a leg's footfalls only for nodes A* actually expands (lazily, cached per
node and leg), since a plan touches a small part of the grid (the measured plans expand 10 nodes); (b) at least
hoist `band_columns` and `floor_columns` out of the 13 calls (they depend on z and the cylinder only; a small share
of the cost, so not enough alone). Either way, add a counter of footfall evaluations per build to `WalkTally` so the
perf test can bound it, and a B5 row for build time per posture.

What is *better*: planning on a cached grid got faster (pruning's segment test now checks footfalls, about 12 per
1.6 m standing, not 33 samples): 4.69 → 2.16 ms at 0.2 m, 10.04 → 6.56 ms at 0.1 m (`plan.py`).

### SHOULD-FIX 2. `applier.py::Applier._imagine` / `imagination.py::solid_cells`: every primitive is voxelized a third time per imagine

Before this PR an imagine made each primitive's full-grid mask twice (`judge`'s `_occupies`, then `requests`). Now
`room_for(t, imagination.solid_cells(grid, judged))` makes each a third time, and the union a third time, although
`_occupies` builds exactly that union and drops it. `data/world/actions.yaml` prices `max_primitives: 32` on "each
primitive costs a full-grid mask".

Measured (`imagine32.py`, 32 primitives, accepted, the whole imagine tick), base → head: 0.1 m 23.1 → 30.5 ms
(+32%); 0.05 m 146.5 → 233.6 ms (+59%). With one primitive the change is in the noise (1.28 → 1.55 ms at 0.2 m,
7.19 → 7.87 ms at 0.1 m, 54.1 → 53.8 ms at 0.05 m).

Failure scenario: an NPC's (LLM-written) imagine at the primitive cap on the 0.05 m grid takes ~234 ms of tick time
instead of ~147 ms; the extra ~87 ms is pure recomputation. At the max profile (5×10⁶ cells, 2.7× the 0.05 m
alley) the extra is ~240 ms (scaled, not measured).

Fix, *unverified*: carry the union `_occupies` already computes out in `Judged` (it is in-memory only, never a
format) and hand it to `room_for`, or compute it once in `_imagine` and pass it to both `room_for` and
`requests`. `judge` stays grid-only either way.

### NIT 3. `body/stage2.py::room_for`: a full-grid `Solids.of` per imagine, even with no body standing

`room_for` builds `Solids.of(now.solid | solid, ...)` (a full OR and a full int32 cumsum) for every imagine that
passes `judge`, before looking at a single body, and the loop then reads it only in the columns under each body's
disc. Measured (`roomfor.py`): 3.8 ms at 1.84×10⁶ cells, 11.5 ms at 5×10⁶. Scenario: a scene with no bodies (the
shipped session before its first join, every spec-generator-like run through the sim) pays it on each imagine for
nothing. Fix, *unverified*: return before building it when `t.bodies.rows` is empty, or build `below` only for the
columns the bodies' discs touch.

### NIT 4. `body/digest_rows.py::_points`: member 8 hashes Python float rows, ~40× the cost of one array

Member 8 is built as record rows of `[float(v) for v in row]` per actor and run through `row_bytes`. With the probe
need, every field changes every tick (`draw.sum` accumulates per tick), so member 8 is rehashed every tick. Measured
(`store_p.py`), per tick, one 4-field need: K = 100 actors, P = 1 point: draft 0.02, laws 0.36, commit 0.27,
member 8 0.57 ms; P = 58 (a skin-sized field): member 8 4.6 ms; P = 232: 16.3 ms. `m8alt.py`: one field, 100 × 232,
record rows 4.48 ms against 0.11 ms for the ids' and values' `tobytes()` hashed as one array.

Not a cost on the shipped path today (shipped play registers no need: `no_needs`; probe needs add 0.05 ms to the
median session tick, 0.19 → 0.24 ms). Scenario at 3b: warmth's per-depth skin fields (58 points × 3 depths) at 20
NPCs cost about 1 ms per digested field per tick in member 8 alone, i.e. tens of ms per world second against
`sem_stimuli.md`'s ~140 ms per world second for all stimuli at 10 NPCs. sim_core §9 fixes the member's content and
order, not its record form. Fix, *unverified*: hash member 8 as an array member (actor ids, then values), or decide
the form before 3b ships the first real need, since the digest bytes are recorded in replay goldens.

### NIT 5. `docs/design/tile_and_client.md` (tile §2.3), outside my lens: the contract still says 50 mm samples

tile §2.3 line 168 still says pruning keeps waypoints "whose segment passes the node test sampled every ≤ 50 mm";
the code now tests footfalls (`walk.clear`) and `NAVIGATION` drops `sample_mm`, a header-digested constant. The diff
does not touch that section. For the Wire integrity and Architecture readers: the contract owner and the code
disagree.

## Checked, no finding

- Per-tick store path (`PointsDraft` copies, `writable`'s copy, `narrow`'s freezing, `Points.commit`'s byte compare
  and re-freeze of every array): linear in actors × fields, 0.3–0.4 ms at 100 actors including commit; negligible
  at the target NPC counts. `commit` re-freezes every field when any changed (copies all arrays); measured within the
  above.
- `physics.py::_check_stable` per per-tick law per tick: a bound read under a narrowed reader; not visible in the
  session median.
- `motion.py::_follow` via `footfall`: same arithmetic as before, no extra solid reads.
- `room_for`'s per-body `blocked` checks: O(disc cells) per body, negligible next to the `Solids.of` in NIT 3.
