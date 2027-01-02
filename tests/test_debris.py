"""The debris pool and its air fill (`simcore.core.debris`; world_model.md §2, O249): what one destruction books,
that a rolled-back tick books nothing, and that a checkpoint carries both and the digest holds them.

The books closing over whole runs are `tests/test_destroyed_mass.py`'s."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from simcore.core import physics
from simcore.core.debris import AirFill, DebrisPool, booked, checked
from simcore.core.grid import MaterialGrid
from simcore.core.materials import AIR_ID
from simcore.core.simulation import Simulation
from tests._sim import ticks, world_of
from tests.test_determinism import MATERIALS
from tests.test_simulation import STRIKE, _Raises, _record, _sim

WOOD, CONCRETE = MATERIALS.by_name["wood"], MATERIALS.by_name["concrete"]
AIR = MATERIALS.by_id[AIR_ID]
V = 0.008  # a 0.2 m cell, in m3


def _empty():
    return DebrisPool.empty(MATERIALS), AirFill()


def test_a_destruction_books_each_cells_mass_and_heat_to_its_material_and_the_air_that_fills_it():
    # Two wood cells at 100 and 200 °C and one concrete cell at 50 °C, by hand: kg = density V each, J = rho_cp T V.
    ids, temps = np.array([WOOD.id, CONCRETE.id, WOOD.id], dtype=np.uint8), np.array([100.0, 50.0, 200.0])
    pool, fill = booked(_empty(), (ids, temps), materials=MATERIALS, cell_volume_m3=V)
    rho_cp = MATERIALS.rho_cp
    assert pool.kg[WOOD.id] == pytest.approx(2 * WOOD.density_kg_m3 * V, rel=1e-15)
    assert pool.kg[CONCRETE.id] == pytest.approx(CONCRETE.density_kg_m3 * V, rel=1e-15)
    assert pool.j[WOOD.id] == pytest.approx(rho_cp[WOOD.id] * 300.0 * V, rel=1e-15)
    assert pool.j[CONCRETE.id] == pytest.approx(rho_cp[CONCRETE.id] * 50.0 * V, rel=1e-15)
    assert pool.kg[AIR_ID] == pool.j[AIR_ID] == 0.0
    assert other_rows_are_zero(pool, {WOOD.id, CONCRETE.id})
    assert fill.kg == pytest.approx(3 * AIR.density_kg_m3 * V, rel=1e-15)
    assert fill.j == pytest.approx(rho_cp[AIR_ID] * 350.0 * V, rel=1e-15)
    again = booked((pool, fill), (ids, temps), materials=MATERIALS, cell_volume_m3=V)  # it adds, never replaces
    assert again[0].total_kg == pytest.approx(2 * pool.total_kg, rel=1e-15)
    assert again[1].j == pytest.approx(2 * fill.j, rel=1e-15)


def other_rows_are_zero(pool: DebrisPool, booked_ids: set[int]) -> bool:
    return all(kg == j == 0.0 for i, (kg, j) in enumerate(zip(pool.kg, pool.j, strict=True)) if i not in booked_ids)


def test_an_air_cell_never_reaches_the_debris_pool():
    # Grid.destroy hands only solid cells; an air cell here is a programming error, refused before anything is booked.
    ids, temps = np.array([WOOD.id, AIR_ID], dtype=np.uint8), np.array([20.0, 20.0])
    with pytest.raises(ValueError, match="only solid cells"):
        booked(_empty(), (ids, temps), materials=MATERIALS, cell_volume_m3=V)


def test_a_rolled_back_tick_books_nothing(monkeypatch):
    # The strike on the wall destroys concrete in damage.loads, then the next law raises: the window rolls back, and
    # the pool and its air fill with it (they are restored with the cells, grid._Saved).
    laws = (physics.DEFAULT_LAWS[0], _Raises(), physics.DEFAULT_LAWS[2])
    sim = _sim(laws=laws)
    ticks(sim, 4)
    before = world_of(sim).grid.debris
    struck: list[int] = []
    real = MaterialGrid.destroy

    def watched(grid: MaterialGrid, mask: np.ndarray) -> int:
        struck.append(real(grid, mask))
        return struck[-1]

    monkeypatch.setattr(MaterialGrid, "destroy", watched)
    with pytest.raises(RuntimeError, match="planted"):
        sim.step([_record(STRIKE, tick=5, target="wall")])
    if not any(struck):  # a precondition: the rolled-back tick destroyed something (round 1, Executor N1)
        raise RuntimeError("the strike destroyed nothing: the test can't reach its bar")
    assert world_of(sim).grid.debris == before == _empty()


def test_a_checkpoint_carries_the_pool_and_one_that_lost_it_is_refused():
    sim = _sim()
    sim.step([_record(STRIKE, target="wall")])
    pool, fill = world_of(sim).grid.debris
    if not (pool.kg[CONCRETE.id] > 0.0 and fill.kg > 0.0):  # a precondition: the strike destroyed concrete
        raise RuntimeError("the strike destroyed no concrete: the test can't reach its bar")
    good = sim.checkpoint()
    restored = Simulation.restore(good, tables={})
    assert world_of(restored).grid.debris == (pool, fill)
    for lost in (
        dataclasses.replace(good, debris=(DebrisPool.empty(MATERIALS), fill)),
        dataclasses.replace(good, debris=(pool, AirFill())),
    ):
        with pytest.raises(ValueError, match="does not match its digests"):  # the members hold the pool and the fill
            Simulation.restore(lost, tables={})
    short = DebrisPool(pool.kg[:-1], pool.j[:-1])  # delta 1, Executor NIT 1: the grid refuses another table's pool
    with pytest.raises(ValueError, match="rows, got"):
        Simulation.restore(dataclasses.replace(good, debris=(short, fill)), tables={})


@pytest.mark.parametrize(
    ("make", "match"),
    [
        (lambda: DebrisPool((0.0,), (0.0, 0.0)), "one finite float of kg"),  # rows of kg and J differ
        (lambda: DebrisPool((1,), (0.0,)), "one finite float of kg"),  # an int would hash as u64, not f64
        (lambda: DebrisPool((-1.0,), (0.0,)), "one finite float of kg"),
        (lambda: DebrisPool((float("nan"),), (0.0,)), "one finite float of kg"),
        (lambda: DebrisPool((0.0,), (float("inf"),)), "one finite float of kg"),  # J of either sign, never inf
        (lambda: AirFill(1, 0.0), "an air fill is"),
        (lambda: AirFill(0.0, float("inf")), "an air fill is"),
        (lambda: AirFill(-1.0, 0.0), "an air fill is"),
        (lambda: checked((DebrisPool((0.0,), (0.0,)), AirFill()), MATERIALS), "rows, got 1"),  # not this table's
    ],
    ids=["ragged", "int", "negative", "nan", "inf", "fill-int", "fill-inf", "fill-negative", "wrong-table"],
)
def test_a_pool_that_cant_be_one_is_refused(make, match):
    # Round 1, Wire W7: a grid holds, digests and checkpoints only a pool of this table's rows, in floats.
    with pytest.raises(ValueError, match=match):
        make()
