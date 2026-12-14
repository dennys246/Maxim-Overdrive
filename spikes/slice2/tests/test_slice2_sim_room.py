"""The room's air through the real simulation (plan §3.3, §4 week 1's exit): a lit dumpster under the fan's intake
heats the room only through the fan, and the run replays bit for bit."""

import dataclasses

from slice2_server import alley, config, rack, room
from slice2_server.body import Body
from slice2_server.intents import Kindle
from slice2_server.sim import Sim

C = config.load()
# No douse: the vendor's one charge would put the young dumpster fire out, and the vendor is week 2's to retune.
NO_DOUSE = dataclasses.replace(C, npc=dataclasses.replace(C.npc, vendor=dataclasses.replace(C.npc.vendor, charges=0)))
TICKS = 1200  # two minutes: past the fire's 90 s growth


def _run(*, kindle: bool, fan_on: bool = True, ticks: int = TICKS) -> Sim:
    sim = Sim(NO_DOUSE)
    sim.fan_on = fan_on
    sim.body = Body(3.0, 2.2, alley.FLOOR_TOP_M, yaw=1.5707963267948966)  # south of the dumpster, facing it
    if kindle:
        events = sim.step([Kindle()])
        assert {"type": "event", "what": "kindle", "region": "dumpster", "ok": True, "error": None} in events
    for _ in range(ticks - kindle):
        sim.step([])
    return sim


def test_the_dumpster_fits_the_action_limits_and_stands_under_the_intake() -> None:
    sim = Sim(C)  # refuses a fuel whose peak is over the action limits' power (Sim._check_fits_the_limits)
    (x0, _, _), (x1, _, z1) = sim.fire.fuels["dumpster"].bounds
    assert x0 <= alley.INTAKE_M[0] <= x1, "the intake is over the dumpster's span"
    assert alley.INTAKE_M[2] > z1, "the intake is above the contents"


def test_a_lit_dumpster_heats_the_fans_intake_and_through_it_the_room() -> None:
    lit, cold = _run(kindle=True), _run(kindle=False)
    assert lit.fire.fuels["dumpster"].burning
    assert cold.intake_c() == C.room.outdoor_c, "no fire: the intake draws the alley's air"
    assert lit.intake_c() > C.room.outdoor_c + 50.0, "a grown fire's plume reaches the intake"
    assert lit.room_c > cold.room_c + 10.0, "the fan drew the plume's heat into the room"


def test_with_the_fan_off_the_plume_never_reaches_the_room() -> None:
    lit, cold = _run(kindle=True, fan_on=False), _run(kindle=False, fan_on=False)
    assert lit.intake_c() > C.room.outdoor_c + 50.0, "a precondition: the plume is there"
    assert lit.room_c == cold.room_c


def test_the_room_in_the_sim_is_the_rack_and_room_closed_forms_chained_over_the_ticks() -> None:
    # The sim adds no physics of its own: tick by tick its rack and room are the two closed forms, the room fed what
    # the rack shed and the sim's own intake.
    r = NO_DOUSE.room
    sim, expected, server = Sim(NO_DOUSE), r.room.start_c, rack.start(r.rack)
    sim.body = Body(3.0, 2.2, alley.FLOOR_TOP_M, yaw=1.5707963267948966)
    for tick in range(300):
        sim.step([Kindle()] if tick == 0 else [])
        shed = rack.step(server, r.rack, air_c=expected, dt=sim.tick_s)
        expected = room.step(
            expected, r.room, rack_w=shed, fan_on=not server.tripped,
            intake_c=sim.intake_c(), outdoor_c=r.outdoor_c, dt=sim.tick_s,
        )  # fmt: skip
        assert (sim.room_c, sim.rack.core_c) == (expected, server.core_c)


def test_the_room_and_the_fan_are_in_the_digest() -> None:
    a, b = _run(kindle=False, ticks=1), _run(kindle=False, ticks=1)
    assert a.digest() == b.digest()
    b.room_c += 1e-9
    assert a.digest() != b.digest()
    b.room_c, b.fan_on = a.room_c, False
    assert a.digest() != b.digest()


def test_the_week_1_run_replays_bit_for_bit() -> None:
    assert _run(kindle=True, ticks=400).digest() == _run(kindle=True, ticks=400).digest()


def test_a_tripped_rack_stops_the_fan_and_the_room_steps_unventilated() -> None:
    sim, r = Sim(NO_DOUSE), NO_DOUSE.room
    sim.rack.core_c = r.rack.trip_c + 1.0
    sim.step([])
    assert sim.rack.tripped
    assert sim.fan_on
    assert not sim.fan_running()
    room_before, server = sim.room_c, dataclasses.replace(sim.rack)
    sim.step([])
    shed = rack.step(server, r.rack, air_c=room_before, dt=sim.tick_s)
    unventilated = room.step(
        room_before, r.room, rack_w=shed, fan_on=False, intake_c=sim.intake_c(), outdoor_c=r.outdoor_c, dt=sim.tick_s
    )
    assert sim.room_c == unventilated


def test_the_rack_is_in_the_digest() -> None:
    a, b = _run(kindle=False, ticks=1), _run(kindle=False, ticks=1)
    b.rack.core_c += 1e-9
    assert a.digest() != b.digest()
    b.rack.core_c, b.rack.tripped_s = a.rack.core_c, 1.0
    assert a.digest() != b.digest()
