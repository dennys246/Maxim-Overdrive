"""Walking's geometry on small hand-built grids (`tile_and_client.md` §2.3; `simcore.core.walk`): the walk grid's A*,
a blocked target's nearest free node, sliding and where an item rests. Each answer here is worked by hand, which a
scene's would not be.
"""

from __future__ import annotations

import itertools

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from simcore.core.walk import (
    LEGS,
    PRUNE_AHEAD,
    Cylinder,
    Solids,
    WalkGrid,
    WalkTally,
    blocked,
    blocked_at,
    centre,
    clear,
    footfall,
    footfalls,
    octile,
    pruned,
    rest_z,
    slide,
    support_z,
    walkable,
)

STRIDE = 140  # the human's standing stride: 1.4 m/s over a 0.1 s tick


def _open(nx: int, ny: int) -> np.ndarray:
    return np.ones((nx, ny), dtype=np.bool_)


def _grid(free: np.ndarray) -> WalkGrid:
    """A walk grid over ``free`` whose every leg is clear: the hand-built A* cases test nodes, not footfalls."""
    return WalkGrid(free, np.ones((len(LEGS), *free.shape), dtype=np.bool_))


def test_a_star_takes_the_octile_shortest_path_across_an_open_grid():
    grid = _grid(_open(6, 6))
    path = grid.astar((0, 0), (5, 3), tally=WalkTally())
    assert path is not None
    assert (path[0], path[-1]) == ((0, 0), (5, 3))
    cost = sum(14 if abs(a[0] - b[0]) and abs(a[1] - b[1]) else 10 for a, b in itertools.pairwise(path))
    assert cost == octile((0, 0), (5, 3)) == 3 * 14 + 2 * 10


def test_a_star_goes_round_a_wall_through_its_gap_and_never_cuts_a_corner():
    free = _open(7, 7)
    free[3, :] = False
    free[3, 6] = True  # the wall's one gap, at its far end
    path = _grid(free).astar((0, 0), (6, 0), tally=WalkTally())
    assert path is not None
    assert (3, 6) in path
    for (i, j), (k, m) in itertools.pairwise(path):
        assert free[k, m]
        if i != k and j != m:  # a diagonal step: both of the cells it passes between are free
            assert free[k, j]
            assert free[i, m]


def test_a_diagonal_between_two_blocked_cells_is_no_path():
    free = np.zeros((2, 2), dtype=np.bool_)
    free[0, 0] = free[1, 1] = True  # touching only at a corner
    assert _grid(free).astar((0, 0), (1, 1), tally=WalkTally()) is None


def test_a_walled_off_goal_has_no_path():
    free = _open(5, 5)
    free[2, :] = False
    assert _grid(free).astar((0, 2), (4, 2), tally=WalkTally()) is None


def test_a_blocked_target_stands_in_for_the_nearest_free_node_within_0_3_m_or_none():
    free = np.zeros((9, 9), dtype=np.bool_)
    free[6, 4] = True  # 200 mm east of node (4, 4)'s centre
    free[4, 8] = True  # 400 mm north: past 0.3 m
    grid = _grid(free)
    x, y = centre((4, 4))
    assert grid.nearest_free(x, y) == (6, 4)
    free[6, 4] = False
    assert _grid(free).nearest_free(x, y) is None
    assert grid.nearest_free(-5000, -5000) is None  # far outside: its window is clamped, nothing free within reach


def test_a_node_of_a_point_outside_the_grid_is_its_nearest_edge_node():
    grid = _grid(_open(3, 4))
    assert grid.node_of(-1, -1) == (0, 0)
    assert grid.node_of(10_000, 10_000) == (2, 3)


def _solids(solid: np.ndarray, dx_mm: int = 100) -> Solids:
    return Solids.of(solid, dx_mm * 1000)


def test_a_walk_needs_a_grid_in_whole_millimetres():
    with pytest.raises(ValueError, match="whole millimetres"):
        Solids.of(np.zeros((2, 2, 2), dtype=np.bool_), 1500)


def test_an_item_with_no_solid_below_rests_on_the_extent_s_floor_and_on_a_cell_s_top_otherwise():
    solid = np.zeros((4, 4, 6), dtype=np.bool_)
    s = _solids(solid)
    assert rest_z(s, 150, 150, 450) == 0
    solid[1, 1, 2] = True
    s = _solids(solid)
    assert rest_z(s, 150, 150, 450) == 300  # on cell k = 2's top face
    assert rest_z(s, 150, 150, 300) == 300  # a point on that face rests there again


def test_a_step_slides_along_a_wall_and_stays_when_every_part_is_blocked():
    solid = np.zeros((20, 20, 30), dtype=np.bool_)
    solid[:, 10:, :] = True  # a wall north of y = 1000 mm
    s = _solids(solid)
    c = Cylinder(250, 1800)
    at = (1000, 750, 0)  # the body's edge on the wall's face
    assert slide(s, at, (100, 100), c) == (1100, 750, 0)  # the x part alone
    assert slide(s, at, (0, 100), c) == at  # straight in: no part moves


def test_a_star_counts_each_node_it_expands_once():
    free = _open(5, 5)
    free[2, :] = False  # the goal's side is walled off: the search expands the start's whole side, 10 nodes
    tally = WalkTally()
    assert _grid(free).astar((0, 2), (4, 2), tally=tally) is None
    assert tally.astar_nodes == 10


# -- the vectorised walk grid is `blocked`, node by node (Perf S1) ---------------------------------------------------


def reference(s: Solids, z: int, c: Cylinder) -> np.ndarray:
    """The walk grid `walkable` gives node by node: what `WalkGrid.build` computes at once."""
    nx, ny = s.extent_mm[0] // 100, s.extent_mm[1] // 100
    return np.array([[walkable(s, (*centre((i, j)), z), c) for j in range(ny)] for i in range(nx)])


@pytest.mark.parametrize("dx_mm", [200, 100, 50])
def test_the_walk_grid_is_walkable_at_every_node(dx_mm: int):
    rng = np.random.default_rng(dx_mm)
    nx, ny, nz = 3000 // dx_mm, 2000 // dx_mm, 2400 // dx_mm
    solid = rng.random((nx, ny, nz)) < 0.01
    solid[:, :, : 400 // dx_mm] = (rng.random((nx, ny)) < 0.9)[:, :, None]  # a floor with holes (delta 2 Physics S2)
    solid[:, :, 400 // dx_mm - 1] &= rng.random((nx, ny)) < 0.9  # and a step one cell down (at 50 mm: the clearance)
    s = Solids.of(solid, dx_mm * 1000)
    for c, z in ((Cylinder(250, 1800), 400), (Cylinder(250, 1000), 400), (Cylinder(300, 1800), 300)):
        tally = WalkTally()
        grid = WalkGrid.build(s, z, c, stride=STRIDE, tally=tally)
        assert np.array_equal(grid.free, reference(s, z, c)), (dx_mm, c, z)
        assert tally.grid_builds == 1
    top, c = 2400, Cylinder(250, 1800)  # a band wholly above the extent overlaps no cell: only the edges block
    assert np.array_equal(WalkGrid.build(s, top, c, stride=STRIDE, tally=WalkTally()).free, reference(s, top, c))


# Reach, counted over the profile's 100 examples (a spy on `blocked_at`, 2026-12-19): 99 hold a point within a radius
# of the extent's edge, 26 an inner point a solid blocks, 13 an inner point that is free.
@given(
    seed=st.integers(0, 2**32 - 1),
    density=st.sampled_from([0.002, 0.01, 0.05]),
    dx_mm=st.sampled_from([200, 100, 50]),
    radius=st.integers(50, 450),
    z=st.integers(0, 1200),
    points=st.lists(st.tuples(st.integers(-400, 2400), st.integers(-400, 1600)), min_size=1, max_size=40),
)
def test_blocked_at_many_points_is_blocked_at_each(
    *, seed: int, density: float, dx_mm: int, radius: int, z: int, points: list[tuple[int, int]]
):
    solid = np.random.default_rng(seed).random((2000 // dx_mm, 1200 // dx_mm, 1600 // dx_mm)) < density
    s = Solids.of(solid, dx_mm * 1000)
    c = Cylinder(radius, 900)
    xs, ys = (np.array(v, dtype=np.int64) for v in zip(*points, strict=True))
    want = [blocked(s, (x, y, z), c) for x, y in points]
    assert blocked_at(s, xs, ys, z, c).tolist() == want


def test_blocked_at_s_window_holds_the_last_square_the_disc_can_touch():
    """The window's `+ 2` (delta Executor N-B): at 0.2 m and a 0.25 m radius, the point (590, 1000) touches the column
    at i = 4, its fourth square from `(x - r) // d`; a window one square short misses it."""
    solid = np.zeros((10, 10, 10), dtype=np.bool_)
    solid[4] = True
    s = Solids.of(solid, 200_000)
    c = Cylinder(250, 900)
    assert blocked(s, (590, 1000, 0), c)
    assert blocked_at(s, np.array([590], dtype=np.int64), np.array([1000], dtype=np.int64), 0, c).tolist() == [True]


def test_support_under_a_disc_leaves_out_a_square_exactly_a_radius_away():
    """Executor delta 2 N-2: the disc test is strict, as `blocked`'s is. At 0.2 m a body on a node centre (x = 550)
    is exactly 250 mm from the square that starts at x = 800, so a taller column there doesn't hold it up."""
    solid = np.zeros((10, 10, 10), dtype=np.bool_)
    solid[:, :, :2] = True  # a floor to 0.4 m
    solid[4, :, 2] = True  # a column to 0.6 m in the square [800, 1000) mm
    s = Solids.of(solid, 200_000)
    assert support_z(s, 550, 1000, 400, 250) == 400
    assert support_z(s, 551, 1000, 400, 250) == 600


# -- pruning looks ahead at most 16 waypoints (O224 R7) ---------------------------------------------------------------


def _corridor(nx: int) -> Solids:
    solid = np.zeros((nx, 20, 30), dtype=np.bool_)
    solid[:, :, :4] = True  # a floor 0.4 m thick
    return Solids.of(solid, 100_000)


def test_pruning_keeps_the_farthest_of_the_next_16_waypoints_and_tests_at_most_16_per_waypoint():
    s, c = _corridor(60), Cylinder(250, 1800)
    waypoints = [(450 + 100 * n, 1000) for n in range(40)]  # an open straight line: every segment is clear
    tally = WalkTally()
    kept = pruned(s, (350, 1000), waypoints, 400, c, stride=STRIDE, tally=tally)
    assert kept == (waypoints[16], waypoints[33], waypoints[39])  # without the bound, (waypoints[39],) alone
    assert tally.clear_calls == 3  # every first try is clear
    assert PRUNE_AHEAD == 16


def test_pruning_never_skips_a_segment_that_is_not_clear_and_its_cost_is_linear():
    s, c = _corridor(60), Cylinder(250, 1800)
    solid = s.solid.copy()
    for x in range(8, 56, 8):  # posts every 0.8 m, alternately north and south of the line
        solid[x, 6:10, 4:] = x % 16 == 0
        solid[x, 10:14, 4:] = x % 16 != 0
    s = Solids.of(solid, 100_000)
    grid = WalkGrid.build(s, 400, c, stride=STRIDE, tally=WalkTally())
    tally = WalkTally()
    nodes = grid.astar(grid.node_of(350, 1000), grid.node_of(5650, 1000), tally=tally)
    assert nodes is not None
    waypoints = [centre(n) for n in nodes[1:]]
    kept = pruned(s, (350, 1000), waypoints, 400, c, stride=STRIDE, tally=tally)
    assert kept[-1] == waypoints[-1]
    here = (350, 1000)
    for point in kept:
        assert clear(s, here, point, 400, c, stride=STRIDE, tally=WalkTally())
        here = point
    assert len(waypoints) > PRUNE_AHEAD
    assert tally.clear_calls <= PRUNE_AHEAD * len(waypoints)


# -- a plan clears the footfalls its walk stands on (5b PR 3: the crater rim at 0.05 m) -------------------------------


def _trench(lo_mm: int, hi_mm: int) -> Solids:
    """A 0.4 m floor at 50 mm cells, 600 by 1000 mm, with a trench through its whole depth at [lo, hi) mm in x."""
    solid = np.zeros((12, 20, 20), dtype=np.bool_)
    solid[:, :, :8] = True
    solid[lo_mm // 50 : hi_mm // 50] = False
    return Solids.of(solid, 50_000)


def test_a_plan_clears_each_footfall_where_samples_along_the_segment_straddle_a_gap():
    """A disc of radius 60 over a trench at [100, 250) mm has no support for x in [160, 190]: a 31 mm stretch, as the
    crater's rim had 32. Samples 50 mm apart from x = 100 land at 150 and 200, either side of it; a 70 mm stride's
    first footfall lands at 170, in it, where the motion step would stop the body (`walkable` is false there)."""
    s, c = _trench(100, 250), Cylinder(60, 1800)
    a, b = (100, 500), (400, 500)
    assert [walkable(s, (x, 500, 400), c) for x in (150, 159, 160, 190, 191, 200)] == [True, True] + [False] * 2 + [
        True,
        True,
    ]
    assert footfalls(a, b, 70) == [(170, 500), (240, 500), (310, 500), (380, 500), (400, 500)]
    assert all(walkable(s, (a[0] + 50 * k, 500, 400), c) for k in range(7))  # what the 50 mm samples saw
    assert not clear(s, a, b, 400, c, stride=70, tally=WalkTally())
    assert clear(s, (190, 500), b, 400, c, stride=70, tally=WalkTally())  # from 190 every footfall has support


def test_footfalls_are_the_motion_step_s_landing_points_and_end_on_the_target():
    """`footfall` lands on a target within one stride and otherwise steps a stride along, re-aimed each time; the
    walk ends because each step is at least a stride less a millimetre (`step_of` floors)."""
    assert footfall((0, 0), (100, 0), 140) == (100, 0)
    assert footfall((0, 0), (300, 400), 140) == (84, 112)
    steps = footfalls((0, 0), (300, 400), 140)
    assert steps[-1] == (300, 400)
    assert len(steps) == 4
    assert footfalls((7, 7), (7, 7), 140) == []


@pytest.mark.parametrize("to", [(100, 100), (100, -37), (-1, 100), (-100, 0), (3, 2)])
def test_a_two_millimetre_stride_reaches_any_target_and_a_one_millimetre_one_raises_rather_than_loop(to):
    """Physics B1 (PR 3a's review): the larger component canonicalises to 1000, so ``n`` <= 1414213 and a 2 mm step
    moves that component by 2·10⁶ // n >= 1 mm; a 1 mm diagonal step floors to (0, 0), which is an error, not a hang."""
    assert footfalls((0, 0), to, 2)[-1] == to
    if abs(to[0]) == abs(to[1]):
        with pytest.raises(ValueError, match="makes no progress"):
            footfalls((0, 0), to, 1)


def test_a_star_takes_no_leg_whose_footfalls_between_nodes_fall_in_a_gap():
    """Nodes at x = 150 and 250 both stand on the trench [100, 300)'s rims, but a 70 mm stride's footfall between them,
    at 220, has no support. The trench crosses the whole extent: crouched there is no path; standing, the 100 mm leg
    is one stride, landing on the free node, so there is."""
    s, c = _trench(100, 300), Cylinder(60, 1800)
    for stride, found in ((70, False), (140, True)):
        grid = WalkGrid.build(s, 400, c, stride=stride, tally=WalkTally())
        assert grid.free[1:5, 5].all()  # x = 150 to 450 mm: every node from the start to the goal stands
        path = grid.astar((1, 5), (4, 5), tally=WalkTally())
        assert (path is not None) == found, stride


def reference_legs(s: Solids, z: int, c: Cylinder, stride: int) -> np.ndarray:
    """Each leg toward a neighbour inside the grid whose centre is `walkable`, its footfalls short of that neighbour
    `walkable` one by one: what `WalkGrid.build` computes at once (a leg toward any other node is never read)."""
    nx, ny = s.extent_mm[0] // 100, s.extent_mm[1] // 100
    legs = np.zeros((len(LEGS), nx, ny), dtype=np.bool_)
    for k, (di, dj) in enumerate(LEGS):
        between = footfalls((0, 0), (100 * di, 100 * dj), stride)[:-1]
        for i in range(nx):
            for j in range(ny):
                x, y = centre((i, j))
                if not (0 <= i + di < nx and 0 <= j + dj < ny and walkable(s, (x + 100 * di, y + 100 * dj, z), c)):
                    continue
                legs[k, i, j] = all(walkable(s, (x + ox, y + oy, z), c) for ox, oy in between)
    return legs


@pytest.mark.parametrize("dx_mm", [100, 50])
def test_every_leg_mask_is_its_footfalls_walkable_one_by_one(dx_mm: int):
    rng = np.random.default_rng(7 + dx_mm)
    nx, ny, nz = 1500 // dx_mm, 1000 // dx_mm, 2400 // dx_mm
    solid = np.zeros((nx, ny, nz), dtype=np.bool_)
    solid[:, :, : 400 // dx_mm] = (rng.random((nx, ny)) < 0.85)[:, :, None]  # a floor with holes
    solid |= rng.random((nx, ny, nz)) < 0.005
    s = Solids.of(solid, dx_mm * 1000)
    # A step of 150 mm passes every leg's neighbour, so no leg has a footfall between nodes: its legs are the free
    # neighbours alone (a posture's step may be anything below its radius, bodies.md §3.2).
    for c, stride in ((Cylinder(120, 1800), 140), (Cylinder(120, 1800), 70), (Cylinder(120, 1800), 45),
                      (Cylinder(250, 1800), 150)):  # fmt: skip
        grid = WalkGrid.build(s, 400, c, stride=stride, tally=WalkTally())
        want = reference_legs(s, 400, c, stride)
        assert np.array_equal(grid.legs, want), (dx_mm, stride)
        assert not want.all(), (dx_mm, stride)  # the holes close some legs, so the comparison can fail
