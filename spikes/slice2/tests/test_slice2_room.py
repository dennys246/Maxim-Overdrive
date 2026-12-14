"""The room's air and the plume at the fan's intake (plan §3.3, §5): each against its closed form or its correlation.

The plume's references are Heskestad's correlations as NIST's CFAST Technical Reference Guide (NIST SP 1889v1, §3.3)
gives them, read there by the build review: the centreline (eq. 3.22) with its 900 K ceiling, and the Gaussian's 1/e
radius 0.14 · √(T0/T∞) · (z - z0) (eq. 3.24). For normal atmospheric conditions the centreline is the handbook's
ΔT0 = 25 · (Q_c^(2/5) / (z - z0))^(5/3) with Q_c in kW.
"""

import math

import pytest
from slice2_server.room import (
    MAX_EXCESS_K,
    Intake,
    Plume,
    RoomParams,
    draws,
    flame_height_m,
    plume_excess_k,
    plume_flow_kg_s,
    step,
    virtual_origin_m,
)

AMBIENT_K = 293.15
CP = 1005.0


def _fire(q_c_w: float, x: float = 0.0, y: float = 0.0, base: float = 0.0) -> Plume:
    """A fire of convective power ``q_c_w`` at a convective share of 0.7, over a 0.6 m disc."""
    return Plume(q_c_w / 0.7, q_c_w, x, y, base, 0.6)


def _above(fire: Plume, height_m: float, r_m: float = 0.0) -> Intake:
    """A point ``height_m`` above the fire's virtual origin, ``r_m`` off its axis."""
    return Intake(fire.x_m + r_m, fire.y_m, fire.base_z_m + virtual_origin_m(fire, ambient_k=AMBIENT_K) + height_m)


@pytest.mark.parametrize("case", [(100.0, 1.0), (350.0, 2.0), (500.0, 3.5)])
def test_the_centreline_is_the_handbooks_correlation(case: tuple[float, float]) -> None:
    q_c_kw, height = case
    fire = _fire(q_c_kw * 1000.0)
    handbook = 25.0 * (q_c_kw**0.4 / height) ** (5.0 / 3.0)
    got = plume_excess_k(fire, _above(fire, height), ambient_k=AMBIENT_K)
    assert got == pytest.approx(min(handbook, 900.0), rel=0.005)  # the handbook's 25 is 24.92 here


def test_the_review_s_c7_value() -> None:
    fire = _fire(350e3)  # 500 kW at a convective share of 0.7
    got = plume_excess_k(fire, _above(fire, 2.0), ambient_k=AMBIENT_K)
    assert got == pytest.approx(390.0, rel=0.005)


def test_the_excess_falls_off_sideways_as_cfasts_gaussian() -> None:
    fire, height = _fire(350e3, 1.0, 2.0, 0.4), 2.0
    centre = plume_excess_k(fire, _above(fire, height), ambient_k=AMBIENT_K)
    sigma = 0.14 * math.sqrt((AMBIENT_K + centre) / AMBIENT_K) * height  # eq. 3.24, the source's constant
    at_sigma = plume_excess_k(fire, _above(fire, height, sigma), ambient_k=AMBIENT_K)
    assert at_sigma == pytest.approx(centre / math.e, rel=1e-12)
    one_metre_off = plume_excess_k(fire, _above(fire, height, 1.0), ambient_k=AMBIENT_K)
    assert one_metre_off < 1e-2 * centre  # the review's C7: the intake's position decides everything


def test_the_centreline_never_passes_heskestads_900_k() -> None:
    fire = _fire(350e3)
    assert plume_excess_k(fire, _above(fire, 0.05), ambient_k=AMBIENT_K) == MAX_EXCESS_K == 900.0


def test_below_the_virtual_origin_only_a_point_over_the_fire_reads_the_cap() -> None:
    fire = _fire(350e3)
    assert plume_excess_k(fire, _above(fire, -0.1), ambient_k=AMBIENT_K) == MAX_EXCESS_K
    assert plume_excess_k(fire, _above(fire, -0.1, 0.3), ambient_k=AMBIENT_K) == MAX_EXCESS_K  # its disc's edge
    assert plume_excess_k(fire, _above(fire, -0.1, 0.31), ambient_k=AMBIENT_K) == 0.0  # the review's PH4: far off
    assert plume_excess_k(fire, _above(fire, -0.1, 38.0), ambient_k=AMBIENT_K) == 0.0
    assert plume_excess_k(Plume(0.0, 0.0, 0.0, 0.0, 0.0, 0.6), Intake(0.0, 0.0, 2.0), ambient_k=AMBIENT_K) == 0


def test_the_virtual_origin_is_eq_3_18_on_the_total_power() -> None:
    # CFAST TR eq. 3.18 written out: z0 / D = -1.02 + 1.4 Q*^(2/5), Q* = Q / (rho c_p T sqrt(g) D^(5/2)) with Q the
    # total power, whatever the convective share (the build review's DQ4: once the handbook's dimensional form)
    q_star = 500e3 / (1.2 * CP * AMBIENT_K * math.sqrt(9.81) * 0.6**2.5)
    for share in (0.5, 0.7, 0.9):
        fire = Plume(500e3, share * 500e3, 0.0, 0.0, 0.0, 0.6)
        assert virtual_origin_m(fire, ambient_k=AMBIENT_K) == pytest.approx(
            0.6 * (-1.02 + 1.4 * q_star**0.4), rel=1e-12
        )


def _mass_cap(fire: Plume, at: Intake, flow: float) -> float:
    """``Q_c · min(1, ṁ / ṁ_plume)``, the plume's mass read at the intake or, inside the flame, at its tip."""
    z = max(at.z_m, fire.base_z_m + flame_height_m(fire, ambient_k=AMBIENT_K))
    return fire.convective_w * min(1.0, flow / plume_flow_kg_s(fire, z, ambient_k=AMBIENT_K))


def test_off_the_axis_the_fan_draws_each_plumes_excess() -> None:
    a, b = _fire(200e3), _fire(150e3, 0.3)
    at = Intake(0.8, 0.6, 3.0)  # out in the plumes' skirts, where their excess is under their mean
    each = [plume_excess_k(f, at, ambient_k=AMBIENT_K) for f in (a, b)]
    got = draws([a, b], at, outdoor_c=20.0, flow_kg_s=0.5)
    assert all(e > 0.0 for e in each), "a precondition: both plumes reach it"
    assert got == pytest.approx([0.5 * CP * e for e in each], rel=1e-12)
    assert all(g < _mass_cap(f, at, 0.5 * e / sum(each)) for f, g, e in zip((a, b), got, each, strict=True))
    assert draws([a, b], Intake(30.0, 0.0, 3.0), outdoor_c=20.0, flow_kg_s=0.5) == (0.0, 0.0)


def test_a_fan_bigger_than_the_plume_takes_the_whole_fire_and_no_more() -> None:
    small = _fire(10e3)
    at = Intake(0.0, 0.0, small.base_z_m + flame_height_m(small, ambient_k=AMBIENT_K) + 0.3)  # above the flame
    assert plume_flow_kg_s(small, at.z_m, ambient_k=AMBIENT_K) < 5.0, "a precondition: the fan outdraws the plume"
    (capped,) = draws([small], at, outdoor_c=20.0, flow_kg_s=5.0)
    assert capped == small.convective_w


def test_two_plumes_past_the_cap_share_it_by_their_excess_each_within_its_mass() -> None:
    a, b = _fire(200e3), _fire(150e3, 0.1)
    low = Intake(0.05, 0.0, 0.8)  # both near their caps: their sum is cut to one plume's
    each = [plume_excess_k(f, low, ambient_k=AMBIENT_K) for f in (a, b)]
    assert sum(each) > MAX_EXCESS_K, "a precondition"
    parts = [e / sum(each) for e in each]  # each fire's part of the fan's flow, by its excess
    expected = [
        min(_mass_cap(f, low, 0.1 * w), 0.1 * CP * MAX_EXCESS_K * w) for f, w in zip((a, b), parts, strict=True)
    ]
    assert draws([a, b], low, outdoor_c=20.0, flow_kg_s=0.1) == pytest.approx(expected, rel=1e-12)


# The review's C6: 36 m³ of air (C ≈ 4.3e4 J/K), a 5 kW rack, a 0.5 m³/s fan (ṁ ≈ 0.6 kg/s), and no envelope: the fan
# alone ventilates it (plan §3.3; owner, 2026-12-14).
ROOM = RoomParams(capacity_j_k=4.3e4, fan_flow_kg_s=0.6, start_c=20.0)


def _run(air_c: float, seconds: float, dt: float, **inputs: object) -> float:
    for _ in range(round(seconds / dt)):
        air_c = step(air_c, ROOM, dt=dt, **inputs)  # type: ignore[arg-type]
    return air_c


def test_a_closed_room_only_accumulates_the_racks_heat() -> None:
    assert step(20.0, ROOM, rack_w=4300.0, fan_on=False, intake_c=500.0, dt=10.0) == 21.0
    assert _run(20.0, 100.0, 0.1, rack_w=4300.0, fan_on=False, intake_c=20.0) == pytest.approx(30.0, rel=1e-12)


def test_the_fan_holds_the_room_near_the_intake_piece_by_piece_across_its_switches() -> None:
    vent = ROOM.fan_flow_kg_s * CP
    on_eq, on_tau = 20.0 + 5000.0 / vent, ROOM.capacity_j_k / vent
    expected = 20.0 + 5000.0 * 120.0 / ROOM.capacity_j_k  # 120 s fan off
    expected = on_eq + (expected - on_eq) * math.exp(-60.0 / on_tau)  # 60 s fan on
    expected += 5000.0 * 30.0 / ROOM.capacity_j_k  # 30 s fan off
    air = _run(20.0, 120.0, 0.1, rack_w=5000.0, fan_on=False, intake_c=20.0)
    air = _run(air, 60.0, 0.1, rack_w=5000.0, fan_on=True, intake_c=20.0)
    air = _run(air, 30.0, 0.1, rack_w=5000.0, fan_on=False, intake_c=20.0)
    assert air == pytest.approx(expected, rel=1e-9)
    assert on_eq == pytest.approx(28.3, abs=0.1)  # C6: about 8 K above the intake, τ about 70 s
    assert on_tau == pytest.approx(71.3, abs=0.1)


def test_an_explicit_integration_converges_on_the_exact_step() -> None:
    """The exact step against an independent one: explicit Euler at a fine step, whose error is O(dt)."""
    inputs = {"rack_w": 5000.0, "fan_on": True, "intake_c": 120.0}
    exact = _run(25.0, 60.0, 0.1, **inputs)
    vent = ROOM.fan_flow_kg_s * CP
    euler, dt = 25.0, 1e-3
    for _ in range(round(60.0 / dt)):
        euler += (5000.0 + vent * (120.0 - euler)) / ROOM.capacity_j_k * dt
    assert exact == pytest.approx(euler, abs=1e-3)


def test_with_a_fire_under_the_intake_the_fan_heats_the_room() -> None:
    hot_intake = {"rack_w": 5000.0, "intake_c": 220.0}
    fan = _run(30.0, 60.0, 0.1, fan_on=True, **hot_intake)
    no_fan = _run(30.0, 60.0, 0.1, fan_on=False, **hot_intake)
    assert fan > no_fan + 50.0  # cooling turned into the threat


def test_the_plume_carries_heskestads_entrained_mass_above_the_flame_and_a_share_of_the_tips_below() -> None:
    # CFAST TR eq. 3.17, written out with its constants: 0.196 (g rho^2 / (c_p T))^(1/3) Q_c^(1/3) (z - z0)^(5/3)
    # (1 + 2.9 Q_c^(2/3) / ((sqrt(g) c_p rho T)^(2/3) (z - z0)^(5/3))), and eq. 3.19 for the flame's height.
    fire, t = _fire(280e3), AMBIENT_K
    q_star = fire.power_w / (1.2 * CP * t * math.sqrt(9.81) * 0.6**2.5)
    tip = 0.6 * (-1.02 + 3.7 * q_star**0.4)
    assert flame_height_m(fire, ambient_k=t) == pytest.approx(tip, rel=1e-12)
    z = tip + 1.0
    h = z - virtual_origin_m(fire, ambient_k=t)
    lead = 0.196 * (9.81 * 1.2**2 / (CP * t)) ** (1 / 3) * fire.convective_w ** (1 / 3) * h ** (5 / 3)
    tail = 2.9 * fire.convective_w ** (2 / 3) / ((math.sqrt(9.81) * CP * 1.2 * t) ** (2 / 3) * h ** (5 / 3))
    assert plume_flow_kg_s(fire, z, ambient_k=t) == pytest.approx(lead * (1 + tail), rel=1e-12)
    at_tip = plume_flow_kg_s(fire, tip, ambient_k=t)
    assert plume_flow_kg_s(fire, tip / 2, ambient_k=t) == pytest.approx(at_tip / 2, rel=1e-12)


def test_the_fan_never_takes_more_than_its_share_of_the_plumes_flow() -> None:
    fire = _fire(280e3)
    tip = flame_height_m(fire, ambient_k=AMBIENT_K)
    at = Intake(0.0, 0.0, tip + 0.5)  # on the axis, where the excess alone would give the fan the whole fire
    flow = plume_flow_kg_s(fire, at.z_m, ambient_k=AMBIENT_K)
    (got,) = draws([fire], at, outdoor_c=20.0, flow_kg_s=0.5)
    assert got == pytest.approx(fire.convective_w * 0.5 / flow, rel=1e-12)
    assert got < 0.5 * CP * plume_excess_k(fire, at, ambient_k=AMBIENT_K)


def test_inside_the_flame_the_fan_takes_the_heat_released_below_it_at_most() -> None:
    """The build review's DQ1 and DS1: inside the flame the mass shrinks to the fuel, and the heat released below the
    intake with it, so an intake at height h takes the plume's mass there (never more than it holds) over the tip's,
    at most ``Q_c · h / L``: not the whole fire, however low."""
    fire = _fire(288e3)  # about the dumpster's at its peak
    tip = flame_height_m(fire, ambient_k=AMBIENT_K)
    at_tip = plume_flow_kg_s(fire, tip, ambient_k=AMBIENT_K)
    for height in (0.05, 0.3, 0.6, tip - 0.01):
        (got,) = draws([fire], Intake(0.0, 0.0, height), outdoor_c=20.0, flow_kg_s=0.5)
        here = plume_flow_kg_s(fire, height, ambient_k=AMBIENT_K)
        assert got == pytest.approx(fire.convective_w * min(0.5, here) / at_tip, rel=1e-12), height
        assert got <= fire.convective_w * height / tip * (1 + 1e-12), height
    (low,) = draws([fire], Intake(0.0, 0.0, 0.05), outdoor_c=20.0, flow_kg_s=0.5)
    assert low == pytest.approx(fire.convective_w * 0.05 / tip, rel=1e-12), "where the plume is thinner than the fan"
    assert at_tip > 0.5, "a precondition: the tip's plume outweighs the fan"


def test_the_fans_flow_is_counted_once_however_many_fires_share_it() -> None:
    """The build review's DQ2: two like fires in one place split the fan between them, so together they give it what
    one of them alone would, never twice that."""
    fire = _fire(140e3)
    at = Intake(0.0, 0.0, 3.0)
    (alone,) = draws([fire], at, outdoor_c=20.0, flow_kg_s=0.5)
    pair = draws([fire, fire], at, outdoor_c=20.0, flow_kg_s=0.5)
    assert sum(pair) == pytest.approx(alone, rel=1e-12)
    assert alone < 0.5 * CP * plume_excess_k(fire, at, ambient_k=AMBIENT_K), "a precondition: the mass cap binds"


def test_at_or_below_the_fuel_the_fan_takes_nothing() -> None:
    """The build review's DD1: no heat has been released at or below the fuel's top, and a fire whose virtual origin
    sits below it read the far-field correlation there, giving the fan up to the whole of a small fire."""
    for power, height in ((50e3, 0.0), (50e3, -0.1), (10e3, -0.01), (2e3, -0.01)):
        fire = _fire(power)
        assert draws([fire], Intake(0.0, 0.0, height), outdoor_c=20.0, flow_kg_s=0.5) == (0.0,), (power, height)
    (above,) = draws([_fire(50e3)], Intake(0.0, 0.0, 0.3), outdoor_c=20.0, flow_kg_s=0.5)
    assert above > 0.0, "a precondition: above the fuel the plume reaches the fan"


def test_a_fire_with_no_power_beside_a_burning_one_gives_the_fan_nothing() -> None:
    """DZ3: its plume holds no mass, so its share is nothing (never a division by zero), and the other fire's draw is
    as it is alone."""
    lit, out = _fire(200e3), Plume(0.0, 0.0, 0.0, 0.0, 0.0, 0.6)
    at = Intake(0.0, 0.0, 3.0)
    (alone,) = draws([lit], at, outdoor_c=20.0, flow_kg_s=0.5)
    assert draws([lit, out], at, outdoor_c=20.0, flow_kg_s=0.5) == (alone, 0.0)


def test_a_fire_above_the_intake_takes_none_of_the_fans_flow() -> None:
    """Delta 5 (physics DV1): below a fire's fuel no plume rises, so a fire overhead reads no excess at the intake and
    leaves a burning fire below its whole draw. Its virtual origin's cap had held anywhere under its disc."""
    below, at = _fire(200e3), Intake(0.0, 0.0, 3.0)
    (alone,) = draws([below], at, outdoor_c=20.0, flow_kg_s=0.5)
    for base in (3.01, 4.0, 10.0, 50.0):
        overhead = _fire(20e3, base=base)
        assert plume_excess_k(overhead, at, ambient_k=AMBIENT_K) == 0.0, base
        assert draws([below, overhead], at, outdoor_c=20.0, flow_kg_s=0.5) == (alone, 0.0), base
