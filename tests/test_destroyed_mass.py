"""Destroyed solid mass, and the heat it held, stay on the books (`docs/design/world_model.md` §2, "Mass is never
silently deleted"; O226).

A strike that destroys solid cells must move their mass and their heat somewhere a ledger counts, so the world's
booked totals before and after the tick agree. Today `MaterialGrid.destroy` turns the cells to air and both leave the
books: the two red gates below hold that, and the known gaps `destroyed-solid-mass-leaves-the-books` and
`destroying-a-cell-removes-its-heat` carry the numbers. Both flip in the mass ledger step (O226).
"""

from __future__ import annotations

import numpy as np
import pytest
from hypothesis import example, given
from hypothesis import strategies as st

from simcore.core import heat
from simcore.core.intents import Strike
from simcore.core.materials import AIR_ID
from simcore.core.simulation import Simulation, TickReport
from tests._sim import make, physics_steps, record, world_of
from tests.test_determinism import IGNITE, LIMITS, MATERIALS, SCENE

DENSITY = {i: m.density_kg_m3 for i, m in MATERIALS.by_id.items()}
MAX_STRIKE = Strike(energy_j=LIMITS.max_energy_j, sigma_m=LIMITS.min_sigma_m, point_m=None)  # takes the whole crate

# The bar: each booked total is a sum of whole cells' values, so a ledger that books each destroyed cell's share
# agrees with the cells it took to f64 rounding over the grid's terms. 1e-12 of the total leaves headroom over that
# and is far below one cell (0.008 m³ of wood is 4.8 kg of 8,770 kg; its heat at 100 °C is about 1.2 MJ).
REL = 1e-12

STEP = "the mass ledger step (phase1/mass-ledger, O226)"


def _solid_kg(sim: Simulation) -> float:
    """The mass held in solid cells, from the published frame: each material's cell count times its density and the
    cell volume. Gas lives in zones, never in cells (world_model §2), so air cells hold none."""
    cells = sim.frames.latest.cells
    counts = np.bincount(cells.material.ravel())
    return float(sum(DENSITY[i] * int(n) for i, n in enumerate(counts) if n and i != AIR_ID)) * cells.dx_m**3


def _booked_kg(sim: Simulation) -> float:
    """Every kilogram the world accounts for. Today that is the solid cells alone: no destroyed-mass ledger exists
    yet. The mass ledger step adds its total here, and the gate below flips."""
    return _solid_kg(sim)


def _booked_j(sim: Simulation) -> float:
    """Every joule of heat the world accounts for, above 0 °C. Today that is the cells alone. The mass ledger step adds
    the heat it books for destroyed cells here, and the heat gate flips."""
    return heat.heat_energy_j(world_of(sim).grid)


def _strike_the_crate(sim: Simulation, strike: Strike) -> TickReport:
    """``strike`` on the crate as the next tick's one record. Refuses a refused strike, which can't reach any bar."""
    report = sim.step([record(strike, "crate", tick=sim.tick)])
    (outcome,) = report.outcomes
    if not outcome.success:
        raise RuntimeError(f"the strike was refused, so the test can't reach its bar: {outcome}")
    return report


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `destroyed-solid-mass-leaves-the-books` (docs/known_gaps.md): MaterialGrid.destroy turns solid "
    "cells to air and books their mass nowhere, against world_model.md section 2 (D22): one max strike on the crate "
    f"loses all 129.6 kg at 0.2 and 0.1 m. Fixed in {STEP}.",
)
@given(
    energy_j=st.floats(min_value=0.0, max_value=LIMITS.max_energy_j),
    sigma_m=st.floats(min_value=LIMITS.min_sigma_m, max_value=LIMITS.max_sigma_m),
)
@example(energy_j=MAX_STRIKE.energy_j, sigma_m=MAX_STRIKE.sigma_m)  # destroys the whole crate: the gate's bar
def test_a_strike_keeps_the_mass_it_destroys_on_the_books(energy_j, sigma_m):
    sim = make(SCENE, MATERIALS, dx_m=0.2, limits=LIMITS)
    solid_before, booked_before = _solid_kg(sim), _booked_kg(sim)
    _strike_the_crate(sim, Strike(energy_j=energy_j, sigma_m=sigma_m, point_m=None))
    destroyed_kg = solid_before - _solid_kg(sim)
    assert destroyed_kg >= 0.0
    assert _booked_kg(sim) == pytest.approx(booked_before, rel=REL), f"{destroyed_kg:.3f} kg left the books"


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `destroying-a-cell-removes-its-heat` (docs/known_gaps.md): a destroyed cell becomes air at "
    "its temperature and air's heat capacity, so the heat its solid held leaves the books: a max strike on the crate, "
    f"heated by a 500 kW fire for 60 s, loses 34.36 of the scene's 186.81 MJ above 0 C at 0.2 and 0.1 m. "
    f"Fixed in {STEP}.",
)
@pytest.mark.parametrize("dx_m", [0.2, 0.1])
def test_a_strike_keeps_the_heat_it_destroys_on_the_books(dx_m):
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    sim.step([record(IGNITE, "crate", tick=sim.tick)])
    physics_steps(sim, round(60.0 / sim.config.physics_seconds))  # the next tick runs no physics step
    before = _booked_j(sim)
    if _strike_the_crate(sim, MAX_STRIKE).physics:  # a precondition: only the strike moves heat on its tick
        raise RuntimeError("the strike's tick ran a physics step: the test can't isolate the strike")
    if sim.frames.latest.cells.solid[world_of(sim).grid.regions["crate"].cells].any():  # a precondition
        raise RuntimeError("the strike left part of the crate standing: the test can't reach its bar")
    lost = before - _booked_j(sim)
    assert _booked_j(sim) == pytest.approx(before, rel=REL), f"{lost / 1e6:.2f} of {before / 1e6:.2f} MJ lost"
