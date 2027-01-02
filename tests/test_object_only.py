"""Step 6.0b PR (3): object-only regions (fire_solid §2, O215) and how a fuel object owns strike points (O299).

An object-only region has no cells and a fuel object's row. Acts and readings stay on cells until sub-cell solids, so
each v0 act on one is refused at stage 2 and each reading is refused, never a 0.0 or a NaN that reads as a measurement;
the membrane builds it nothing (each builder's refusal is tested in the file its gate row names: delta N4), and
``kindle`` never targets it, nor a point inside it, until 6.1b (owner, 2027-01-01; review E1, T3). A fuel object owns a
strike point by its actual shape, a rod by its cylinder, so a strike into the corner of a rod's box, in front of the
wall it stands against, is a strike on the wall.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Callable, Mapping
from types import MappingProxyType
from typing import Any

import numpy as np
import pytest

from simcore.adapters.sem.bridge import region_parts
from simcore.core import acts, fuel
from simcore.core.config import T3
from simcore.core.frames import QUANTITIES, Frame
from simcore.core.fuel_geometry import holds_m, holds_um
from simcore.core.fuel_rows import BURNT_OUT
from simcore.core.intents import Action, Extinguish, Ignite, Strike, parse_action
from simcore.core.kindle import target
from simcore.core.overlap import Box, Cylinder
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.regions import Region
from simcore.core.scene import constructing
from simcore.core.simulation import Simulation
from tests._cells import paint
from tests._fuel import SIX_STICKS, fuelled_sim, rod
from tests._log import act as body_act
from tests._log import join
from tests._sim import SteppingPort, act, world_of

# A board lying on the floor, clear of the rod and the walls: a slab's shape is its box.
BOARD = {"kind": "slab", "recipe": "board_like", "region": "board", "origin_m": [4.0, 1.5, 0.4],
         "length_axis": [1, 0, 0], "width_axis": [0, 1, 0], "length_m": 0.5, "width_m": 0.2,
         "thickness_m": 0.02}  # fmt: skip
# A dowel whose radius and centre are exact binary fractions (1/64 m), so a point on its curved side is exactly on it.
DOWEL = {"kind": "rod", "recipe": "stick_like", "region": "dowel", "origin_m": [3.0, 2.0, 0.4], "axis": [0, 0, 1],
         "length_m": 0.5, "radius_m": 0.015625}  # fmt: skip
CORNER = (1.982, 0.403, 0.6)  # in the rod's box, 3 mm in front of the wall, 24.7 mm from the rod's axis: not the rod's
IN_ROD = (2.0, 0.403, 0.6)  # 3 mm in front of the wall, 17 mm from the rod's axis: the rod's


def _sim() -> Simulation:
    return fuelled_sim([rod(), BOARD, DOWEL])


def _strike_at(sim: Simulation, point: tuple[float, float, float]) -> Action:
    return parse_action("strike", {"energy_j": 1.0, "point_m": list(point)}, sim.limits, tick_us=T3.tick_us)


def test_a_fuel_objects_region_is_object_only_in_every_frame() -> None:
    sim = _sim()
    assert sim.frames.latest.object_only == {"rod", "board", "dowel"}  # frame 0, at construction
    act(sim, "crate", Strike(1.0, sim.limits.default_sigma_m, None))
    assert sim.frames.latest.tick == 1
    assert sim.frames.latest.object_only == {"rod", "board", "dowel"}  # a tick's frame


def test_every_act_on_an_object_only_region_is_refused_at_stage_2_and_changes_nothing() -> None:
    sim = _sim()
    for action in (Strike(1.0, sim.limits.default_sigma_m, None), Ignite(1.0, 0.3), Extinguish()):
        before = world_of(sim).grid.temperature.copy(), dict(world_of(sim).sources)
        out = act(sim, "rod", action)
        assert (out.success, out.code) == (False, RefusalCode.OBJECT_ONLY_REGION), action
        assert np.array_equal(before[0], world_of(sim).grid.temperature)
        assert before[1] == dict(world_of(sim).sources)


def test_every_reading_of_an_object_only_region_is_refused_and_a_cell_regions_is_not() -> None:
    frame = _sim().frames.latest
    for quantity in QUANTITIES:
        with pytest.raises(Refused, match="is a fuel object") as refused:
            frame.reading("board", quantity)
        assert refused.value.code is RefusalCode.OBJECT_ONLY_REGION
        assert isinstance(refused.value, ValueError)  # the frame's one exception type
        frame.reading("crate", quantity)  # a cell region reads as before


def test_a_checkpoint_restores_a_frame_with_its_object_only_regions() -> None:
    sim = _sim()
    act(sim, "crate", Strike(1.0, sim.limits.default_sigma_m, None))
    restored = Simulation.restore(sim.checkpoint(), tables={})
    assert restored.frames.latest.object_only == {"rod", "board", "dowel"}


def _swapped(regions: Mapping[str, Region], a: str, b: str) -> Mapping[str, Region]:
    """``regions`` with the ids of ``a`` and ``b`` exchanged."""
    out = dict(regions)
    out[a], out[b] = (
        dataclasses.replace(regions[a], id=regions[b].id),
        dataclasses.replace(regions[b], id=regions[a].id),
    )
    return MappingProxyType(out)


@pytest.mark.parametrize(
    ("forge", "error", "match"),
    [
        pytest.param(
            lambda f: {"object_only": frozenset({"board", "dowel"})},
            ValueError,
            "other object-only regions than its fuel store",
            id="a name dropped",  # delta 2, DW2-1: the rod would read 0.0
        ),
        pytest.param(
            lambda f: {"object_only": set(f.object_only)}, TypeError, "are a frozenset", id="a set"
        ),  # delta 2, DW2-4
        pytest.param(
            lambda f: {
                "cells": dataclasses.replace(f.cells, regions=_swapped(f.cells.regions, "rod", "floor")),
                "object_only": frozenset({"floor", "board", "dowel"}),
            },
            ValueError,
            "other than its grid does",
            id="ids swapped with the names",  # delta 2, S-1: the rod would read 1.0
        ),
    ],
)
def test_a_restore_refuses_a_frame_whose_object_only_regions_are_not_its_worlds(
    forge: Callable[[Frame], dict[str, Any]], error: type[Exception], match: str
) -> None:
    """The frame is undigested (fire_solid §2), so restore holds its region table to the grid's and its object-only
    names to the fuel store, in either direction, or a forged checkpoint reads an object as a cell region."""
    checkpoint = _sim().checkpoint()
    forged = dataclasses.replace(checkpoint, frame=dataclasses.replace(checkpoint.frame, **forge(checkpoint.frame)))
    with pytest.raises(error, match=match):
        Simulation.restore(forged, tables={})


def test_the_instruments_and_affordances_keep_their_cell_meaning() -> None:
    """fire_solid §2 and §6 (the instrument pin): objects add no quantity and no affordance. An object quantity, when
    needed, is a new name and a lab instrument under `tests/`, never a `QUANTITIES` entry (F1)."""
    assert dict(QUANTITIES) == {
        "integrity": "ratio", "temperature_max": "celsius", "temperature_mean": "celsius", "breached": "flag"
    }  # fmt: skip
    sim = _sim()
    _, modulators = region_parts(SteppingPort(sim), sim.frames, "crate")
    affordances = modulators["structure"].affordances
    assert set(affordances) == {"strike"}
    assert set(affordances["strike"].params) == {"energy_j", "sigma_m", "point_m"}


def test_a_burnt_out_objects_region_stays_object_only() -> None:
    world = world_of(_sim())
    tables = world.fuel.tables
    burnt = np.full_like(tables.objects["state"], BURNT_OUT)
    burnt_out = dataclasses.replace(tables, objects={**tables.objects, "state": burnt})
    assert fuel.object_only(burnt_out, world.grid.regions) == {"rod", "board", "dowel"}


def test_a_gone_region_is_not_object_only_and_stays_region_gone() -> None:
    sim = _sim()
    grid = world_of(sim).grid
    with constructing(grid):  # a later paint takes every cell, before the first tick
        paint(grid, grid.regions["crate"].cells, "air")
    assert "crate" not in fuel.object_only(world_of(sim).fuel.tables, grid.regions)
    out = act(sim, "crate", Strike(1.0, sim.limits.default_sigma_m, None))
    assert (out.success, out.code) == (False, RefusalCode.REGION_GONE)


def test_a_rod_owns_strike_points_by_its_cylinder_not_its_box() -> None:
    """O299: a strike in front of the wall, inside the rod's box but outside its cylinder, is a strike on the wall; one
    inside the cylinder belongs to the rod, so it is not the wall's. By the rod's box, both would be refused."""
    sim = _sim()
    assert act(sim, "wall_south", _strike_at(sim, CORNER)).success
    out = act(sim, "wall_south", _strike_at(sim, IN_ROD))
    assert (out.success, out.code) == (False, RefusalCode.NOT_ON_REGION)


def test_an_object_holds_a_point_by_its_shape_surface_included() -> None:
    world = world_of(_sim())
    tables, regions = world.fuel.tables, world.grid.regions
    rod, board, crate = regions["rod"].id, regions["board"].id, regions["crate"].id
    assert fuel.object_holds(tables, rod, IN_ROD) is True
    assert fuel.object_holds(tables, rod, CORNER) is False
    assert fuel.object_holds(tables, rod, (2.0, 0.42, 0.9)) is True  # its flat top end: surface included, exactly
    assert fuel.object_holds(tables, rod, (2.0, 0.42, 0.90001)) is False  # past its top end
    # Its curved side is judged to within the float rounding of a squared distance: 0.44 - 0.42 squares to just over
    # 0.02 squared, so a point on the side itself may fall either way; a micrometre either side of it does not.
    assert fuel.object_holds(tables, rod, (2.0, 0.439999, 0.6)) is True
    assert fuel.object_holds(tables, rod, (2.0, 0.440001, 0.6)) is False
    assert fuel.object_holds(tables, board, (4.5, 1.7, 0.42)) is True  # a slab's far corner: its box
    assert fuel.object_holds(tables, board, (4.5, 1.70001, 0.42)) is False
    assert fuel.object_holds(tables, crate, (6.3, 2.9, 0.7)) is None  # a cell region has no object row
    dowel = regions["dowel"].id  # its curved side, exactly: 0.015625 squared on both sides of the comparison
    assert fuel.object_holds(tables, dowel, (3.015625, 2.0, 0.6)) is True
    assert fuel.object_holds(tables, dowel, (3.0, 1.984375, 0.6)) is True
    assert fuel.object_holds(tables, dowel, (3.015626, 2.0, 0.6)) is False
    assert fuel.object_holds(tables, rod, (2.0, 1e200, 0.6)) is False  # squares to inf: no overflow error (Trust)


def test_a_shape_holds_a_point_on_either_axis_sign_and_never_overflows() -> None:
    """``fuel_geometry.holds_m`` on the overlap test's shapes, in whole micrometres: a box by its intervals, a cylinder
    by its span and disc, a huge coordinate refused by comparison, never by an error."""
    box = Box(((0, 1_000_000), (-500_000, 0), (0, 20_000)))
    assert holds_m(box, (1.0, -0.5, 0.0)) is True  # a corner, surface included
    assert holds_m(box, (1.000001, -0.25, 0.01)) is False
    rod = Cylinder(0, (-300_000, 0), (0, 0), 15_625)  # along x, from -0.3 m to its origin
    assert holds_m(rod, (-0.3, 0.015625, 0.0)) is True  # its far end's rim, exactly
    assert holds_m(rod, (-0.300001, 0.0, 0.0)) is False
    assert holds_m(rod, (-0.1, 0.0112, 0.0112)) is False  # in its box's corner, 15.84 mm from its axis
    assert holds_m(rod, (-0.1, 1e300, 0.0)) is False


def test_a_shape_holds_a_micrometre_point_exactly_on_its_surface() -> None:
    """holds_um (delta 4, SF1): in integers the rod's side at 0.44 m is on it; holds_m's floats put it outside."""
    rod_shape = Cylinder(2, (400_000, 900_000), (2_000_000, 420_000), 20_000)
    assert holds_um(rod_shape, (2_000_000, 440_000, 600_000)) is True
    assert holds_m(rod_shape, (2.0, 0.44, 0.6)) is False  # 0.44 - 0.42 rounds above 0.02 (O299 point 8)
    assert holds_um(rod_shape, (2_016_000, 432_000, 600_000)) is True  # 16² + 12² = 20²
    assert holds_um(rod_shape, (2_000_000, 440_001, 600_000)) is False
    assert holds_um(rod_shape, (2_000_000, 420_000, 900_001)) is False  # past its top
    assert holds_um(rod_shape, (2_000_000, 420_000, 900_000)) is True  # on its top face (delta 5, SF1)
    along_x = Cylinder(0, (-300_000, 0), (-50_000, 7_000), 5_000)
    assert holds_um(along_x, (-300_000, -53_000, 11_000)) is True  # 3² + 4² = 5², on its far end's rim
    assert holds_um(along_x, (-300_001, -50_000, 7_000)) is False
    along_y = Cylinder(1, (0, 100_000), (-3_000, 4_000), 5_000)
    assert holds_um(along_y, (0, 50_000, 0)) is True
    assert holds_um(along_y, (1, 50_000, 0)) is False
    slab = Box(((0, 500_000), (0, 200_000), (400_000, 420_000)))
    assert holds_um(slab, (500_000, 200_000, 420_000)) is True  # a corner
    assert holds_um(slab, (500_001, 0, 400_000)) is False


# 50 mm off the rod's box face (y = 0.44 m) and 90 mm off the wall's (y = 0.40 m): 5b's box rule alone names the rod
# here, and nothing else (the review's T3).
BESIDE_ROD = (2000, 490, 600)
INTO_ROD = (2000, 430, 600)  # inside the rod's cylinder, 30 mm off the wall: ambiguous by boxes
ON_ROD = (2000, 440, 600)  # on the rod's curved side, exactly: judged in whole micrometres (delta 4, SF1)
ROD_RIM = (2016, 432, 600)  # on its side too: 16² + 12² = 20²
ROD_CORNER = (1982, 403, 600)  # in the rod's box, 24.7 mm from its axis: not the rod's, 3 mm off the wall


def test_a_kindle_never_targets_an_object_only_region() -> None:
    sim = fuelled_sim([rod()])
    regions, objects = world_of(sim).grid.regions, sim.frames.latest.object_only
    assert target(regions, BESIDE_ROD, object_only=()) == ["rod"]  # the box rule alone
    assert target(regions, BESIDE_ROD, object_only=objects) == []
    assert target(regions, INTO_ROD, object_only=()) == ["rod", "wall_south"]
    assert target(regions, INTO_ROD, object_only=objects) == ["wall_south"]  # the act refuses it first (below)
    tables = world_of(sim).fuel.tables
    assert fuel.object_shape(tables, regions["rod"].id) == Cylinder(2, (400_000, 900_000), (2_000_000, 420_000), 20_000)
    assert fuel.object_shape(tables, regions["wall_south"].id) is None  # a cell region: no object row


@pytest.mark.parametrize("fuel_entries", [[rod(), BOARD, DOWEL], SIX_STICKS], ids=["rod, board, dowel", "six sticks"])
def test_object_shapes_names_every_object_only_region_with_its_own_shape(fuel_entries: list[dict[str, object]]) -> None:
    """``fuel.object_shapes`` (delta 5, NIT 1; delta 6, N3): exactly the object-only regions, in name order, each with
    the shape ``object_shape`` gives its region."""
    sim = fuelled_sim(fuel_entries)
    regions, tables = world_of(sim).grid.regions, world_of(sim).fuel.tables
    shapes = fuel.object_shapes(tables, regions)
    assert list(shapes) == sorted(sim.frames.latest.object_only)
    assert len(shapes) == len(fuel_entries)
    for name, shape in shapes.items():
        assert shape == fuel.object_shape(tables, regions[name].id), name


def _crouched_beside_the_rod() -> Simulation:
    sim = fuelled_sim([rod()])
    assert sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes[0].success
    assert sim.step([body_act(acts.MoveTo((2000, 800)), tick=sim.tick, seq=1)]).outcomes[0].success
    for _ in range(60):
        if any(e.kind == "arrived" for e in sim.frames.latest.bodies.events):
            break
        sim.step([])
    else:
        raise AssertionError("the runner never arrived")
    assert sim.step([body_act(acts.Posture("crouch"), tick=sim.tick, seq=2)]).outcomes[0].success  # in reach of it
    return sim


@pytest.mark.parametrize(
    ("point", "code"),
    [
        pytest.param(BESIDE_ROD, RefusalCode.NOT_ON_SURFACE, id="beside the rod: no cell surface"),
        pytest.param(INTO_ROD, RefusalCode.OBJECT_ONLY_REGION, id="into the rod: refused, not the wall behind it"),
        pytest.param(ON_ROD, RefusalCode.OBJECT_ONLY_REGION, id="on the rod's side"),
        pytest.param(ROD_RIM, RefusalCode.OBJECT_ONLY_REGION, id="on the rod's side, off its axes"),
    ],
)
def test_a_kindle_at_or_into_a_fuel_object_lights_nothing(point: tuple[int, int, int], code: RefusalCode) -> None:
    """fire_solid §2 (owner, 2027-01-01): until 6.1b, a kindle lights no object, and one aimed into an object's shape
    is refused, never passed to the cell region behind it (delta 3, NIT 1)."""
    sim = _crouched_beside_the_rod()
    sources, ready = dict(world_of(sim).sources), dict(sim._body.pilots.ready)
    (out,) = sim.step([body_act(acts.Kindle(point, 30), tick=sim.tick, seq=3)]).outcomes
    assert (out.success, out.code, out.region) == (False, code, None)
    assert len(sim.frames.latest.bodies.pilots["actor_id"]) == 0
    assert (dict(world_of(sim).sources), dict(sim._body.pilots.ready)) == (sources, ready)  # no restrike wait (NIT 2)


def test_a_kindle_in_a_rods_box_but_off_its_shape_lights_the_wall() -> None:
    """O299: the object holds points by its shape, so its box's corner, in front of the wall, is the wall's."""
    sim = _crouched_beside_the_rod()
    (out,) = sim.step([body_act(acts.Kindle(ROD_CORNER, 30), tick=sim.tick, seq=3)]).outcomes
    assert (out.success, out.region) == (True, "wall_south")
