"""What reads the room: the client's state message, the HUD's keys in it, and the metrics' room figures (plan §3.7).

The build review (round 1, E2 and W1) found each could be renamed or broken with every test still green: the HUD
reads a missing key as a runtime error that stops the rest of its update, and the metrics are the verdict's numbers.
"""

import re
from pathlib import Path

from slice2_quiet import quiet
from slice2_server import config
from slice2_server.metrics import Observer
from slice2_server.sim import Sim
from slice2_server.view import client_state

MAIN_GD = Path(__file__).parents[1] / "godot" / "scripts" / "main.gd"


def _tripped_sim() -> Sim:
    sim = Sim(quiet(config.load()))
    sim.dc.rack.core_c = sim.config.room.rack.trip_c + 1.0
    sim.step([])
    assert sim.dc.rack.tripped, "a precondition"
    assert sim.dc.ai_state != "down", "the AI senses the rack as the tick began: it thinks before the room steps"
    sim.step([])
    return sim


def test_the_state_carries_the_room_as_the_sim_holds_it() -> None:
    sim = _tripped_sim()
    sim.dc.fan_on, sim.dc.exposure = False, 3  # a count the client shows as it stands (Executor EX11)
    got = client_state(sim)["room"]
    assert got == {
        "air_c": sim.dc.air_c,
        "intake_c": sim.dc.intake_c,
        "fan_on": False,
        "rack_c": sim.dc.rack.core_c,
        "rack_trip_c": sim.config.room.rack.trip_c,
        "rack_tripped": True,
        "tank_full": True,
        "ai_state": "down",
        "exposure": 3,
    }
    assert all(type(got[k]) is float for k in ("air_c", "intake_c", "rack_c", "rack_trip_c"))
    assert all(type(got[k]) is bool for k in ("fan_on", "rack_tripped", "tank_full"))


def test_before_its_first_tick_the_sim_reports_the_alleys_air_at_the_intake() -> None:
    """The build review's DX4: a state sent before the first tick (the hello's) shows what the fan would draw."""
    sim = Sim(quiet(config.load()))
    assert sim.dc.intake_c == sim.config.room.outdoor_c


def test_the_hud_reads_exactly_the_room_keys_the_server_sends() -> None:
    read = set(re.findall(r'room\["(\w+)"\]', MAIN_GD.read_text()))
    assert read, "a precondition: the HUD reads the room"
    assert read == set(client_state(Sim(quiet(config.load())))["room"])


def test_the_observer_keeps_the_rooms_extremes_the_fans_time_and_each_trip() -> None:
    sim, seen = Sim(quiet(config.load())), Observer()
    dumpster = sim.fire.fuels["dumpster"]
    dumpster.burning, dumpster.burning_s = True, 30.0  # growing through the run, so the intake moves
    rooms, intakes, racks, fan = [], [], [], 0
    trip_c = sim.config.room.rack.trip_c
    for tick in range(40):
        sim.dc.fan_on = tick % 3 != 0
        if tick in (5, 25):
            sim.dc.rack.core_c = trip_c + 1.0  # two separate trips
        if tick == 15:
            sim.dc.rack.core_c, sim.dc.rack.tripped_s = 40.0, 0.0  # back up between them
        if tick == 10:
            sim.dc.air_c = 31.0  # a peak the observer has to keep, and a low it must not take for the hottest
        sim.step([])
        seen.after(sim, [])
        rooms.append(sim.dc.air_c)
        intakes.append(sim.dc.intake_c)
        racks.append(sim.dc.rack.core_c)
        fan += sim.dc.fan_on
    assert seen.room_max_c == max(rooms) != min(rooms)
    assert seen.intake_max_c == max(intakes) != min(intakes)
    assert seen.rack_max_c == max(racks)
    assert seen.fan_ticks == fan != 40
    assert seen.rack_trips == 2


def test_the_client_reads_exactly_the_welcome_keys_the_server_sends() -> None:
    # Client N4: a rename on either side broke _on_welcome with the gate green.
    import io  # noqa: PLC0415 - this test alone builds a server

    from slice2_pacing import FAST_S  # noqa: PLC0415
    from slice2_server.server import Server  # noqa: PLC0415

    source = MAIN_GD.read_text()
    body = source[source.index("func _on_welcome(") : source.index("\nfunc ", source.index("func _on_welcome("))]
    read = set(re.findall(r'message\["(\w+)"\]', body))
    server = Server(Sim(quiet(config.load())), token="t" * 32, log=io.StringIO(), wall_tick_s=FAST_S)
    try:
        sent = set(server._welcome())
    finally:
        server.close()
    assert read, "a precondition: the client reads the welcome"
    assert read == sent - {"type", "version"}, "type routes the message and version is the hello's (net.gd)"


def test_the_client_names_every_request_the_ai_can_hear() -> None:
    # O196: the player sees what the AI heard. A request the client can't name would show as "no action asked", a lie.
    from slice2_server import ai  # noqa: PLC0415

    source = MAIN_GD.read_text()
    table = source[source.index("const HEARD_AS: Dictionary = {") : source.index("}", source.index("const HEARD_AS"))]
    assert set(re.findall(r'^\t"(\w+)":', table, flags=re.MULTILINE)) == set(ai.REQUESTS)
    # The server's heard message carries the act (Server._tell_heard), and the client shows it from there.
    assert '"heard":\n\t\t\t_show_heard(message)' in source
    assert 'shown = "AI heard you: " + HEARD_AS[act] if act is String and HEARD_AS.has(act) else NO_ACT_ASKED' in source


def test_words_that_ask_no_act_are_shown_as_heard_not_as_unanswered() -> None:
    # Session 3: "AI heard: no request" read as "no reply", though the AI's voice answers every line it hears.
    source = MAIN_GD.read_text()
    assert 'const NO_ACT_ASKED: String = "AI heard you (no action asked)"' in source
    assert '"no request"' not in source, "the old label, read as no reply"
