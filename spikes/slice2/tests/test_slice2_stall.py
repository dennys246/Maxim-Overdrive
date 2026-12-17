"""The vendor's stall as a fuel object, lit by the dumpster's fire within its distance band at a margin (§3.1, §5).

The band's outer bound is a closed form: a skin heated by a steady flux ``q`` settles where its absorbed radiation
equals its losses, so it can reach the ignition temperature ``T_i`` only if

    ε q ≥ h (T_i - T_a) + ε sigma (T_i⁴ - T_a⁴)

and the point-source flux at the fire's peak falls to that critical ``q_c`` at ``r_c = √(χ P_peak / (4 π q_c))``. No
flux in a real burn exceeds the peak's, and the skin's rate falls as it warms, so nothing beyond ``r_c`` ever lights.
Inside it the skin lags the growing and decaying fire, so the real edge is nearer (measured 2026-12-17: 0.96 m lights,
0.98 m doesn't). The stall stands inside the edge at a margin of half a 0.2 m cell, the error of a box authored on
whole cells: moved out by that much it still lights.
"""

import dataclasses
import math
import os

import pytest
from slice2_quiet import quiet
from slice2_server import alley, config
from slice2_server.fire import KELVIN, STEFAN_BOLTZMANN, Fire, Point, nearest_point
from slice2_server.intents import Kindle
from slice2_server.sim import Sim

C = config.load()
HALF_CELL_M = 0.1
# No douse: the vendor's one charge would put the young dumpster fire out before it could reach the stall, and the
# AI's alley head would too.
NO_DOUSE = dataclasses.replace(
    quiet(C), npc=dataclasses.replace(C.npc, vendor=dataclasses.replace(C.npc.vendor, charges=0))
)


def open_air(source: str, a: Point, b: Point, target: str | None) -> bool:
    return True


def _critical_distance_m(sim: Sim) -> float:
    p, dumpster, stall = C.fuel.fire, sim.fire.fuels["dumpster"], sim.fire.fuels["stall"]
    ti, ta = stall.material.ignition_c + KELVIN, p.ambient_c + KELVIN
    q_c = (p.skin_h_w_m2k * (ti - ta) + p.emissivity * STEFAN_BOLTZMANN * (ti**4 - ta**4)) / p.emissivity
    return math.sqrt(p.radiant_fraction * dumpster.peak_power_w() / (4.0 * math.pi * q_c))


def _stall_distance_m(sim: Sim) -> float:
    fuels = sim.fire.fuels
    return math.dist(nearest_point(fuels["stall"].bounds, fuels["dumpster"].centroid), fuels["dumpster"].centroid)


def _lights_when_moved_east(by_m: float) -> bool:
    """Burn the dumpster out in open air with the stall moved ``by_m`` east; whether the stall lit."""
    fuels = Sim(C).fire.fuels
    (x0, y0, z0), (x1, y1, z1) = fuels["stall"].bounds
    fuels["stall"] = dataclasses.replace(fuels["stall"], bounds=((x0 + by_m, y0, z0), (x1 + by_m, y1, z1)))
    fire = Fire(C.fuel.fire, {k: fuels[k] for k in ("dumpster", "stall")}, sight=open_air)
    assert fire.kindle("dumpster") is None
    while not fire.fuels["dumpster"].burnt_out:
        fire.step(0.1)
        if fire.fuels["stall"].burning:
            return True
    return False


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


def test_nothing_beyond_the_bound_lights_and_the_stall_lights_at_a_margin() -> None:
    sim = Sim(C)
    past_the_bound = _critical_distance_m(sim) - _stall_distance_m(sim)
    assert not _lights_when_moved_east(past_the_bound), "the closed form is an upper bound"
    assert _lights_when_moved_east(HALF_CELL_M), "half a cell further out, the stall still lights"
    assert _lights_when_moved_east(0.0)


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
    assert 900 < lit_at < 1500, f"lit at tick {lit_at}: the open-air burn lights it near 119 s"
