"""The vendor's stall as a fuel object, lit by the dumpster's fire within its distance band at a margin (§3.1, §5).

The band's outer bound is a closed form: a skin heated by a steady flux ``q`` settles where its absorbed radiation
equals its losses, so it can reach the ignition temperature ``T_i`` only if

    ε q ≥ h (T_i - T_a) + ε sigma (T_i⁴ - T_a⁴)

and the point-source flux at the fire's peak falls to that critical ``q_c`` at ``r_c = √(χ P_peak / (4 π q_c))``. No
flux in a real burn exceeds the peak's, and the skin's rate falls as it warms, so nothing beyond ``r_c`` ever lights.
Inside it, the real edge is nearer, for two reasons (measured 2026-12-17; the week 2 review's WP6). First, the
dumpster never reaches its listed peak: it burns fuel while it grows, so its largest power is 412 kW, 96% of the
428 kW peak, which puts the bound at 1.056 m. Second, the skin lags the growing and decaying fire. The real edge is
0.9616 m, and it moves 0.1 mm between time steps of 0.1 s and 0.01 s. The stall stands 0.16 m inside it. That margin
is a design margin against the gamey tunables, from their measured spread: ±10% in the radiant fraction moves the
edge ±5 cm, and an ambient of 10 to 35 C moves it -0.9 to +1.4 cm. The stall lights at the worst corner of both.
"""

import dataclasses
import math
import os

import pytest
from slice2_quiet import quiet
from slice2_server import alley, config
from slice2_server.fire import KELVIN, STEFAN_BOLTZMANN, Fire, FireParams, Point, nearest_point
from slice2_server.intents import Kindle
from slice2_server.sim import Sim

C = config.load()
EDGE_MOVED_M = 0.16158  # the edge's distance east of the stall as placed, by a 14-step bisection (0.96158 m)
# The edge test's half-width: ten times the 0.1 mm the edge moves from 0.1 s to 0.01 s steps, the scheme's error. A
# 5% error in the skin's absorbed flux moves the edge 5 cm, which this catches (Physics WP2).
EDGE_BAND_M = 0.001
# No douse: the vendor's one charge would put the young dumpster fire out before it could reach the stall, and the
# AI's alley head would too.
NO_DOUSE = dataclasses.replace(
    quiet(C), npc=dataclasses.replace(C.npc, vendor=dataclasses.replace(C.npc.vendor, charges=0))
)


def open_air(source: str, a: Point, b: Point, target: str | None) -> bool:
    return True


def _critical_distance_m(sim: Sim) -> float:
    p, dumpster = C.fuel.fire, sim.fire.fuels["dumpster"]
    q_c = sim.fire.critical_flux_w_m2("stall")
    return math.sqrt(p.radiant_fraction * dumpster.peak_power_w() / (4.0 * math.pi * q_c))


def test_the_critical_flux_holds_the_skin_at_its_ignition_temperature() -> None:
    # Physics WP1: the method, not a copy of its formula. At the ignition temperature the skin neither warms nor cools
    # under q_c, and cools under any less.
    fire = Sim(C).fire
    stall = fire.fuels["stall"]
    p = C.fuel.fire
    ti, ta = stall.material.ignition_c + KELVIN, p.ambient_c + KELVIN
    losses = p.skin_h_w_m2k * (ti - ta) + p.emissivity * STEFAN_BOLTZMANN * (ti**4 - ta**4)
    q_c = fire.critical_flux_w_m2("stall")
    assert q_c == pytest.approx(losses / p.emissivity, rel=1e-12)
    stall.skin_c = stall.material.ignition_c
    assert fire._skin_rate(stall, q_c) == pytest.approx(0.0, abs=1e-12)
    assert fire._skin_rate(stall, 0.99 * q_c) < 0.0


def _stall_distance_m(sim: Sim) -> float:
    fuels = sim.fire.fuels
    return math.dist(nearest_point(fuels["stall"].bounds, fuels["dumpster"].centroid), fuels["dumpster"].centroid)


def _open_air_ignition_tick(by_m: float, params: FireParams = C.fuel.fire) -> int | None:
    """Burn the dumpster out in open air with the stall moved ``by_m`` east: the tick the stall lit, or None."""
    fuels = Sim(C).fire.fuels
    (x0, y0, z0), (x1, y1, z1) = fuels["stall"].bounds
    fuels["stall"] = dataclasses.replace(fuels["stall"], bounds=((x0 + by_m, y0, z0), (x1 + by_m, y1, z1)))
    fire = Fire(params, {k: fuels[k] for k in ("dumpster", "stall")}, sight=open_air)
    assert fire.kindle("dumpster") is None
    tick = 0
    while not fire.fuels["dumpster"].burnt_out:
        fire.step(0.1)
        tick += 1
        if fire.fuels["stall"].burning:
            return tick
    return None


def _lights_when_moved_east(by_m: float, params: FireParams = C.fuel.fire) -> bool:
    return _open_air_ignition_tick(by_m, params) is not None


def test_the_stall_is_a_fuel_object_within_the_action_limits() -> None:
    sim = Sim(C)
    stall = sim.fire.fuels["stall"]
    assert stall.bounds == (alley.STALL_MIN_M, alley.STALL_MAX_M)
    assert 0.0 < stall.peak_power_w() <= 500e3  # the action limits' cap (C3)


def test_the_stall_stands_inside_the_closed_form_bound() -> None:
    sim = Sim(C)
    r_c, r = _critical_distance_m(sim), _stall_distance_m(sim)
    assert 1.0 < r_c < 1.2, "a precondition: the shipped constants give about 1.08 m"
    assert r < r_c


def test_nothing_beyond_the_bound_lights() -> None:
    sim = Sim(C)
    assert not _lights_when_moved_east(_critical_distance_m(sim) - _stall_distance_m(sim)), "an upper bound"


def test_the_edge_is_where_it_was_measured() -> None:
    assert _lights_when_moved_east(EDGE_MOVED_M - EDGE_BAND_M)
    assert not _lights_when_moved_east(EDGE_MOVED_M + EDGE_BAND_M)


@pytest.mark.parametrize(("chi_scale", "ambient_c"), [(0.9, 10.0), (0.9, 35.0), (1.0, 10.0)])
def test_the_stall_lights_across_the_tunables_spread(chi_scale: float, ambient_c: float) -> None:
    # Physics WP3: the margin's bar, from the spread of the two gamey tunables the edge depends on.
    p = C.fuel.fire
    params = dataclasses.replace(p, radiant_fraction=p.radiant_fraction * chi_scale, ambient_c=ambient_c)
    assert _lights_when_moved_east(0.0, params)


def test_the_dumpster_to_stall_ray_clears_by_a_cell() -> None:
    # Round 1's PN3: the stall's ignition rests on one ray, so it must not graze a corner. The ray moved a cell
    # (0.2 m) any way across it still clears.
    sim = Sim(C)
    dumpster, stall = sim.fire.fuels["dumpster"], sim.fire.fuels["stall"]
    a, b = dumpster.centroid, nearest_point(stall.bounds, dumpster.centroid)
    assert sim._sight("dumpster", a, b, "stall"), "a precondition: the ray itself clears"
    for dy, dz in ((0.2, 0.0), (-0.2, 0.0), (0.0, 0.2), (0.0, -0.2)):
        moved = ((a[0], a[1] + dy, a[2] + dz), (b[0], b[1] + dy, b[2] + dz))
        assert sim._sight("dumpster", *moved, "stall"), (dy, dz)


# About 5 s of the real simulation, so slow (CLAUDE.md, Testing); the gate sets the tier variable, so it runs there.
@pytest.mark.slow
@pytest.mark.skipif(
    not os.environ.get("MAXIM_OVERDRIVE_ALL_TIERS"), reason="a 5 s run; set MAXIM_OVERDRIVE_ALL_TIERS=1"
)
def test_in_the_alley_the_dumpster_lights_the_stall_through_its_line_of_sight() -> None:
    sim = Sim(NO_DOUSE)
    sim.body = dataclasses.replace(sim.body, x=2.8, y=1.5, yaw=math.pi / 2)  # south of the dumpster, facing it
    events = sim.step([Kindle()])
    assert {"type": "event", "what": "kindle", "region": "dumpster", "ok": True, "error": None} in events
    lit_at = next(
        (
            t
            for t in range(1, 2000)
            if any(e.get("what") == "ignited" and e.get("region") == "stall" for e in sim.step([]))
        ),
        None,
    )
    assert lit_at is not None, "the stall lit within 200 s of the dumpster"
    open_air_tick = _open_air_ignition_tick(0.0)
    assert open_air_tick is not None
    # Within a tick of the open-air burn (Physics WP7): its ray clears, so the alley changes nothing.
    assert abs(lit_at - open_air_tick) <= 1, (lit_at, open_air_tick)
