"""The room's air through the real simulation (plan §3.3, §4 week 1's exit): a lit dumpster under the fan's intake
heats the room only through the fan, and the run replays bit for bit."""

import dataclasses
import math

import pytest
from slice2_quiet import quiet
from slice2_server import alley, config, rack, room
from slice2_server.body import Body
from slice2_server.intents import Kindle
from slice2_server.sim import Sim

C = config.load()
# No douse: the vendor's one charge would put the young dumpster fire out, and the vendor is week 2's to retune. No
# stall either: the dumpster lights it near 120 s, and these tests are about one plume at the intake. And an AI that
# never acts, so the fan stays where each test puts it.
NO_DOUSE = dataclasses.replace(
    quiet(C),
    npc=dataclasses.replace(C.npc, vendor=dataclasses.replace(C.npc.vendor, charges=0)),
    fuel=dataclasses.replace(C.fuel, objects={k: v for k, v in C.fuel.objects.items() if k != "stall"}),
)
TICKS = 1200  # two minutes: past the fire's 90 s growth


SOUTH_OF_IT = Body(2.8, 1.5, alley.FLOOR_TOP_M, yaw=math.pi / 2)  # south of the dumpster, facing it, off the puddle


def _run(*, kindle: bool, fan_on: bool = True, ticks: int = TICKS) -> Sim:
    sim = Sim(NO_DOUSE)
    sim.dc.fan_on = fan_on
    sim.body = dataclasses.replace(SOUTH_OF_IT)
    if kindle:
        events = sim.step([Kindle()])
        assert {"type": "event", "what": "kindle", "region": "dumpster", "ok": True, "error": None} in events
    for _ in range(ticks - kindle):
        sim.step([])
    return sim


def test_the_dumpster_stands_off_the_wall_under_the_ducted_intake() -> None:
    sim = Sim(C)  # refuses a fuel whose peak is over the action limits' power (Sim._check_fits_the_limits)
    (x0, y0, _), (x1, y1, z1) = sim.fire.fuels["dumpster"].bounds
    assert x0 <= alley.INTAKE_M[0] <= x1, "the intake is over the contents"
    assert y0 <= alley.INTAKE_M[1] <= y1, "the intake is over the contents"
    assert alley.INTAKE_M[2] > z1, "the intake is above the contents"
    assert 3.6 - y1 >= 1.0 - 1e-9, "a free plume: a metre off the data center's wall (owner, 2026-12-14)"


def test_a_burning_box_becomes_its_plume_by_its_top_face_disc_and_convective_share() -> None:
    sim = _run(kindle=True, ticks=600)
    before = sim.fire.fuels["dumpster"].released_j
    sim.step([])
    (plume,) = sim.dc.plumes
    power = (sim.fire.fuels["dumpster"].released_j - before) / sim.tick_s  # what the fire released this tick
    assert plume.power_w == pytest.approx(power, rel=1e-9)
    assert plume.convective_w == pytest.approx(0.7 * power, rel=1e-12)  # fuel.yaml's radiant fraction is 0.3
    assert (plume.x_m, plume.y_m, plume.base_z_m) == pytest.approx((3.0, 2.3, 1.0))  # over its top face's centre
    assert plume.diameter_m == pytest.approx(math.sqrt(4.0 * 0.8 * 0.6 / math.pi))  # the footprint's area


def test_every_joule_of_the_plume_lands_once_in_the_cells_or_the_room() -> None:
    sim, r = _run(kindle=True, ticks=600), NO_DOUSE.room
    (plume,) = sim.dc.plumes
    (drawn,) = room.draws(sim.dc.plumes, room.Intake(*alley.INTAKE_M), outdoor_c=r.outdoor_c, flow_kg_s=0.5)
    assert drawn > 0.1 * plume.convective_w, "a precondition: the fan draws a real share"
    assert sim.dc.intake_c == pytest.approx(r.outdoor_c + drawn / (0.5 * room.AIR_CP_J_KG_K), rel=1e-12), "one intake"
    assert sim.sources["fire:dumpster"].power_w + drawn == pytest.approx(plume.convective_w, rel=1e-12)
    off = _run(kindle=True, ticks=600, fan_on=False)
    (plume_off,) = off.dc.plumes
    assert off.sources["fire:dumpster"].power_w == plume_off.convective_w, "with the fan off the cells get it all"


def test_at_its_peak_the_fan_takes_its_share_of_the_plumes_mass_not_the_whole_fire() -> None:
    # The build review's delta DP1: with the intake on the plume's axis the fan took 98-100% of the fire's heat. Its
    # air is a share of the plume's flow there (CFAST TR eq. 3.17), and only that share of the heat goes with it.
    sim, r = _run(kindle=True, ticks=1200), NO_DOUSE.room
    (plume,) = sim.dc.plumes
    ambient_k = r.outdoor_c + 273.15
    share = 1.0 - sim.sources["fire:dumpster"].power_w / plume.convective_w
    tip_z = plume.base_z_m + room.flame_height_m(plume, ambient_k=ambient_k)
    assert tip_z > alley.INTAKE_M[2], "a precondition: at its peak the flame reaches past the intake (DQ1's case)"
    flow = room.plume_flow_kg_s(plume, tip_z, ambient_k=ambient_k)  # inside the flame, the tip's flow
    assert plume.power_w > 350e3, "a precondition: near the fire's peak"
    assert share == pytest.approx(r.room.fan_flow_kg_s / flow, rel=1e-12)


def test_a_lit_dumpster_heats_the_fans_intake_and_through_it_the_room() -> None:
    lit, cold = _run(kindle=True), _run(kindle=False)
    assert lit.fire.fuels["dumpster"].burning
    assert cold.dc.intake_c == C.room.outdoor_c, "no fire: the intake draws the alley's air"
    assert lit.dc.intake_c > C.room.outdoor_c + 50.0, "a grown fire's plume reaches the intake"
    assert lit.dc.air_c > cold.dc.air_c + 10.0, "the fan drew the plume's heat into the room"


def test_with_the_fan_off_the_plume_never_reaches_the_room() -> None:
    lit, cold = _run(kindle=True, fan_on=False), _run(kindle=False, fan_on=False)
    assert lit.dc.intake_c > C.room.outdoor_c + 50.0, "a precondition: the plume is there"
    assert lit.dc.air_c == cold.dc.air_c


def test_the_room_in_the_sim_is_the_rack_and_room_closed_forms_chained_over_the_ticks() -> None:
    # The sim adds no physics of its own: tick by tick its rack and room are the two closed forms, the room fed what
    # the rack shed and the heat the fan drew from the plumes.
    r = NO_DOUSE.room
    sim, expected, server = Sim(NO_DOUSE), r.room.start_c, rack.start(r.rack)
    sim.body = dataclasses.replace(SOUTH_OF_IT)
    flow = r.room.fan_flow_kg_s
    for tick in range(300):
        sim.step([Kindle()] if tick == 0 else [])
        drawn = room.draws(sim.dc.plumes, room.Intake(*alley.INTAKE_M), outdoor_c=r.outdoor_c, flow_kg_s=flow)
        shed = rack.step(server, r.rack, air_c=expected, dt=sim.tick_s)
        intake = r.outdoor_c + sum(drawn) / (flow * room.AIR_CP_J_KG_K)
        expected = room.step(expected, r.room, rack_w=shed, fan_on=True, intake_c=intake, dt=sim.tick_s)
        assert (sim.dc.air_c, sim.dc.rack.core_c) == (expected, server.core_c)
    assert sim.dc.plumes, "a precondition: the dumpster burned"


def test_the_room_and_the_fan_are_in_the_digest() -> None:
    a, b = _run(kindle=False, ticks=1), _run(kindle=False, ticks=1)
    assert a.digest() == b.digest()
    b.dc.air_c += 1e-9
    assert a.digest() != b.digest()
    b.dc.air_c, b.dc.fan_on = a.dc.air_c, False
    assert a.digest() != b.digest()


def test_the_week_1_run_replays_bit_for_bit() -> None:
    assert _run(kindle=True, ticks=400).digest() == _run(kindle=True, ticks=400).digest()


def test_a_tripped_rack_leaves_the_fan_running() -> None:
    sim, r = Sim(NO_DOUSE), NO_DOUSE.room
    sim.dc.rack.core_c = r.rack.trip_c + 1.0
    sim.step([])
    assert sim.dc.rack.tripped
    assert sim.dc.fan_on, "the trip takes the AI's hand off the switch, not the fan (owner, 2026-12-14)"
    room_before, server = sim.dc.air_c, dataclasses.replace(sim.dc.rack)
    sim.step([])
    shed = rack.step(server, r.rack, air_c=room_before, dt=sim.tick_s)
    ventilated = room.step(room_before, r.room, rack_w=shed, fan_on=True, intake_c=r.outdoor_c, dt=sim.tick_s)
    assert sim.dc.air_c == ventilated


def test_the_rack_is_in_the_digest() -> None:
    a, b = _run(kindle=False, ticks=1), _run(kindle=False, ticks=1)
    b.dc.rack.core_c += 1e-9
    assert a.digest() != b.digest()
    b.dc.rack.core_c, b.dc.rack.tripped_s = a.dc.rack.core_c, 1.0
    assert a.digest() != b.digest()
