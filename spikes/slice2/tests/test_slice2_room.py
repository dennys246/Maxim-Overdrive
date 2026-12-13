"""The room's air and the plume at the fan's intake (plan §3.3, §5): each against its closed form or its correlation.

The plume's reference is Heskestad's correlation as the SFPE Handbook gives it ("Fire plumes"): for normal
atmospheric conditions, ΔT0 = 25 · (Q_c^(2/5) / (z - z0))^(5/3) with Q_c in kW. It is quoted from memory, as the
review's C7 was, not re-read from the book: a validation reference, and the verdict says so if it matters.
"""

import math

import pytest
from slice2_server.room import Fire, Intake, RoomParams, intake_c, plume_excess_k, step, virtual_origin_m

AMBIENT_K = 293.15
NO_CAP = 1e9


def _above(fire: Fire, height_m: float, r_m: float = 0.0) -> Intake:
    """A point ``height_m`` above the fire's virtual origin, ``r_m`` off its axis."""
    return Intake(fire.x_m + r_m, fire.y_m, fire.base_z_m + virtual_origin_m(fire) + height_m)


@pytest.mark.parametrize("case", [(100.0, 1.0), (350.0, 2.0), (500.0, 3.5)])
def test_the_centreline_is_the_handbooks_correlation(case: tuple[float, float]) -> None:
    q_c_kw, height = case
    fire = Fire(q_c_kw * 1000.0, 0.0, 0.0, 0.0, 0.6)
    handbook = 25.0 * (q_c_kw**0.4 / height) ** (5.0 / 3.0)
    got = plume_excess_k(fire, _above(fire, height), ambient_k=AMBIENT_K, max_excess_k=NO_CAP)
    assert got == pytest.approx(handbook, rel=0.005)  # the handbook rounds the leading factor to 25 (24.92 here)


def test_the_review_s_c7_value() -> None:
    fire = Fire(350e3, 0.0, 0.0, 0.0, 0.6)  # 500 kW at a convective share of 0.7
    got = plume_excess_k(fire, _above(fire, 2.0), ambient_k=AMBIENT_K, max_excess_k=NO_CAP)
    assert got == pytest.approx(390.0, rel=0.005)


def test_the_excess_falls_off_sideways_as_a_gaussian_of_its_half_width() -> None:
    fire, height = Fire(350e3, 1.0, 2.0, 0.4, 0.6), 2.0
    centre = plume_excess_k(fire, _above(fire, height), ambient_k=AMBIENT_K, max_excess_k=NO_CAP)
    half_width = 0.12 * math.sqrt((AMBIENT_K + centre) / AMBIENT_K) * height
    at_b = plume_excess_k(fire, _above(fire, height, half_width), ambient_k=AMBIENT_K, max_excess_k=NO_CAP)
    assert at_b == pytest.approx(centre / math.e, rel=1e-12)
    one_metre_off = plume_excess_k(fire, _above(fire, height, 1.0), ambient_k=AMBIENT_K, max_excess_k=NO_CAP)
    assert one_metre_off < 1e-3 * centre  # the review's C7: the intake's position decides everything


def test_inside_the_flames_or_below_the_origin_the_excess_is_the_cap() -> None:
    fire = Fire(350e3, 0.0, 0.0, 0.0, 0.6)
    assert plume_excess_k(fire, _above(fire, -0.1), ambient_k=AMBIENT_K, max_excess_k=800.0) == 800.0
    assert plume_excess_k(fire, _above(fire, 0.05), ambient_k=AMBIENT_K, max_excess_k=800.0) == 800.0
    assert (
        plume_excess_k(Fire(0.0, 0.0, 0.0, 0.0, 0.6), Intake(0.0, 0.0, 2.0), ambient_k=AMBIENT_K, max_excess_k=800.0)
        == 0
    )


def test_the_intake_adds_every_fires_plume_and_caps_the_sum() -> None:
    a, b = Fire(200e3, 0.0, 0.0, 0.0, 0.6), Fire(150e3, 0.3, 0.0, 0.0, 0.6)
    at = Intake(0.1, 0.0, 3.0)
    each = [plume_excess_k(f, at, ambient_k=AMBIENT_K, max_excess_k=NO_CAP) for f in (a, b)]
    assert intake_c([a, b], at, outdoor_c=20.0, max_excess_k=NO_CAP) == pytest.approx(20.0 + sum(each))
    assert intake_c([a, b], at, outdoor_c=20.0, max_excess_k=10.0) == 30.0
    assert intake_c([], at, outdoor_c=20.0, max_excess_k=10.0) == 20.0


# The review's C6: 36 m³ of air (C ≈ 4.3e4 J/K), a 5 kW rack, envelope UA ≈ 100 W/K, a 0.5 m³/s fan (ṁ ≈ 0.6 kg/s).
ROOM = RoomParams(capacity_j_k=4.3e4, envelope_w_k=100.0, fan_flow_kg_s=0.6, start_c=20.0)


def _run(air_c: float, seconds: float, dt: float, **inputs: object) -> float:
    for _ in range(round(seconds / dt)):
        air_c = step(air_c, ROOM, dt=dt, **inputs)  # type: ignore[arg-type]
    return air_c


def test_a_closed_room_approaches_its_steady_state_with_its_time_constant() -> None:
    # Steady state: 20 + 5,000 / 100 = 70 °C; τ = C / UA = 430 s. After τ the gap is 1/e of the start's.
    tau = ROOM.capacity_j_k / ROOM.envelope_w_k
    got = _run(20.0, tau, 0.1, rack_w=5000.0, fan_on=False, intake_c=20.0, outdoor_c=20.0)
    assert got == pytest.approx(70.0 - 50.0 / math.e, rel=1e-9)


def test_the_fan_holds_the_room_near_the_intake_piece_by_piece_across_its_switches() -> None:
    vent = ROOM.fan_flow_kg_s * 1005.0
    on_eq = (5000.0 + vent * 20.0 + ROOM.envelope_w_k * 20.0) / (vent + ROOM.envelope_w_k)
    on_tau = ROOM.capacity_j_k / (vent + ROOM.envelope_w_k)
    off_tau = ROOM.capacity_j_k / ROOM.envelope_w_k
    expected = 20.0
    expected = 70.0 + (expected - 70.0) * math.exp(-120.0 / off_tau)  # 120 s fan off
    expected = on_eq + (expected - on_eq) * math.exp(-60.0 / on_tau)  # 60 s fan on
    expected = 70.0 + (expected - 70.0) * math.exp(-30.0 / off_tau)  # 30 s fan off
    air = _run(20.0, 120.0, 0.1, rack_w=5000.0, fan_on=False, intake_c=20.0, outdoor_c=20.0)
    air = _run(air, 60.0, 0.1, rack_w=5000.0, fan_on=True, intake_c=20.0, outdoor_c=20.0)
    air = _run(air, 30.0, 0.1, rack_w=5000.0, fan_on=False, intake_c=20.0, outdoor_c=20.0)
    assert air == pytest.approx(expected, rel=1e-9)
    assert on_eq == pytest.approx(27.0, abs=0.5)  # C6: about 7 K above the intake, τ about 60 s
    assert on_tau == pytest.approx(60.0, rel=0.1)


def test_an_explicit_integration_converges_on_the_exact_step() -> None:
    """The exact step against an independent one: explicit Euler at a fine step, whose error is O(dt)."""
    inputs = {"rack_w": 5000.0, "fan_on": True, "intake_c": 120.0, "outdoor_c": 20.0}
    exact = _run(25.0, 60.0, 0.1, **inputs)
    vent = ROOM.fan_flow_kg_s * 1005.0
    euler, dt = 25.0, 1e-3
    for _ in range(round(60.0 / dt)):
        euler += (5000.0 + vent * (120.0 - euler) + ROOM.envelope_w_k * (20.0 - euler)) / ROOM.capacity_j_k * dt
    assert exact == pytest.approx(euler, abs=1e-3)


def test_with_a_fire_under_the_intake_the_fan_heats_the_room() -> None:
    hot_intake = {"rack_w": 5000.0, "intake_c": 220.0, "outdoor_c": 20.0}
    fan = _run(30.0, 60.0, 0.1, fan_on=True, **hot_intake)
    no_fan = _run(30.0, 60.0, 0.1, fan_on=False, **hot_intake)
    assert fan > no_fan + 50.0  # cooling turned into the threat


def test_a_sealed_unventilated_room_only_accumulates_the_racks_heat() -> None:
    sealed = RoomParams(capacity_j_k=4.3e4, envelope_w_k=0.0, fan_flow_kg_s=0.6, start_c=20.0)
    assert step(20.0, sealed, rack_w=4300.0, fan_on=False, intake_c=20.0, outdoor_c=20.0, dt=10.0) == 21.0
