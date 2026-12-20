"""Destroyed solid mass, and the heat it held, stay on the books (`docs/design/world_model.md` §2, "Mass is never
silently deleted"; `tile_and_client.md` §5.4's Δ(debris pool); O226, O249, O250).

When a strike or a fire destroys solid cells, `MaterialGrid.destroy` books their mass and heat to the debris pool, and
the air that fills them to its air fill (`simcore.core.debris`), so the world's booked totals before and after agree:
solid mass + the pool's, and the cells' heat + the pool's - the air fill's (+ the fire's input, P times t). These were
strict red gates until the mass ledger step (the known gaps `destroyed-solid-mass-leaves-the-books` and
`destroying-a-cell-removes-its-heat`, closed by it).
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from simcore.core import heat
from simcore.core.intents import Action, Ignite, Strike
from simcore.core.materials import AIR_ID
from simcore.core.simulation import Simulation, TickReport
from tests._sim import make, physics_steps, record, world_of
from tests.conftest import TIERED_SPACINGS
from tests.test_determinism import FIRE_W, IGNITE, LIMITS, MATERIALS, SCENE

DENSITY = {i: m.density_kg_m3 for i, m in MATERIALS.by_id.items()}

# The strikes every gate runs: one that takes the whole crate, and one that leaves a rim of it standing, so a ledger
# that books whole regions, or the region's mean, can't pass.
WHOLE = Strike(energy_j=LIMITS.max_energy_j, sigma_m=LIMITS.min_sigma_m, point_m=None)
PARTIAL = Strike(energy_j=1.0e6, sigma_m=0.2, point_m=None)
STRIKES = pytest.mark.parametrize("strike", [WHOLE, PARTIAL], ids=["whole", "partial"])
SPACINGS = pytest.mark.parametrize("dx_m", [0.2, 0.1])

# The bar is world_model §4's for energy: a ledger's changes close to 1e-12 of the total, relative, per substep. The
# mass gates hold mass to it too, and every gate holds it once at the end of its run: a round number, not derived from
# the books' summation error, so it is listed in B30 to derive. The ledger closes these books to 4.8e-16 at most
# (measured at 0.2, 0.1 and 0.05 m, round 1 Physics P2); one cold 0.05 m cell's air fill dropped is 1.9e-8.
REL = 1e-12


def _solid_kg(sim: Simulation) -> float:
    """The mass held in solid cells, from the published frame: each material's cell count times its density and the
    cell volume. Gas lives in zones, never in cells (world_model §2), so air cells hold none."""
    cells = sim.frames.latest.cells
    counts = np.bincount(cells.material.ravel())
    return float(sum(DENSITY[i] * int(n) for i, n in enumerate(counts) if n and i != AIR_ID)) * cells.dx_m**3


def _booked_kg(sim: Simulation) -> float:
    """Every kilogram of solid the world accounts for: the solid cells' and the debris pool's. The air that fills a
    destroyed cell is on no mass book (world_model §2: no gas in cells); the air fill counts it apart."""
    pool, _ = world_of(sim).grid.debris
    return _solid_kg(sim) + pool.total_kg


def _booked_j(sim: Simulation) -> float:
    """Every joule of heat the world accounts for, above 0 °C (`heat.heat_energy_j`'s reference): the cells', plus
    the debris pool's, less the heat the air fill appeared with, which came from no source."""
    grid = world_of(sim).grid
    pool, fill = grid.debris
    return heat.heat_energy_j(grid) + pool.total_j - fill.j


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


@SPACINGS
def test_a_strike_below_0_c_books_its_negative_heat(dx_m):
    # Delta 1, Determinism X0: heat is booked relative to 0 °C, so a solid destroyed below it adds negative J to the
    # pool. A pool that refused negative J stopped every tick that destroyed a cell in a world below 0 °C.
    sim = make(dataclasses.replace(SCENE, ambient_c=-10.0), MATERIALS, dx_m=dx_m, limits=LIMITS)
    solid_before, kg_before, j_before = _solid_kg(sim), _booked_kg(sim), _booked_j(sim)
    _act(sim, WHOLE)
    _require_destroyed(solid_before, sim)
    pool, fill = world_of(sim).grid.debris
    assert pool.total_j < 0.0
    assert fill.j < 0.0
    assert _booked_kg(sim) == pytest.approx(kg_before, rel=REL)
    assert _booked_j(sim) == pytest.approx(j_before, rel=REL)


@SPACINGS
def test_destruction_by_fire_keeps_its_heat_on_the_books(dx_m):
    # O250: the fire alone, 500 kW for 180 s, destroys crate cells thermally (`damage.thermal` asks Topology). Before
    # the ledger 30.94 MJ left the books at 0.2 m (7 cells) and 81.84 MJ at 0.1 m (136), of the fire's 90.0 MJ. The
    # two spacings destroy different amounts (19x the cells, 2.43x the mass, 2.65x the heat lost): that is the known gap
    # `fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t`'s, not this gate's, which holds each spacing's books.
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    solid_before, booked_before = _solid_kg(sim), _booked_j(sim)
    _act(sim, IGNITE)
    steps = round(180.0 / sim.config.physics_seconds)
    physics_steps(sim, steps)
    _require_destroyed(solid_before, sim)
    _require_rim(sim)
    supplied = IGNITE.power_w * steps * sim.config.physics_seconds  # the source's whole power, every physics step
    lost = booked_before + supplied - _booked_j(sim)
    assert _booked_j(sim) == pytest.approx(booked_before + supplied, rel=REL), f"{lost / 1e6:.2f} MJ left the books"


_ENERGY = st.floats(0.0, LIMITS.max_energy_j, allow_nan=False)
_SIGMA = st.floats(LIMITS.min_sigma_m, LIMITS.max_sigma_m, allow_nan=False)
_STRIKE = st.tuples(st.sampled_from(["crate", "wall"]), _ENERGY, _SIGMA)
# A fire, as (power, seconds): none, or one long enough for `damage.thermal` to destroy cells (the first loss is at
# about 121 s at 500 kW), or one that stops short of it.
_FIRE = st.sampled_from([(0.0, 0.0), (FIRE_W, 60.0), (FIRE_W, 150.0), (FIRE_W, 180.0)])


@pytest.mark.parametrize("dx_m", TIERED_SPACINGS)  # 0.1 and 0.05 m under the tier variable
@settings(max_examples=12)
@given(fire=_FIRE, strikes=st.lists(_STRIKE, max_size=3))
def test_every_destruction_keeps_mass_and_heat_on_the_books(dx_m, fire, strikes):
    # O226, O249, O250: over fires that destroy cells thermally and strikes on wood and concrete, whole or partial,
    # one after another, the solid mass and the heat on the books equal what the world started with plus the fire's
    # input, to world_model §4's bar, at every spacing.
    sim = make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)
    kg_before, j_before = _booked_kg(sim), _booked_j(sim)
    power_w, seconds = fire
    steps = 0
    if power_w:
        _act(sim, Ignite(power_w=power_w, radius_m=0.3))
        steps = round(seconds / sim.config.physics_seconds)
        physics_steps(sim, steps)
    for target, energy_j, sigma_m in strikes:  # a refused strike destroys nothing; the books must hold either way
        report = sim.step([record(Strike(energy_j=energy_j, sigma_m=sigma_m, point_m=None), target, tick=sim.tick)])
        steps += int(report.physics)  # a strike's tick may also run a physics step, with the fire still burning
    supplied = power_w * steps * sim.config.physics_seconds
    assert _booked_kg(sim) == pytest.approx(kg_before, rel=REL)
    assert _booked_j(sim) == pytest.approx(j_before + supplied, rel=REL)
