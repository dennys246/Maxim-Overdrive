"""Radiation's line of sight (plan §3.3, §5): the cell walk, what stops a ray, and open air unchanged."""

import itertools
import math

import numpy as np
import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st
from slice2_server import config, los
from slice2_server.fire import point_flux
from slice2_server.sim import Sim

from maxim_overdrive import data

TABLE = data.materials()
AIR, WOOD, GLASS = (TABLE.by_name[name].id for name in ("air", "wood", "glass"))
DX, SHAPE = 0.2, (10, 10, 10)
coordinate = st.floats(min_value=0.01, max_value=1.99, allow_nan=False)
point = st.tuples(coordinate, coordinate, coordinate)


@settings(max_examples=300, deadline=None, derandomize=True)
@given(point, point)
@example((1.0, 1.0, 1.0), (1.0, 1.0, 1.6))  # found by this test: the last crossing rounded past 1 and stopped short
def test_the_walk_steps_face_to_face_from_the_start_cell_to_the_end_cell(a, b) -> None:
    cells = list(los.cells_on_segment(a, b, DX, SHAPE))
    assert cells[0] == tuple(math.floor(c / DX) for c in a)
    assert cells[-1] == tuple(math.floor(c / DX) for c in b)
    for here, there in itertools.pairwise(cells):
        assert sum(abs(i - j) for i, j in zip(here, there, strict=True)) == 1, "face neighbours only"


@settings(max_examples=300, deadline=None, derandomize=True)
@given(point, point)
def test_the_walk_visits_every_cell_the_segment_passes_through(a, b) -> None:
    # Dense samples along the segment, away from cell boundaries (where either side is right), all land in the walk.
    walked = set(los.cells_on_segment(a, b, DX, SHAPE))
    for t in np.linspace(0.0, 1.0, 2001):
        p = [a[i] + t * (b[i] - a[i]) for i in range(3)]
        if all(min(c / DX % 1.0, 1.0 - c / DX % 1.0) > 1e-6 for c in p):
            assert tuple(math.floor(c / DX) for c in p) in walked


def _grid(wall_material: int) -> tuple[np.ndarray, np.ndarray]:
    material, region = np.zeros(SHAPE, np.uint8), np.zeros(SHAPE, np.uint16)
    material[5, :, :], region[5, :, :] = wall_material, 7  # a wall across x = 1.0-1.2 m, region 7
    material[0, 0, 0], region[0, 0, 0] = WOOD, 3  # the source's own cell
    return material, region


@pytest.mark.parametrize(("wall", "sees"), [(AIR, True), (WOOD, False), (GLASS, False)])
def test_a_wall_stops_the_ray_unless_it_passes_and_glass_does_not_for_now(wall: int, sees: bool) -> None:
    material, region = _grid(wall)
    passing = frozenset(TABLE.by_name[name].id for name in los.PASSING)  # the set the sim builds
    assert sees == los.clear(material, region, DX, (0.5, 0.1, 0.1), (1.9, 0.5, 0.5), passing=passing, own=frozenset())


def test_the_source_and_targets_own_cells_never_block() -> None:
    material, region = _grid(WOOD)
    a, b = (0.1, 0.1, 0.1), (1.1, 0.5, 0.5)  # from inside the source to a point on the wall
    assert not los.clear(material, region, DX, a, b, passing=frozenset({AIR}), own=frozenset())
    assert los.clear(material, region, DX, a, b, passing=frozenset({AIR}), own=frozenset({3, 7}))


def test_in_the_alley_a_target_behind_the_dumpster_gets_nothing_and_one_in_open_air_the_unchanged_value() -> None:
    sim = Sim(config.load())
    crate = sim.fire.fuels["crate"]
    crate.burning, crate.burning_s = True, 1e6  # fully grown
    radiated = sim.config.fuel.fire.radiant_fraction * crate.power_w()
    hidden, open_air = (2.2, 2.3, 0.7), (2.2, 3.3, 0.7)  # west of the dumpster, in line with the crate; and north of it
    assert sim.fire.flux_at(hidden) == 0.0
    assert sim.fire.flux_at(open_air) == point_flux(radiated, crate.centroid, open_air)
    assert sim.fire.flux_at(open_air) > 0.0
