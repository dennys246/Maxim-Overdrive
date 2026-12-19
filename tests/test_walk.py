"""Walking's geometry on small hand-built grids (`tile_and_client.md` §2.3; `simcore.core.walk`): the walk grid's A*,
a blocked target's nearest free node, sliding and where an item rests. Each answer here is worked by hand, which a
scene's would not be.
"""

from __future__ import annotations

import itertools

import numpy as np
import pytest

from simcore.core.walk import Cylinder, Solids, WalkGrid, centre, octile, rest_z, slide


def _open(nx: int, ny: int) -> np.ndarray:
    return np.ones((nx, ny), dtype=np.bool_)


def test_a_star_takes_the_octile_shortest_path_across_an_open_grid():
    grid = WalkGrid(_open(6, 6))
    path = grid.astar((0, 0), (5, 3))
    assert path is not None
    assert (path[0], path[-1]) == ((0, 0), (5, 3))
    cost = sum(14 if abs(a[0] - b[0]) and abs(a[1] - b[1]) else 10 for a, b in itertools.pairwise(path))
    assert cost == octile((0, 0), (5, 3)) == 3 * 14 + 2 * 10


def test_a_star_goes_round_a_wall_through_its_gap_and_never_cuts_a_corner():
    free = _open(7, 7)
    free[3, :] = False
    free[3, 6] = True  # the wall's one gap, at its far end
    path = WalkGrid(free).astar((0, 0), (6, 0))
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
    assert WalkGrid(free).astar((0, 0), (1, 1)) is None


def test_a_walled_off_goal_has_no_path():
    free = _open(5, 5)
    free[2, :] = False
    assert WalkGrid(free).astar((0, 2), (4, 2)) is None


def test_a_blocked_target_stands_in_for_the_nearest_free_node_within_0_3_m_or_none():
    free = np.zeros((9, 9), dtype=np.bool_)
    free[6, 4] = True  # 200 mm east of node (4, 4)'s centre
    free[4, 8] = True  # 400 mm north: past 0.3 m
    grid = WalkGrid(free)
    x, y = centre((4, 4))
    assert grid.nearest_free(x, y) == (6, 4)
    free[6, 4] = False
    assert WalkGrid(free).nearest_free(x, y) is None
    assert grid.nearest_free(-5000, -5000) is None  # far outside: its window is clamped, nothing free within reach


def test_a_node_of_a_point_outside_the_grid_is_its_nearest_edge_node():
    grid = WalkGrid(_open(3, 4))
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
