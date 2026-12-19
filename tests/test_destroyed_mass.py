"""Destroyed solid mass, and the heat it held, stay on the books (`docs/design/world_model.md` §2, "Mass is never
silently deleted"; `tile_and_client.md` §5.4's `removed_with_mass`; O226).

When a strike or a fire destroys solid cells, their mass and their heat must move somewhere a ledger counts, so the
world's booked totals before and after agree. Today `MaterialGrid.destroy` turns the cells to air and both leave the
books: the red gates below hold that, and the known gaps `destroyed-solid-mass-leaves-the-books` and
`destroying-a-cell-removes-its-heat` carry the numbers. They flip in the mass ledger step (O226), which adds its
totals to `_booked_kg` and `_booked_j`.
"""

from __future__ import annotations

import numpy as np
import pytest

from simcore.core import heat
from simcore.core.intents import Action, Strike
from simcore.core.materials import AIR_ID
from simcore.core.simulation import Simulation, TickReport
from tests._sim import make, physics_steps, record, world_of
from tests.test_determinism import IGNITE, LIMITS, MATERIALS, SCENE

DENSITY = {i: m.density_kg_m3 for i, m in MATERIALS.by_id.items()}

# The strikes every gate runs: one that takes the whole crate, and one that leaves a rim of it standing, so a ledger
# that books whole regions, or the region's mean, can't pass.
WHOLE = Strike(energy_j=LIMITS.max_energy_j, sigma_m=LIMITS.min_sigma_m, point_m=None)
PARTIAL = Strike(energy_j=1.0e6, sigma_m=0.2, point_m=None)
STRIKES = pytest.mark.parametrize("strike", [WHOLE, PARTIAL], ids=["whole", "partial"])
SPACINGS = pytest.mark.parametrize("dx_m", [0.2, 0.1])

# The bar is world_model §4's for energy: a ledger's changes close to 1e-12 of the total, relative, per substep. The
# mass gate holds mass to it too, once at the end of its run (the mass ledger step's brief may set a bar of its own).
# A correct per-cell booking closes these books to 1.6e-16 (measured at 0.2, 0.1 and 0.05 m); one cell's share is
# 4.8 kg of 8,770 kg (5e-4).
REL = 1e-12


def _solid_kg(sim: Simulation) -> float:
    """The mass held in solid cells, from the published frame: each material's cell count times its density and the
    cell volume. Gas lives in zones, never in cells (world_model §2), so air cells hold none."""
    cells = sim.frames.latest.cells
    counts = np.bincount(cells.material.ravel())
    return float(sum(DENSITY[i] * int(n) for i, n in enumerate(counts) if n and i != AIR_ID)) * cells.dx_m**3


def _booked_kg(sim: Simulation) -> float:
    """Every kilogram the world accounts for. Today that is the solid cells alone: no destroyed-mass ledger exists
    yet. The mass ledger step adds its total here, and the mass gates flip."""
    return _solid_kg(sim)


def _booked_j(sim: Simulation) -> float:
    """Every joule of heat the world accounts for, above 0 °C (`heat.heat_energy_j`'s reference). Today that is the
    cells alone. The mass ledger step adds what `removed_with_mass` books here, and the heat gate flips."""
    return heat.heat_energy_j(world_of(sim).grid)


def _act(sim: Simulation, action: Action, target: str = "crate") -> TickReport:
    """``action`` on ``target`` as the next tick's one record. Refuses a refused action, which can't reach any bar."""
    report = sim.step([record(action, target, tick=sim.tick)])
    (outcome,) = report.outcomes
    if not outcome.success:
        raise RuntimeError(f"the action was refused, so the test can't reach its bar: {outcome}")
    return report


def _require_destroyed(solid_before: float, sim: Simulation) -> float:
    """The solid mass destroyed since ``solid_before``. Refuses none, or a gain: either leaves the bar unreached."""
    destroyed_kg = solid_before - _solid_kg(sim)
    if destroyed_kg <= 0.0:
        raise RuntimeError(f"nothing was destroyed ({destroyed_kg} kg): the test can't reach its bar")
    return destroyed_kg


def _require_rim(sim: Simulation) -> None:
    """Refuses a cause that took none of the crate or all of it: the partial cases exist to leave a rim standing, and
    a later damage law that turned one into a whole would let a ledger booking whole regions pass unseen."""
    grid = world_of(sim).grid
    crate = grid.regions["crate"].cells
    gone = int((crate & (grid.material == AIR_ID)).sum())
    if not 0 < gone < int(crate.sum()):
        raise RuntimeError(f"{gone} of the crate's {int(crate.sum())} cells were destroyed: no rim stands")


def _destroy(sim: Simulation, cause: str) -> None:
    """Destroy part of the crate by ``cause``: a strike that takes it whole, one that leaves a rim, or a 500 kW fire
    for 180 s, whose thermal destruction `damage.thermal` asks Topology for."""
    if cause == "fire":
        _act(sim, IGNITE)
        physics_steps(sim, round(180.0 / sim.config.physics_seconds))
    else:
        _act(sim, WHOLE if cause == "whole" else PARTIAL)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `destroyed-solid-mass-leaves-the-books` (docs/known_gaps.md): MaterialGrid.destroy turns solid "
    "cells to air and books their mass nowhere, against world_model.md section 2 (D22): a strike at the energy limit "
    "loses the whole 129.6 kg crate at 0.2 and 0.1 m, a 1 MJ strike 33.6 kg of it, and a 500 kW fire alone 33.6 kg "
    "in 180 s at 0.2 m and 81.6 kg at 0.1 m. Fixed in the mass ledger step (phase1/mass-ledger, O226).",
)
@SPACINGS
@pytest.mark.parametrize("cause", ["whole", "partial", "fire"])
def test_destroying_keeps_the_mass_on_the_books(dx_m, cause):
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    solid_before, booked_before = _solid_kg(sim), _booked_kg(sim)
    _destroy(sim, cause)
    destroyed_kg = _require_destroyed(solid_before, sim)
    if cause != "whole":
        _require_rim(sim)
    assert _booked_kg(sim) == pytest.approx(booked_before, rel=REL), f"{destroyed_kg:.3f} kg left the books"


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Known gap `destroying-a-cell-removes-its-heat` (docs/known_gaps.md): a destroyed cell becomes air at "
    "its temperature and air's heat capacity, so the heat its solid held leaves the books: after a 500 kW fire for "
    "60 s, a strike at the energy limit loses 34.36 MJ above 0 C at 0.2 and 0.1 m: 29.96 of the 30.00 MJ the fire "
    "added, and 4.40 MJ the crate held at its 20 C start; a 1 MJ strike loses 15.86 MJ at 0.2 m, 16.04 MJ at 0.1 m. "
    "It gates strikes only: heat lost to destruction by fire is the mass ledger step's case to add. "
    "Fixed in the mass ledger step (phase1/mass-ledger, O226).",
)
@SPACINGS
@STRIKES
def test_a_strike_keeps_the_heat_it_destroys_on_the_books(dx_m, strike):
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    _act(sim, IGNITE)
    physics_steps(sim, round(60.0 / sim.config.physics_seconds))  # the next tick runs no physics step
    solid_before, booked_before = _solid_kg(sim), _booked_j(sim)
    temperature = world_of(sim).grid.temperature.copy()
    _act(sim, strike)
    if not np.array_equal(world_of(sim).grid.temperature, temperature):  # a precondition: only the strike acts
        raise RuntimeError("a temperature changed on the strike's tick: the test can't isolate the strike")
    _require_destroyed(solid_before, sim)
    if strike is PARTIAL:
        _require_rim(sim)
    lost = booked_before - _booked_j(sim)
    assert _booked_j(sim) == pytest.approx(booked_before, rel=REL), f"{lost / 1e6:.2f} MJ left the books"
