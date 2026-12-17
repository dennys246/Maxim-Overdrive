"""The sprinkler's tank (plan §3.3, O136): one tank, spent once, and the room head's closed-form energy balance."""

import dataclasses

import pytest
from hypothesis import given
from hypothesis import strategies as st
from slice2_server import config
from slice2_server.tank import WATER_CP_J_KG_K, WATER_LATENT_J_KG, Tank, TankParams, spend, sprayed_room_c

CFG = config.load()
P = CFG.room.tank


def _balance(room_c: float, after_c: float, capacity_j_k: float, p: TankParams) -> tuple[float, float]:
    """(heat the air gave up, heat the water took), which the closed form makes equal."""
    water = (
        p.water_kg * WATER_CP_J_KG_K * (after_c - p.water_c) + p.evaporated_fraction * p.water_kg * WATER_LATENT_J_KG
    )
    return capacity_j_k * (room_c - after_c), water


@given(
    room_c=st.floats(20.0, 300.0),
    capacity_j_k=st.floats(1e5, 1e7),
    fraction=st.floats(0.0, 0.3),
    water_kg=st.floats(1.0, 100.0),
)
def test_the_room_head_conserves_energy_wherever_it_stays_above_its_water(
    room_c: float, capacity_j_k: float, fraction: float, water_kg: float
) -> None:
    p = dataclasses.replace(P, evaporated_fraction=fraction, water_kg=water_kg)
    after = sprayed_room_c(room_c, capacity_j_k, p)
    assert p.water_c <= after <= room_c
    if after > p.water_c:  # the clamp didn't act: the balance is exact
        gave, took = _balance(room_c, after, capacity_j_k, p)
        assert gave == pytest.approx(took, rel=1e-9, abs=1e-6)


def test_the_shipped_room_head_cools_the_room_by_its_closed_form() -> None:
    c, room_c = CFG.room.room.capacity_j_k, 60.0
    expected = (c * room_c + P.water_kg * WATER_CP_J_KG_K * P.water_c - P.evaporated_fraction * P.water_kg *
                WATER_LATENT_J_KG) / (c + P.water_kg * WATER_CP_J_KG_K)  # fmt: skip
    assert sprayed_room_c(room_c, c, P) == pytest.approx(max(expected, P.water_c))


def test_a_spray_never_chills_the_air_below_its_water() -> None:
    assert sprayed_room_c(30.0, 1.0, P) == P.water_c, "a tiny room would go below; it stops at the water"


def test_a_room_already_below_the_water_is_left_as_it_is() -> None:
    assert sprayed_room_c(P.water_c - 5.0, CFG.room.room.capacity_j_k, P) == P.water_c - 5.0


def test_the_tank_is_spent_once() -> None:
    tank = Tank()
    assert spend(tank, "stall") is True
    assert spend(tank, "room") is False
    assert (tank.full, tank.spent_on) == (False, "stall")
