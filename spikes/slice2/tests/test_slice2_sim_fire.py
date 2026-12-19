"""The fire and the body's heat through the real simulation and applier: what reaches the world, not only what the
fire module books."""

import dataclasses

import numpy as np
import pytest
from slice2_server import alley, config
from slice2_server.body import Body, Command
from slice2_server.intents import Kindle, Move
from slice2_server.sim import CHEST_M, Sim
from slice2_server.view import client_state

from maxim_overdrive import data

# The vendor has no extinguisher charge here, so these tests watch the fire and the body, not the vendor dousing it.
_LOADED = config.load()
C = dataclasses.replace(
    _LOADED, npc=dataclasses.replace(_LOADED.npc, vendor=dataclasses.replace(_LOADED.npc.vendor, charges=0))
)
RHO_C = np.zeros(256)
for _id, _m in data.materials().by_id.items():
    RHO_C[_id] = _m.density_kg_m3 * _m.specific_heat_j_kgk


def _energy_j(sim: Sim) -> float:
    f = sim.frame
    return float((RHO_C[f.material] * np.asarray(f.temperature)).sum() * f.dx_m**3)


def _at_the_crate(cfg: config.SliceConfig = C) -> Sim:
    sim = Sim(cfg)
    sim.body = Body(5.4, 2.9, 0.4, yaw=0.0)  # 0.6 m from the crate's west face, facing it
    return sim


def test_the_cells_gain_exactly_the_convective_share_of_what_the_fire_releases() -> None:
    # Wire integrity: the fire's bookkeeping says what it released; this checks the world received its convective
    # share, (1 - radiant_fraction), and no more: the radiated share leaves the flame (Architecture S5).
    sim = _at_the_crate()
    before = _energy_j(sim)
    sim.step([Kindle()])
    for _ in range(300):  # 30 s of t-squared growth: about 0.4 MJ
        sim.step([])
    released = sim.fire.fuels["crate"].released_j
    assert released > 3e5
    convective = (1.0 - C.fuel.fire.radiant_fraction) * released
    assert _energy_j(sim) - before == pytest.approx(convective, rel=1e-6)


def test_a_burnt_out_object_leaves_no_fire_in_the_world() -> None:
    tiny = dataclasses.replace(C, fuel=dataclasses.replace(C.fuel, objects={**C.fuel.objects, "crate": 0.0001}))
    sim = _at_the_crate(tiny)
    sim.step([Kindle()])
    assert "fire:crate" in sim.sources
    events = []
    for _ in range(300):
        events += sim.step([])
    assert {"type": "event", "what": "burnt_out", "region": "crate"} in events
    assert "fire:crate" not in sim.sources
    # A burnt-out crate is no longer a target: there is nothing left in reach that burns.
    assert sim.step([Kindle()])[0]["error"] == "nothing that burns within reach"


def test_a_neighbour_that_ignites_gets_a_fire_in_the_world() -> None:
    sim = _at_the_crate()
    sim.step([Kindle()])
    sim.fire.fuels["pallet"].skin_c = C.fuel.materials["wood"].ignition_c + 5.0  # past ignition: lights this tick
    events = sim.step([])
    assert any(e["what"] == "ignited" and e["region"] == "pallet" for e in events)
    assert "fire:pallet" in sim.sources


def test_only_something_that_burns_is_kindled() -> None:
    sim = Sim(C)
    sim.body = Body(5.4, 2.0, 0.4, yaw=-np.pi / 2)  # facing the south wall, 1.6 m from it
    assert sim.step([Kindle()])[0]["ok"] is False
    assert not sim.sources


def test_a_tripped_body_runs_slow_without_overdrive() -> None:
    sim = Sim(C)
    sim.body = Body(2.0, 1.2, 0.4)  # clear of the dumpster to the east
    sim.heat.tripped_s = 100.0
    core = sim.heat.core_c
    for _ in range(30):
        sim.step([Move(Command(1.0, 0.0, 1.0, overdrive=True))])
    assert sim.body.vx == pytest.approx(C.body.walk_speed_m_s * C.heat.tripped_speed_factor, rel=0.01)
    assert sim.heat.core_c <= core, "no Overdrive heat while tripped"


def test_the_state_carries_heat_fires_and_the_puddle() -> None:
    sim = _at_the_crate()
    sim.step([Kindle()])
    state = client_state(sim)
    assert state["heat"]["core_c"] == pytest.approx(C.heat.start_c, abs=0.5)
    assert state["heat"]["flux_w_m2"] > 0, "the burning crate radiates on the body"
    fires = {f["region"]: f for f in state["fires"]}
    assert fires["crate"]["burning"]
    assert not fires["pallet"]["burning"]
    assert len(state["puddle"]) == 4


def test_in_the_puddle_boiling_outruns_every_fire_at_once() -> None:
    """Session 4 (``session4.md``): a player walked into the puddle at 89 C to cool down and rose to 103 C, under a
    mean 7.5 kW/m^2 from five fires. The puddle's promise is that it cools you once you stop running Overdrive. Its
    coolant never runs out there, so boiling takes out its full ``evap_max_kg_s * latent_j_kg``; the bar is that this
    alone outruns the radiation the cyberware absorbs anywhere in the puddle, with every fuel at its peak at once (an
    envelope: no two fires need peak together), and with every line of sight open, since a strike can break the fuels
    that shade it (the delta review's physics SF2). Derived from the heat node, not a round number."""
    sim = Sim(C)
    for fuel in sim.fire.fuels.values():
        fuel.burning, fuel.burning_s = True, 1e6  # past the growth clock, with all its fuel: its peak power
    sim.fire.sight = lambda *_: True  # nothing shades the puddle: an upper bound on any geometry strikes can make
    h = C.heat
    bar_w_m2 = h.evap_max_kg_s * h.latent_j_kg / h.radiant_area_m2
    x0, y0, x1, y1 = alley.PUDDLE_XY
    n = 12
    worst = max(
        sim.fire.flux_at((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n, alley.FLOOR_TOP_M + CHEST_M))
        for i in range(n + 1)
        for j in range(n + 1)
    )
    assert worst < bar_w_m2, f"{worst:.0f} W/m^2 in the puddle against boiling's {bar_w_m2:.0f}"
