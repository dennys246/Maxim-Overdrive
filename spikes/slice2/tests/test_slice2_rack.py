"""The rack's node (plan §3.3): its closed form with the room's air held, its energy books and its trip."""

import dataclasses
import math

import pytest
from slice2_server import config, rack

P = config.load().room.rack
DT = 0.1


def test_the_rack_follows_its_exponential_approach_with_the_air_held() -> None:
    r, air = rack.start(P), 25.0
    for _ in range(3000):  # 300 s, under the trip
        rack.step(r, P, air_c=air, dt=DT)
    equilibrium, tau = air + P.heat_w / P.h_a_w_k, P.capacity_j_k / P.h_a_w_k
    assert r.core_c == pytest.approx(equilibrium + (P.start_c - equilibrium) * math.exp(-300.0 / tau), rel=1e-12)
    assert not r.tripped


def test_the_heat_shed_is_the_heat_dissipated_less_the_heat_kept() -> None:
    # No joule is made or lost between the rack and the room: what the room receives is what the rack lost.
    r, shed_j = rack.start(P), 0.0
    for tick in range(2000):
        shed_j += rack.step(r, P, air_c=20.0 + tick * 0.01, dt=DT) * DT
    assert shed_j == pytest.approx(P.heat_w * 200.0 - P.capacity_j_k * (r.core_c - P.start_c), rel=1e-12)


def test_a_rack_over_its_limit_trips_stops_dissipating_and_restarts_once_cool() -> None:
    r = rack.Rack(P.trip_c - 0.001)  # one tick in hotter air warms it about 0.0075 K, past the limit
    rack.step(r, P, air_c=P.trip_c + 10.0, dt=DT)
    assert r.tripped
    assert r.tripped_s == P.trip_s
    down = rack.Rack(50.0, tripped_s=P.trip_s)  # down, in air at its own temperature
    assert rack.step(down, P, air_c=50.0, dt=DT) == 0.0, "down, it dissipates nothing"
    assert down.core_c == 50.0
    r.core_c = P.trip_c - 30.0  # cooled below its limit: it counts down and restarts
    ticks = 0
    while r.tripped:
        rack.step(r, P, air_c=20.0, dt=DT)
        ticks += 1
    assert ticks == pytest.approx(P.trip_s / DT, abs=1)
    assert rack.step(r, P, air_c=20.0, dt=DT) > 0.0, "up again, it dissipates"


def test_a_bad_rack_section_is_refused_by_name() -> None:
    raw = config.raw()["room"]
    assert isinstance(raw, dict)
    bad = {**raw, "rack": {k: v for k, v in raw["rack"].items() if k != "trip_c"}}
    with pytest.raises(ValueError, match=r"rack: missing \['trip_c'\]"):
        config.parse_room(bad, outdoor_c=20.0)
    assert dataclasses.fields(rack.RackParams)  # the section's keys are the node's parameters, read from the class


def test_a_rack_held_hot_by_its_air_stays_down_until_the_air_lets_it_cool() -> None:
    # Re-armed every tick it stands at its limit, so it never flickers on for a tick each trip_s.
    r = rack.Rack(P.trip_c + 5.0, tripped_s=P.trip_s)
    for _ in range(round(3 * P.trip_s / DT)):
        assert rack.step(r, P, air_c=P.trip_c + 5.0, dt=DT) == pytest.approx(0.0, abs=1e-6)
        assert r.tripped
    while r.tripped:
        rack.step(r, P, air_c=20.0, dt=DT)
    assert r.core_c < P.trip_c
