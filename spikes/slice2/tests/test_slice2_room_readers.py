"""What reads the room: the client's state message, the HUD's keys in it, and the metrics' room figures (plan §3.7).

The build review (round 1, E2 and W1) found each could be renamed or broken with every test still green: the HUD
reads a missing key as a runtime error that stops the rest of its update, and the metrics are the verdict's numbers.
"""

import re
from pathlib import Path

from slice2_server import config
from slice2_server.metrics import Observer
from slice2_server.sim import Sim
from slice2_server.view import client_state

MAIN_GD = Path(__file__).parents[1] / "godot" / "scripts" / "main.gd"


def _tripped_sim() -> Sim:
    sim = Sim(config.load())
    sim.rack.core_c = sim.config.room.rack.trip_c + 1.0
    sim.step([])
    assert sim.rack.tripped, "a precondition"
    return sim


def test_the_state_carries_the_room_as_the_sim_holds_it() -> None:
    sim = _tripped_sim()
    sim.fan_on = False
    got = client_state(sim)["room"]
    assert got == {
        "air_c": sim.room_c,
        "intake_c": sim.intake_c(),
        "fan_on": False,
        "rack_c": sim.rack.core_c,
        "rack_trip_c": sim.config.room.rack.trip_c,
        "rack_tripped": True,
    }
    assert all(type(got[k]) is float for k in ("air_c", "intake_c", "rack_c", "rack_trip_c"))
    assert all(type(got[k]) is bool for k in ("fan_on", "rack_tripped"))


def test_before_its_first_tick_the_sim_reports_the_alleys_air_at_the_intake() -> None:
    """The build review's DX4: a state sent before the first tick (the hello's) shows what the fan would draw."""
    sim = Sim(config.load())
    assert sim.intake_c() == sim.config.room.outdoor_c


def test_the_hud_reads_exactly_the_room_keys_the_server_sends() -> None:
    read = set(re.findall(r'room\["(\w+)"\]', MAIN_GD.read_text()))
    assert read, "a precondition: the HUD reads the room"
    assert read == set(client_state(Sim(config.load()))["room"])


def test_the_observer_keeps_the_rooms_extremes_the_fans_time_and_each_trip() -> None:
    sim, seen = Sim(config.load()), Observer()
    dumpster = sim.fire.fuels["dumpster"]
    dumpster.burning, dumpster.burning_s = True, 30.0  # growing through the run, so the intake moves
    rooms, intakes, racks, fan = [], [], [], 0
    trip_c = sim.config.room.rack.trip_c
    for tick in range(40):
        sim.fan_on = tick % 3 != 0
        if tick in (5, 25):
            sim.rack.core_c = trip_c + 1.0  # two separate trips
        if tick == 15:
            sim.rack.core_c, sim.rack.tripped_s = 40.0, 0.0  # back up between them
        if tick == 10:
            sim.room_c = 31.0  # a peak the observer has to keep, and a low it must not take for the hottest
        sim.step([])
        seen.after(sim, [])
        rooms.append(sim.room_c)
        intakes.append(sim.intake_c())
        racks.append(sim.rack.core_c)
        fan += sim.fan_on
    assert seen.room_max_c == max(rooms) != min(rooms)
    assert seen.intake_max_c == max(intakes) != min(intakes)
    assert seen.rack_max_c == max(racks)
    assert seen.fan_ticks == fan != 40
    assert seen.rack_trips == 2
