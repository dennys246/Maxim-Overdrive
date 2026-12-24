# Trust boundary delta review: 5b PR (3a), the fold 5bbb6b2c..a581d600

## What I read and ran

Read: `fold.diff` (every `src/`, `scripts/` and test hunk; the docs hunks only where they state a trust rule),
`commit.txt`, round 1's `trust_boundary.md` and `fold.md`'s Trust rows, and at a581d600 `scene.py` (`_check_spawns`,
`_check_items`, `_check_items_in_open_space`), `body/stage2.py` (`join`, `leave`, `drop`, `room_for`), `walk.py`
(`blocked`, `open_point`, `rest_z`, `footfall(s)`), `body/held.py`, `body/needs/registry.py` (`_need`,
`_linear_rates`), `body/needs/initial.py`, `body/need_files.py` and `body/spec.py` (`PARAM`, `MIN_STEP_MM`),
`imagination.py` (`Judged`, `_occupies`, `requests`, `solid_cells`), `scripts/lint_gates.py`,
`scripts/gate_rows_bodies.py` and `scripts/lint_need_names.py`.

Ran in `work-trust/` (import checked to resolve to the copy; `PYTHONDONTWRITEBYTECODE=1`; `-p no:cacheprovider`):
- Baseline: `test_scene_v1`, `test_need_laws`, `test_need_run`, `test_lint_need_names`, `test_imagination`,
  `test_rest_cross_grid`, `test_lint_gates` (not slow): 332 passed, 2 xfailed. `test_bodies.py -k room_for`: 3 passed.
- Plant A, `room_for` returns at once: both refusing cases of
  `test_bodies.py::test_room_for_refuses_cells_that_bury_a_resting_item_or_block_a_body` went red (2 failed, 1 passed).
- Plant B, the `_linear_rates` call replaced by `pass`: all 4 cases of
  `test_the_linear_law_refuses_a_store_rate_missing_below_zero_or_in_another_unit_at_registration` went red.
- Plant C, `_check_items` back to `c <= e`: `test_an_item_must_lie_inside_the_extent...[3.0,2.0,2.0]` and
  `test_a_scene_built_in_code_holds_its_items_to_the_same_rules` went red.
- Probes `work-trust/probes/spawn_top.py`, `roof.py` and `roof479.py` (see TB2-1).
- Plant D (a proposed fix): `room_for` clamps the item's cell index. `roof479.py` then imagines without raising, and
  `test_bodies.py` plus `test_rest_cross_grid.py -k 'room_for or imagined'` gave 11 passed.
Every plant was restored, and `diff -r src ../tree/src` is clean.

## Status of round 1's findings

| Id | Status | Reason |
|---|---|---|
| SF-1 an item on the far face crashes any imagine | fixed | `Scene._check_items` is now half-open, and plant C turns its two tests red. Fixed for the route the finding named. The same crash has a second route the fold didn't close: TB2-1. |
| SF-2 `linear` rate unchecked at registration | fixed | `registry._linear_rates` refuses a missing rate, a negative one, or one in another unit, before any tick. Plant B: 4 red. NaN and ±inf can't reach it, because `PARAM`'s `Real(-1e12, 1e12)` refuses them at the format. |
| SF-3 two gates with no row | fixed | `gate_rows_bodies.py` has rows for `NeedRegistry` and `initial_values`, naming `tests/test_need_laws.py`. That file holds each refusal: dangling, out of range and missing initial at :169–181; law, name, version, cadence and unit refusals at :72–120; rate at :401. The modules weren't added to `BODY_GATE_MODULES`, so a future public entry point there won't be forced to get a row. I accept that, since it matches `room_for`'s row (stage2.py isn't a gate module either). |
| N-1 `room_for`'s row names a file that doesn't guard it | rejected (accepted) | My round-1 finding was wrong. `test_bodies.py:941` unit-tests `room_for` directly, and plant A turns it red. My plant removed the call site, which is a different guard. My claim that the file held "only the accepting control" was false. |
| N-2 unreachable fallback in `held._offered` | fixed | `held_rows.py` is gone, and main's `held.py::_offered` has no conditional message (O263 R2). |
| N-3 `lint_need_names` vacuous; crashes on a bare name | fixed in part (accepted) | `_members` now reads a bare string, and the new test covers it. The lint stays vacuous until 3b ships `data/needs/`. Nothing can fix that earlier, so I accept it. |

## New findings

BLOCKER 0, SHOULD-FIX 1, NIT 0.

### TB2-1 SHOULD-FIX: a body standing on a top-layer solid leaves its item at z == extent, and from then on every `imagine` crashes the tick

`src/simcore/core/body/stage2.py::room_for` still indexes `solid[x // d, y // d, z // d]` with no bound. The fold
removed one way a stored item point could reach the far face (scene items). It left the other: an item dropped where
a body stands.

The route: `blocked` (walk.py) checks the extent only in x and y. A body band above the grid's top reads as open, so a
body may stand on the top cell layer. `support_z` then lifts its feet onto that layer's top face, `z == extent_z`.
Spawns are still closed-interval (`Scene._check_spawns`, `c <= e`), but closing them doesn't help. The probe below
reaches the face from a spawn strictly inside the extent.

`leave` sets the held item at `body.pos_mm`. `rest_z` clamps its own lookup to `nz - 1` and, finding that cell solid,
returns `nz * d`, so the item rests at `z == extent_z` for good.

Reproduced (`work-trust/probes/roof479.py`): the alley, plus a concrete `roof` box from 4.6 to 4.8 m over
x 0–1.2 m, y 1.2–2.8 m, plus a spawn `top` at `[0.6, 2.0, 4.79]` holding a torch, at 0.2 m.
- The join succeeds, and the body stands at `(600, 2000, 4800)`.
- After `leave` and one tick, the torch rests at `(600, 2000, 4800)`.
- Every later `imagine` raises `IndexError: index 24 is out of bounds for axis 2 with size 24` from inside the window,
  including the alley's `shed` metres away. I ran it on two consecutive ticks and both raised.

A narrower variant needs no roof. With a spawn at exactly `z == 4.8`, a join, a `leave` and an `imagine` in one tick
crash too (`spawn_top.py ... same`). Without the leave, the body falls to the floor by the next tick.

The effect is the one SF-1 named. A client's well-formed `imagine` raises a non-`Refused` exception, which goes past
`host/server.py`'s handlers. Here it happens for the life of the world, and it replays the same way.

Severity is SHOULD-FIX, not BLOCKER, for the same reason as SF-1: it needs authored data (a top-layer solid with a spawn
over it), and no shipped scene has one. It makes the fold's SF-1 claim ("a point there indexed past the grid", now
refused) true only for scene items.

Root cause: what is half-open differs by path. Items and `open_point` are half-open. A body's support and `rest_z` can
yield the extent's top face. `room_for` assumes every stored point is a cell.

Fixes:
- (b) Clamp in `room_for`, as `rest_z` does:
  `i, j, k = (min(c // d, n - 1) for c, n in zip(item.pos_mm, solid.shape, strict=True))`. *Verified* by plant D:
  `roof479.py` imagines without raising, and the room_for and imagine tests pass (11 passed). It is the smallest fix.
  It agrees with `rest_z`'s "a point on a face belongs to the cell above" everywhere except the top face, where no
  cell lies above.
- (a) The root fix: `blocked` refuses a cylinder whose band rises above `extent_z`, as it already refuses one that
  leaves the extent in x or y. No body then stands where its item could rest outside the grid. This is a tile §2.3
  predicate change, so it needs the owner. *Unverified.*

Either way, a test that places a body on a top-layer solid, leaves, then imagines must ship with the fix.

## Checked and clean (the fold's other changes)

- **`Judged.cells`.** `judge` makes the union once and marks it read-only. `room_for` reads it (`now.solid | solid`
  copies), and `requests` hands it to `NameRegion`. Nothing between `judge` and `requests` changes the grid. The
  session's imagines (shed, post) pass, so Topology doesn't write the mask. Order is unchanged: `judge`, then
  `room_for`, then `resolve`. `room_for`'s new early return comes after the item check, so items are still checked
  when no body stands.
- **`MIN_STEP_MM`.** The archetype loader refuses a step under 2 mm, and the test is new. With stride ≥ 2, `step_of`
  moves the larger axis at least 1 mm toward `b`, so the integer distance strictly falls. `footfalls`' new
  `ValueError` can't be reached from a `MoveTo` or a `Move`.
- **`period.ticks`.** `initial_values` sets it to zero, and `_accumulate` adds one before any cadence step reads it, so
  `period` > 0. No reader takes `body_points` from bytes yet, as round 1 found. The save-v1 reader will need to hold
  this field to whole numbers in [0, every), along with the store bounds.
- **`lint_need_names`.** A `plant_inputs` entry that is a mapping with no `name` still raises `KeyError`. The loader
  refuses such a file and only repo files feed the lint, so this is not a trust gap.
