# Physics and resolution delta 2 review: step 5b PR (2), fold 2

Reader: Physics and resolution lens. Tree: `tree/` at 5939c8da. Fold: `fold.diff` (f4cb1514..5939c8da).

## What I read and ran

Read: my first-delta report (`pr2_state/delta_physics.md`), `fold.md` "Fold 2", O237, the fold's diff to `walk.py`
(`support_z`), `body/motion.py` (`_moved`, `_rest`), `body/paths.py`, `scene.py` (`Box.holds`, `Cylinder.holds`,
`_um`, `Scene._check_items_in_open_space`), `tests/test_rest_cross_grid.py`, `tests/test_walk_cross_grid.py`, the
crater and R2 tests in `tests/test_bodies.py`, the walking and reach Known gaps, tile §1.3 and §2.3, checklists.

Ran in `<scratchpad>/review-pr2-delta2/physics-copy` (`simcore` confirmed imported from the copy's `src`,
`PYTHONDONTWRITEBYTECODE=1`); probes in `<scratchpad>/review-pr2-delta2/physics-probes/`. Every plant was restored and
checked with `diff -r src ../tree/src`.
- As shipped, `MAXIM_OVERDRIVE_ALL_TIERS=1`: `test_rest_cross_grid.py` + `test_walk_cross_grid.py` **24 passed**.
- Plant: walking settle at the centre (`rest_z` in `_moved`): `test_rest_cross_grid` **6 failed, 6 passed** (the
  narrow holes). Plant: no walking settle (`pos_mm=(x, y, z)`): **6 failed, 6 passed** (the wide holes). Both match the
  author's claim.
- Plant: the topology-change rest at the centre (`rest_z` in `_rest`):
  `test_a_crater_narrower_than_the_body_leaves_it_standing_on_the_rim_and_free_to_walk` **failed**.
- `holes.py`: the rest test's own `_lowest` helper, widths 0.26 to 0.84 m in 0.02 m steps, five offsets, three grids:
  grids disagree only at **0.44 to 0.58 m**, exactly the Known gap's figure; none at 0.26 to 0.42 or 0.60 to 0.84.
- My first-delta probes rerun on this tree: `pad.py`, `pit.py`, `rest.py`, `place.py` (results in the table).
- New: `itemrest.py` (a spawn and an item authored on a floor whose top is off a cell face), `spawn.py`, `trap.py`.

## Statuses (my first-delta report)

| Finding | Status (mine) | Evidence |
|---|---|---|
| F1 BLOCKER: walking has no cross-grid test | **fixed** | Unchanged since delta 1; 12/12 at every grid with N4's thicker walls. |
| F2 SHOULD-FIX: kindle's box rule | **deferred** (real trigger) | Gap `kindle-judges-a-region-by-its-bounding-box`; 6.1b replaces the rule. Unchanged. |
| F3 SHOULD-FIX: pilots stack past 500 kW | **fixed** (stacking) / **deferred** (rest, real trigger) | Unchanged; red gate still strict with `raises=AssertionError`. |
| F4 SHOULD-FIX: reach through solids | **deferred**, trigger now real and near | O237 R3: strict red gate `test_a_body_cannot_kindle_a_wall_s_far_face_through_the_wall` (`raises=AssertionError`, precondition raises `RuntimeError`); gap `closes_at` step 8 before its exit script; checklist step 8 carries it. |
| F5 SHOULD-FIX: bodies walk on air | **fixed** | `rest.py` B: walking over an existing crater now drops the body to z = 0 at x = 1434, 1573, 1712 mm at every grid (was z = 400). The walking settle is guarded (plant above). The fold has a new consequence, S2 below. |
| F6 SHOULD-FIX: ignite red gates' precondition | **deferred** (trigger now real) | `checklists.md` line 294: "PR (3): the four `ignite` red gates' precondition (Physics F6)". |
| F7 NIT, F8 NIT | **fixed** | Unchanged. |
| F9 NIT | **fixed** (thickness) / **rejected** (clearance, valid reason) | Unchanged. |
| N1 BLOCKER: centre re-rest embeds a body in a narrow pit | **fixed** for its scenarios | `pad.py`: after the 2 MJ strike the body stays at z = 400, clear, `move_to` applies, at 0.2, 0.1 and 0.05 m (was embedded and `unreachable` at all three). `pit.py`: the 10 MJ strike, which flipped free/stuck across grids, now leaves the body at 400 and free at all three; the 20 to 200 MJ strikes drop it to 0, free, at all three. The new crater tests assert "free to walk" and "posture passes", and the centre plant turns the narrow one red. Same root, different trigger: B1 below. |
| N2 SHOULD-FIX: items judged on cells | **fixed** for items; spawn half **open**, unrecorded | `place.py`: every case (0.43 and 0.45 slab tops, item, spawn, both) builds at all three grids. R2's six cases run at every grid. But spawns stay on cells (`check_placements`), and `spawn.py` finds a spawn on a 0.53 m floor top **refused `space_taken` at 0.2 m and built at 0.1 and 0.05 m**. No Known gap states it (N-2). The item half has a consequence: S1. |
| N3 NIT: band ignores node spacing | **deferred** as a Known gap (real trigger) | The walking gap says the band is derived for the human's radius and is re-derived and measured per archetype before it ships, with the 275 mm probe. |
| N4 NIT: 0.2 m walls | **fixed** | `(0.4, …)` boxes; 12/12 at every grid. |

The author's statuses agree with mine except N2 (the spawn half is still open and unrecorded) and N1, where the
fixed scenarios hold but the same mechanism still embeds a body by another route (B1).

## The hole band (O237 R1), checked

`test_rest_cross_grid.py`'s bars are derived in its docstring from the geometry, not from the measurement: an edge
rounds by under half a coarse cell, so a hole's width moves by under 0.2 m. At most 0.3 m, the rounded hole is under
0.5 m and the open disc always touches floor. At 0.84 m or more, the zone where the disc touches no floor is wider
than 140 mm at every grid, so a 140 mm stride can't step over it. The strict inequalities hold: centre-inside rounding
never shrinks a width by exactly 0.2 m. The bars are consistent with the measurement (0.44 to 0.58 m, reproduced)
and don't follow it: they sit 0.14 m and 0.26 m outside it. I can't confirm from a single fold commit that they were
written first, but nothing in them is fitted. Both plants turn 6 cases red, so the test can fail in both directions.
One weakness is N-1.

`Scene._check_items_in_open_space`: half-open boxes match the mask, an item on a top face is open, and an item on a
bottom face is inside. The cylinder is strictly inside its radius and half-open in z. Comparison is in integer µm,
`at_mm × 1000` against `_um` of the authored metres. The last primitive that holds the point decides, so air carves,
and `_check_no_solid_overlaps` makes order irrelevant between solids. `air` is the only non-solid material, so the
name test matches `grid.solid`. One rounding quirk: an item is mm-rounded and a face is µm-rounded, so an item authored
on a face set to sub-mm precision can land up to 0.5 mm inside. That is refused at every grid alike, so it is not a
cross-grid defect. Correct as R2 rules it.

## New findings (fold 2's own)

BLOCKER 1, SHOULD-FIX 2, NIT 2.

### B1. BLOCKER: `walk.py::support_z` (via `rest_z`): a body whose feet sit inside a solid cell is sunk to the face below that cell, embedded and stuck, at one grid and not the others

`support_z` takes `rest_z` for each column under the disc, and `rest_z` starts at `k = z // d - 1`. It skips the cell
that contains the feet. If that cell is solid, the body drops through it to the face below and stands inside it. R1
says a body "stands on the highest solid under its whole disc". Here the highest solid under the disc has its top
above the feet, and the body ends up inside it.

Measured (`itemrest.py`): the alley with its floor's top authored at 0.47 m (a slab 0.4 to 0.47 m over x < 1.2 m) and
the spawn on it at z = 0.47 m. Every grid builds the scene, since the spawn check runs at 470, whose band
(520, 2270) misses the cell. Then:
- **0.1 m:** the slab cell is [400, 500), solid because its centre 450 < 470. `support_z` from 470 starts at
  k = 3 and returns 400. The body stands at 400 inside that cell, **`blocked` where it stands**, and `move_to` is
  refused **`no_path`**. It is stuck for the session.
- **0.2 m:** no slab cell (its centre 0.5 > 0.47), so the body is at 400 and free. **0.05 m:** cells to 450, body at
  450, free.

This is a binary outcome (free or stuck) that flips with the grid, from a scene authored in metres that every grid
builds. It is the class N1 was, reached by an authored height instead of a crater. The same skip sinks a free body
50 mm at 0.05 m whenever its feet are in a cell's lower 50 mm: on a 0.43 m floor at 0.05 m it stands at 400 inside
[400, 450), within the foot clearance, so it is not blocked but sits 50 mm low for good. That happens because
`support_z` "only ever drops". Fold 1's centre `rest_z` had the same skip. Fold 2's `support_z` is the code that
implements R1 and inherits it, and now runs it after every step. No test authors a spawn off a cell face.

Fix (*verified*): rest from the cell that contains the point. In `rest_z`, use `for k in range(min(z // d, nz - 1),
-1, -1)` (one line). A point on a face still belongs to the open cell above, so resting stays idempotent. A body rises
at most to the top of the cell its feet are in, which is never more than the 50 mm foot clearance for a body that
isn't already blocked. With that change, `itemrest.py` gives a body at 400, 500 and 450 at 0.2, 0.1 and 0.05 m, free
at every grid, with `move_to` applied. `test_rest_cross_grid`, `test_walk_cross_grid`, `test_bodies`,
`test_bodies_guards`, `test_walk` and `test_replay` (all tiers): **199 passed, 2 xfailed** (the shipped red gates),
so the replay golden is unchanged. Update `rest_z`'s and bodies.md §5.2's "the first solid truth cell below it" to
match. Add a three-grid test with a spawn on an off-face floor top (0.47 m). Rising by up to one cell's top is what
R1's "stands on the highest solid" says, though it contradicts the docstring's "only ever drops". If the owner reads
R1 as drop-only, the alternative is to refuse such a spawn at construction on the authored shapes, as R2 does for
items.

### S1. SHOULD-FIX: `walk.py::rest_z` (items) with `Scene._check_items_in_open_space`: an item authored on a surface whose top is off a cell face now builds, and rests inside a solid cell at some grids

Before fold 2, `check_placements` refused this scene at the finer grids (my N2). R2 now builds it at every grid,
which is right. But the item then rests by the same skipping `rest_z`. `itemrest.py`: an item at 0.43 m on a 0.43 m
floor top rests at 400, **inside the solid cell [400, 450) at 0.05 m**, and in open space at 0.2 and 0.1 m. On a
0.47 m top it is **inside [400, 500) at 0.1 m**. bodies.md §11 allows an item's rest height to vary "within the cell
it rests on". Resting inside the solid is not resting on it. `fold.md` admits the case ("can still rest inside a
coarse cell's rounding"), but nothing in the tree records it: no Known gap and no test. It happens at a fine grid, not
only a coarse one. An embedded item draws inside the floor, and grab doesn't check open space, so it is taken from
inside a solid. Fix (*verified*): B1's one line. With it, `itemrest.py` rests the item at 400, 400 and 450 (0.43 m
top) and 400, 500 and 450 (0.47 m top), open at every grid; the same 199 pass. Otherwise record a Known gap with these
numbers.

### S2. SHOULD-FIX: `body/motion.py::_moved` with the walk grid: a planned path crosses a hole, the walking settle drops the body in, and with no step up it is trapped for good; no Known gap or test says so

R1 makes a walking body drop. A\* still plans on a walk grid whose nodes are free when the predicate is false, and the
predicate ignores what lies under the feet, so paths cross holes as if they were floor. The body can't rise more than
the 50 mm foot clearance, so any drop deeper than that is permanent. `trap.py`: a 200 MJ strike opens a crater at
x = 1.6 m. `move_to (2600, 2000)` **applies** and the body falls in. After 60 ticks it is at (1990, 2039, 0) with
`path_state` blocked, and both a replan to the target and a `move_to` back to the spawn are refused **`unreachable`**,
at 0.2, 0.1 and 0.05 m alike. So this is not a cross-grid defect. It is a new, permanent outcome on the shipped path
that nothing records. Before the fold the body floated across (F5). Now an NPC told to walk past a crater ends its
session in it, and a 0.4 m deep hole is one a human climbs out of. I'm not relitigating R1, which rules on support,
not planning. Fix (*unverified*): either plan only over nodes where `support_z` equals the walking height (A\*
avoids the drop), or record a Known gap now with these numbers and the trigger that adds stepping or climbing.

### N-1. NIT: `tests/test_rest_cross_grid.py::_lowest`: the no-drop cases don't show the body crossed the hole

A narrow-hole case passes if the body never reaches the hole: a walk that stalls keeps `lowest == 400`. The centre
plant proves the body does reach it today, and the default tier always runs one wide case, which would catch a stalled
walk. Still, a narrow case alone can't fail for that reason. Fix (*unverified*): also return the final x, and assert
it is past the hole's far edge when `drops` is false.

### N-2. NIT: `body/paths.py::check_placements` (spawn half of N2): unrecorded

`spawn.py`: a spawn on a floor whose top is 0.53 m is refused `space_taken` at 0.2 m and builds at 0.1 and 0.05 m (the
floor's coarse cell [400, 600) rises above the 50 mm foot clearance). R2 covers items only, and `fold.md` says spawns
keep the cell check, so the scene still builds at some grids and not others. Record it in the walking Known gap with
the number, or judge spawns on the authored shapes as R2 does items (*unverified*).

## Summary for the caller

Statuses that differ from the author's: **N2** is fixed for items, but its spawn half is still open and unrecorded
(a 0.53 m floor-top spawn is refused at 0.2 m only). **N1**'s scenarios are fixed (pad and pit probes clear and
agree at every grid), but the same skip in `rest_z` embeds bodies by another route (B1). Also fixed: F5 (bodies now
drop over existing holes), and F6's trigger is now in the checklist. The hole-band numbers (0.44 to 0.58 m) reproduce
exactly. Both of the author's rest plants go red (6 each).

- **BLOCKER B1** (`walk.py::support_z`/`rest_z`): a spawn on a 0.47 m floor top sinks into the solid cell
  [400, 500) at 0.1 m. It is blocked and `move_to` is `no_path`, while it is free at 0.2 and 0.05 m. Fix verified:
  rest from the cell containing the point (one line). 199 tests pass and the golden is unchanged.
- **SHOULD-FIX S1** (`rest_z`, items): R2 now builds scenes whose items then rest inside solid cells (0.43 m top at
  0.05 m, 0.47 m top at 0.1 m). The same one-line fix resolves it.
- **SHOULD-FIX S2** (`motion._moved` with A\*): paths cross holes, and a walking body drops in and is trapped
  permanently (`unreachable` both ways, at all three grids). No Known gap and no test.
