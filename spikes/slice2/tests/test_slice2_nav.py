"""The vendor's way around the alley (O199): the flow field's floor is collision's, every square of it reaches each
place the vendor goes, and a body walking the field from anywhere on the floor gets there. Session 1's vendor, steering
straight, stood pinned against the dumpster for over 100 s while it fled (``playtests.md``)."""

import math
import os

import numpy as np
import pytest
from slice2_server import config, nav
from slice2_server.body import Body, Cells, blocked, step
from slice2_server.npc import Way, _go
from slice2_server.sim import Sim

C = config.load()
P = C.npc.vendor
SIM = Sim(C)
CELLS = Cells(SIM.frame.solid, SIM.frame.dx_m)
FEET = SIM.vendor.feet_z
FREE = nav.standable(CELLS, FEET, C.body)
DUMPSTER = (2.6, 2.0, 3.4, 2.6)
PLACES = {
    "stall": (P.stall_x, P.stall_y),
    "mouth": (P.safe_x, P.safe_y),
    "far end": (P.safe_end_x, P.safe_end_y),
}


def _centres() -> list[tuple[float, float]]:
    return [((i + 0.5) * CELLS.dx, (j + 0.5) * CELLS.dx) for i, j in zip(*FREE.nonzero(), strict=True)]


def test_a_standable_square_is_one_whose_centre_collision_lets_the_body_stand_on() -> None:
    nx, ny = FREE.shape
    want = np.array([
        [not blocked(CELLS, (i + 0.5) * CELLS.dx, (j + 0.5) * CELLS.dx, FEET, C.body) for j in range(ny)]
        for i in range(nx)
    ])  # fmt: skip
    assert FREE.sum() > 500, "the alley has a floor"
    assert np.array_equal(FREE, want)


@pytest.mark.parametrize("place", PLACES, ids=list(PLACES))
def test_every_standable_square_reaches_each_place_the_vendor_goes(place: str) -> None:
    field = nav.Nav(CELLS, FEET, C.body).field_for(nav.Goal(point=PLACES[place]), (), P.danger_m)
    unreached = [sq for sq in zip(*FREE.nonzero(), strict=True) if field[sq[0]][sq[1]] == nav.UNREACHED]
    assert unreached == []


def _walk(start: tuple[float, float], goal: nav.Goal, fires: tuple[nav.Rect, ...], ticks: int) -> Body:
    """The vendor's body, walking the field at full effort with the real collision, for up to ``ticks`` ticks."""
    me, way = Body(*start, FEET), nav.Nav(CELLS, FEET, C.body)
    for _ in range(ticks):
        command = _go(me, goal, Way(way, fires, P.danger_m), 1.0)
        if command.effort == 0.0:
            break
        step(me, command, CELLS, C.body, SIM.tick_s)
    return me


# About 5 s a place, so slow (CLAUDE.md, Testing), under the tier variable the gate sets.
@pytest.mark.slow
@pytest.mark.skipif(
    not os.environ.get("MAXIM_OVERDRIVE_ALL_TIERS"), reason="a 5 s sweep; set MAXIM_OVERDRIVE_ALL_TIERS=1"
)
@pytest.mark.parametrize("place", PLACES, ids=list(PLACES))
def test_from_anywhere_on_the_floor_the_vendor_walks_to_each_place(place: str) -> None:
    # A sweep of the floor (every ninth standable square), each walk bounded by the alley's length at walking pace
    # twice over: a pinned body never arrives.
    goal = nav.Goal(point=PLACES[place])
    ticks = math.ceil(2 * 12.0 / C.body.walk_speed_m_s / SIM.tick_s)
    stuck = []
    for x, y in _centres()[::9]:
        me = _walk((x, y), goal, (), ticks)
        if math.dist((me.x, me.y), PLACES[place]) > 0.15:
            stuck.append(((x, y), (round(me.x, 2), round(me.y, 2))))
    assert stuck == []


def test_session_1s_pinned_vendor_reaches_the_far_end_around_the_fire() -> None:
    # Where session 1's vendor stood pinned while the dumpster burned; it now goes round, and keeps off the fire.
    me = _walk((3.547, 2.862), nav.Goal(point=PLACES["far end"]), (DUMPSTER,), 400)
    assert math.dist((me.x, me.y), PLACES["far end"]) <= 0.15


def test_a_douse_goal_is_reached_within_reach_of_the_fire() -> None:
    crate = (6.0, 2.6, 6.6, 3.2)
    goal = nav.Goal(rect=crate, within_m=P.douse_reach_m)
    me, way = Body(P.safe_x, P.safe_y, FEET), nav.Nav(CELLS, FEET, C.body)
    for _ in range(300):
        x0, y0, x1, y1 = crate
        if math.hypot(min(max(me.x, x0), x1) - me.x, min(max(me.y, y0), y1) - me.y) <= P.douse_reach_m:
            break
        step(me, _go(me, goal, Way(way, (), P.danger_m), 1.0, arrive_m=0.0), CELLS, C.body, SIM.tick_s)
    else:
        pytest.fail(f"never came within reach: stopped at ({me.x:.2f}, {me.y:.2f})")


def test_the_route_keeps_off_a_burning_fire_when_there_is_a_way_round() -> None:
    # From the mouth to the far end past a burning dumpster: the field's route never enters its danger band where
    # the alley leaves room to pass outside it.
    field = nav.Nav(CELLS, FEET, C.body)
    goal = nav.Goal(point=PLACES["far end"])
    x, y = P.safe_x, P.safe_y
    closest = math.inf
    for _ in range(200):
        wx, wy = field.waypoint(x, y, goal, (DUMPSTER,), P.danger_m)
        d = math.dist((x, y), (wx, wy))
        if d < 1e-6:
            break
        x, y = x + (wx - x) * min(1.0, 0.1 / d), y + (wy - y) * min(1.0, 0.1 / d)
        x0, y0, x1, y1 = DUMPSTER
        closest = min(closest, math.hypot(min(max(x, x0), x1) - x, min(max(y, y0), y1) - y))
    assert math.dist((x, y), PLACES["far end"]) < 0.2
    assert closest > P.danger_m - CELLS.dx, f"passed {closest:.2f} m from the fire"


def test_the_floor_is_worked_out_again_only_when_a_solid_at_body_height_comes_or_goes() -> None:
    field = nav.Nav(CELLS, FEET, C.body)
    first = field.field_for(nav.Goal(point=PLACES["stall"]), (), P.danger_m)
    field.update(Cells(CELLS.solid.copy(), CELLS.dx))
    assert field.field_for(nav.Goal(point=PLACES["stall"]), (), P.danger_m) is first
    overhead = CELLS.solid.copy()
    overhead[30, 10, -1] = True  # above the body's head: no change to the floor
    field.update(Cells(overhead, CELLS.dx))
    assert field.field_for(nav.Goal(point=PLACES["stall"]), (), P.danger_m) is first
    burned = CELLS.solid.copy()
    burned[30:33, 13:16, :] = False  # the crate's columns burned away
    field.update(Cells(burned, CELLS.dx))
    assert field.field_for(nav.Goal(point=PLACES["stall"]), (), P.danger_m) is not first
    assert field.free.sum() > FREE.sum()


def test_with_no_route_the_vendor_heads_straight_for_the_goal() -> None:
    field = nav.Nav(Cells(np.ones_like(CELLS.solid), CELLS.dx), FEET, C.body)
    assert not field.free.any()
    assert field.waypoint(1.0, 2.0, nav.Goal(point=(5.0, 2.0)), (), P.danger_m) == (5.0, 2.0)
    assert field.waypoint(1.0, 2.0, nav.Goal(rect=(6.0, 2.6, 6.6, 3.2), within_m=1.2), (), P.danger_m) == (6.0, 2.6)
