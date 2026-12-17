"""The sprinkler's tank (plan §3.3, O136): one tank, spent once, and the room head's closed-form energy balance."""

import dataclasses

import pytest
from hypothesis import given
from hypothesis import strategies as st
from slice2_server import config
from slice2_server.tank import WATER_CP_J_KG_K, Tank, spend, sprayed_room_c

CFG = config.load()
P = CFG.room.tank


@given(
    room_c=st.floats(-20.0, 300.0),
    capacity_j_k=st.floats(1e3, 1e7),
    water_kg=st.floats(0.1, 1000.0),
    water_c=st.floats(1.0, 60.0),
)
def test_the_room_head_conserves_energy_and_ends_between_the_two(
    room_c: float, capacity_j_k: float, water_kg: float, water_c: float
) -> None:
    p = dataclasses.replace(P, water_kg=water_kg, water_c=water_c)
    after = sprayed_room_c(room_c, capacity_j_k, p)
    gave, took = capacity_j_k * (room_c - after), water_kg * WATER_CP_J_KG_K * (after - water_c)
    assert gave == pytest.approx(took, rel=1e-9, abs=1e-6 * capacity_j_k)
    assert min(room_c, water_c) - 1e-9 <= after <= max(room_c, water_c) + 1e-9


def test_the_shipped_room_head_takes_a_60_c_room_to_its_mixed_temperature() -> None:
    c, water = CFG.room.room.capacity_j_k, P.water_kg * WATER_CP_J_KG_K
    assert sprayed_room_c(60.0, c, P) == pytest.approx((c * 60.0 + water * P.water_c) / (c + water), rel=1e-12)
    assert sprayed_room_c(60.0, c, P) == pytest.approx(39.494, abs=1e-3)  # the docstring's number


def test_the_tank_is_spent_once() -> None:
    tank = Tank()
    assert spend(tank, "stall") is True
    assert spend(tank, "room") is False
    assert (tank.full, tank.spent_on) == (False, "stall")
