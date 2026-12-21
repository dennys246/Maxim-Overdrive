# Physics and resolution delta review: step 5b PR (2), the fold

Reader: Physics and resolution lens. Tree: `tree/` at f4cb1514. Fold: `fold.diff` (89e3f7b8 plus f4cb1514).

## What I read and ran

Read: my first-round report (`pr2_state/physics.md`), `fold.md`, O224, the fold's diff to `body/motion.py`,
`body/held.py`, `body/paths.py` (`check_placements`), `body/world.py` (`busy`), `kindle.py`, `simulation.py`,
`walk.py`; the four new Known gaps; `tests/test_walk_cross_grid.py`; the new tests in `test_bodies.py`
(`_padded`, the crater test, the 500 kW red gate); the checklist and roadmap rows the fold changed.

Ran, in `<scratchpad>/review-pr2-delta/physics-copy` (`simcore` confirmed imported from the copy's `src`,
`PYTHONDONTWRITEBYTECODE=1`), probes in `<scratchpad>/review-pr2-delta/physics-probes/`:
- `MAXIM_OVERDRIVE_ALL_TIERS=1 pytest tests/test_walk_cross_grid.py`: **12 passed in 22.9 s**, so 0.2, 0.1 and 0.05 m
  all agree on every case.
- `edges.py`: the test's own helper at widths 0.29, 0.30, 0.70 and 0.71 m, 21 offsets each (0 to 0.20 m), at the
  three grids: **no disagreement**.
- `radius.py`: the same slot built directly on `walk.Solids`/`WalkGrid` for other cylinder radii (see N3).
- `rest.py`, `pit.py`, `pad.py`: body re-rest after a strike, at the three grids (see N1, and F5's status).
- `place.py`: `check_placements` on a slab whose authored top is not on a cell face (see N2).
- Plants, each restored with `diff -r` against `tree/src` afterwards:
  - The 500 kW gate's bound raised to 1.0 MW: `test_no_wall_holds_fires_past_the_measured_500_kw` **FAILED**
    (strict XPASS). As shipped it is `xfailed`.
  - The body loop in `motion._rest` made a no-op: `test_a_body_over_a_crater_rests_on_what_is_left_below_it`
    **FAILED**.
  - A grid-dependent clearance in `walk.blocked_at` (`r = radius + dx//2`): `test_walk_cross_grid` **2 of 12 FAILED**
    (0.7 m at offsets 0.07 and 0.15), matching the author's "2 cases".

## Statuses

| Finding | Author's claim | Status (mine) | Evidence |
|---|---|---|---|
| F1 BLOCKER: walking has no cross-grid test | fixed | **fixed** | The test holds every grid at 0.26/0.3/0.7/0.8 m × 3 offsets, 12/12 with 0.05 m. `edges.py` holds the band's edges at 21 offsets. The plant went red. The Known gap states the band and the measured 0.46–0.56 m disagreement. One NIT on the derivation (N3). |
| F2 SHOULD-FIX: kindle's box rule | deferred | **deferred** | Known gap `kindle-judges-a-region-by-its-bounding-box` with F2's numbers. The trigger is real: 6.1b replaces the rule, and the gap is also triggered before any scene kindles a non-box region. |
| F3 SHOULD-FIX: pilots stack past 500 kW | partly fixed | **fixed** for actor stacking (R6 `pilot_live`, tested). The rest is **deferred**, with a real trigger. | The gap `fires-can-stand-past-the-measured-500-kw` has numbers. Its strict red gate (`raises=AssertionError`, with preconditions raised as `RuntimeError`) is xfailed as shipped and goes red when its bound is raised. 6.1b's checklist lists the flip. |
| F4 SHOULD-FIX: reach through solids | deferred | **deferred** | Known gap `a-body-reaches-through-a-wall` with the measured case. The trigger (line of sight, Phase 4/5, OD-C11) is real but distant. |
| F5 SHOULD-FIX: bodies walk on air | fixed (R10) | **open (partly fixed)** | Re-rest on a topology change works: `rest.py` A puts the body at z = 0 at every grid. But a body that walks over a hole that already exists still floats. In `rest.py` B, a strike opens a crater at x = 1.6 m (empty column 0 to 0.8 m), then `move_to (2600, 2000)` walks the body across it at z = 400 at x = 1434, 1573 and 1712 mm, at all three grids. No Known gap records this. The fold also introduced N1. |
| F6 SHOULD-FIX: ignite red gates' precondition | deferred (PR 3) | **deferred, trigger weak** | The checklist lists it under "Still open in step 5b" but names no PR. "PR (3)" appears only in `fold.md`, which is not a tree trigger. Put "PR (3)" in the checklist line. |
| F7 NIT: power spills into `floor` | fixed | **fixed** | The numbers are in the kindle gap. |
| F8 NIT: marker missing in `held.py` | fixed | **fixed** | `TEMPORARY(phase1/torch-pilot)` sits at the `HeatSource` creation, and the roadmap row lists `held.py` and `applier.py`. |
| F9 NIT: roof one cell thick, clearance on its edge | fixed | **fixed** (thickness). The clearance half is **rejected** with a valid reason. | The roof is now 0.4 m. Standing (1.8 m) and crouched (1.6 m) heads differ by one coarse cell, so the two outcomes can't both sit more than 0.2 m from the threshold. The reason holds. |

## New findings (the fold's own)

BLOCKER 1, SHOULD-FIX 1, NIT 2.

### N1. BLOCKER: `body/motion.py::_rest` (O224 R10): a body re-rests on the column under its centre, so a pit narrower than its 0.5 m disc leaves its cylinder inside solid cells, unable to move, grid-dependently. The fold's own test asserts that state as success.

R10 rests a body "by the rule items use", and the code applies `rest_z` at the centre point, the rule for a point
item. A body is a 0.25 m-radius disc, and its support is decided across that footprint. That is CLAUDE.md's
"Reconstruct, decide at the point, integrate upward": deciding at the centre sample is not deciding over the disc.

Measured:
- `pad.py`: the fold's own `_padded` scenario (a 2 MJ strike on the 0.4 m wood pad under the spawn) drops the body
  to z = 0 inside a 0.4 m slot. At **0.2, 0.1 and 0.05 m** its cylinder then overlaps concrete (`walk.blocked` at its
  own position is true), and every `move_to` is refused `unreachable`. The body is embedded and stuck for the rest of
  the session. `test_a_body_over_a_crater_rests_on_what_is_left_below_it` asserts only `z < FLOOR_Z`, at 0.2 m, and
  passes on this state. `check_placements` (also new in this fold) refuses exactly this state at a spawn.
- `pit.py`: a 1 × 10⁷ J strike under the spawn gives a body that **stays at z = 400 and walks at 0.2 m**, drops to
  z = 200 at 0.1 m and to z = 150 at 0.05 m. At both finer grids it is blocked where it stands, and `move_to` is
  refused `unreachable`. That is a binary outcome (free or stuck) that flips across grids. Part of the difference is
  the damage law's crater depth near its threshold, but re-rest turns it into a stuck body.

This is wrong on the shipped path: the predicate's invariant breaks, a body is trapped permanently, and the outcome
is grid-dependent. It also ships new body kinematics with no cross-grid test and no Known gap (bodies.md §3.2, the
verification rule). I am not relitigating R10's choice to re-rest. R10 says "by the rule items use", and the code
reads that literally for a footprint. Whether a body's rest takes its disc into account is the owner's to confirm.

Fix (*unverified*): rest a body at the highest support under its disc, the maximum `rest_z` over the columns the disc
overlaps, or refuse the drop when the predicate is true at the settled position. Make the crater test assert
`not blocked` at the settled position and run it at the three grids with an outcome margin. If the owner keeps the
centre rule, record a Known gap with the numbers above and a strict red gate on "a re-rested body is not blocked
where it stands".

### N2. SHOULD-FIX: `body/paths.py::check_placements`: a scene item's placement is judged on painted cells, so a scene builds at one grid and is refused at another

New in the fold (Trust S1/S2). `open_point` tests the item's point against centre-inside-painted cells, so an item
authored on a surface whose top is not on a cell face moves in and out of a solid with the grid. Measured
(`place.py`): with a concrete slab whose authored top is 0.43 m and the extinguisher placed on it at z = 0.43 m, the
world **builds at 0.2 and 0.1 m and is refused `space_taken` at 0.05 m** ("a extinguisher is placed inside a solid").
The spawn check has the same band through `blocked`, softened by its 50 mm foot clearance. Scenes are authored in
metres, and a valid scene should not fail to load at one verification grid. The walking Known gap covers walking
through gaps, not construction refusing a scene. Fix (*unverified*): judge item placement against the authored
primitives in µm, as `kindle.target` does (the point not inside any solid primitive, with a tolerance on its faces).
Or record the band in the walking gap and add a three-grid construction test at a non-aligned top.

### N3. NIT: `tests/test_walk_cross_grid.py` (docstring) and the walking Known gap: the band's derivation omits the walk grid's 100 mm node spacing

The docstring derives "more than 0.2 m wider than the body is open at every grid" from cell rounding alone. A body
also has to stand on a 0.1 m walk-grid node inside the gap, which the derivation ignores. The claim holds for the
0.5 m human: snapped widths are whole cells, and `edges.py` finds no violation. The Known gap, though, states it for
"a body's width". `radius.py`, on the walk module directly, finds the band holding for radii 200, 250 and 300 mm but
not for **275 mm**: a 0.75 m gap (body + 0.2 m) is shut at 0.2 m and open at 0.1 and 0.05 m at offsets 0.08 to
0.09 m (10 violations). Fix (*unverified*): either derive the open side as body + dx + `WALK_MM` and say so, or state
that the band is derived and measured for the human's 0.25 m radius and is to be re-derived per archetype.

### N4. NIT: `tests/test_walk_cross_grid.py::_walks_through`: the walls are 0.2 m thick

Each wall is one coarse cell thick, under CLAUDE.md's two-cell floor for thin features. It doesn't bite today
because the walls' x faces sit on 0.2 m multiples and the offsets move only y. Make them 0.4 m thick.

## Summary for the caller

Statuses that differ from the author's: F5 is **open (partly fixed)**, not fixed, because bodies still walk over
existing holes at z = 400 (measured) with no Known gap. F3 is fixed for its stacking case, with the residual
deferred. F6's trigger ("PR (3)") is only in `fold.md`, not in the checklist.

- **New BLOCKER N1** (`body/motion.py::_rest`): centre-point re-rest drops a body into a pit narrower than its disc,
  leaving it inside solids and stuck (`unreachable`). This happens in the fold's own crater test scenario at every
  grid, and grid-dependently for a 10 MJ strike (free at 0.2 m, stuck at 0.1 and 0.05 m). No cross-grid test, no
  gap.
- **New SHOULD-FIX N2** (`body/paths.py::check_placements`): an item on a 0.43 m slab top builds at 0.2 and 0.1 m
  and is refused `space_taken` at 0.05 m.
