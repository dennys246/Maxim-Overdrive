"""The tissue law (`bodies.md` §8.2, §11; O201, O277): each skin node against the reservoir, its exchanges landed and
reset, and a joiner's steady start.

Verification first, each bar derived from the scheme's error before measuring (AGENTS.md, B30):

- **Convection alone** (emissivity 0, through `advance` itself): C·T' = -h·A·(T - T_a) is linear decay, and the step is
  backward Euler on it. Each step's local error is at most (Δt²/2)·max|T''| over the step, which for decay is at its
  start, and the step damps what earlier steps left by 1/(1 + kΔt) < 1, so the global error is at most
  (Δt/2)·Σ Δt·|T''(tᵢ)|, the left sum over the steps (`_linear_bound`). Refined in time alone (the law reads no
  cell), the error stays under it at every step and its observed order tends to 1.
- **The law as it ships** (convection plus the exact radiative secant): the exact time to cool from T₀ to T₁ is
  ∫ C dT / g(T), g = A·(h_c·(T - T_a) + εσ(T⁴ - T_a⁴)), by Gauss-Legendre quadrature to rounding. Expanding the
  step, T₁ - T₀ = -Δt·g/C + Δt²·g·H/C² + O(Δt³), against the exact -Δt·g/C + (Δt²/2)·g·g'/C², so its local error
  leads with Δt²·g·|H - g'/2|/C². Every step contracts (g' > 0), so the global error's leading-order estimate is that
  term's left sum over the run, times 1 + Δt·H/C for the next term of 1/(1 + Δt·H/C) (`_secant_bound`): an
  estimate, not a bound, as the O(Δt³) remainder is unbounded (measured at 0.49 to 0.61 of it; code round P-6).

The law reads no cell and writes none, so it has no cross-grid test (`docs/design/bodies.md` §8.2: "a cross-grid test
when it reads or writes cells"); a body's skin is the same on every grid because nothing a grid decides reaches it,
which the replay across grids would show.
"""

from __future__ import annotations

import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest

from simcore.adapters.loaders import load_archetype
from simcore.core.body.reservoir import CELSIUS_ZERO_K, Reservoir
from simcore.core.body.store import SKIN, BodiesDraft, Points
from simcore.core.body.tissue import (
    SIGMA_W_M2_K4,
    Columns,
    SteadySolveFailed,
    Tissue,
    advance,
    conductance_w_k,
    secant,
    steady,
)
from simcore.core.config import T3
from simcore.core.law import LawInputs
from simcore.core.writers import UndeclaredWriter
from simcore.verify import Run, converges

RES = Reservoir(air_k=293.15, h_c_w_m2_k=3.4)
# One skin node of the human's scale: a 0.02 m2 point over a 3.5 mm column of rho c 2.9e6 J/(m3 K)
AREA, DEPTH, RHO_C = 0.02, 0.0035, 2.9e6
CAPACITY = AREA * DEPTH * RHO_C
T0, T1 = 310.15, 300.15  # a body-warm node cooling to 7 K above the air


def _col(emissivity: float) -> Columns:
    return Columns(np.array([CAPACITY]), np.array([AREA]), emissivity)


def _cool(col: Columns, run: Run) -> float:
    skin, landed = np.array([T0]), np.zeros(1)
    for _ in range(run.steps):
        skin = advance(skin, col, landed, RES, run.dt_s)
    return float(skin[0])


# -- verification: convection alone, a closed form -------------------------------------------------------------------

K = RES.h_c_w_m2_k * AREA / CAPACITY  # the decay rate, 1/s
SECONDS = 60.0


def _linear_exact(t: float) -> float:
    return RES.air_k + (T0 - RES.air_k) * math.exp(-K * t)


def _linear_bound(run: Run) -> float:
    """(Δt/2)·Σ Δt·|T''(tᵢ)|, the left sum: T'' = k²·(T₀ - T_a)·e^(-kt)."""
    second = [K * K * (T0 - RES.air_k) * math.exp(-K * i * run.dt_s) for i in range(run.steps)]
    return run.dt_s / 2.0 * run.dt_s * math.fsum(second)


RUNS = [Run(0.2, 6.0, 10).refined_in_time(f) for f in (1, 2, 4, 8, 16)]


def test_convection_alone_matches_its_closed_form_within_the_scheme_s_bound_and_converges_at_order_1():
    """Measured: each error is 0.988 to 0.990 of its bound, orders 0.9990 to 0.9999. Plant: the conductance 1% high, and
    this goes red (measured). An explicit step does not: forward Euler's error on decay is first order and under the
    same bound, so the energy closure below is what catches that plant (measured)."""
    col = _col(0.0)
    study = converges(lambda run: _cool(col, run), RUNS, exact=_linear_exact(SECONDS))
    for run, error in zip(RUNS, study.errors, strict=True):
        assert error <= _linear_bound(run), (run.dt_s, error, _linear_bound(run))
    deviations = [abs(order - 1.0) for order in study.orders]
    assert deviations == sorted(deviations, reverse=True), study.orders  # the order tends to 1 as Δt falls


# -- verification: the shipped law, convection and the exact radiative secant ---------------------------------------

EMISSIVITY = 0.98


def _loss(t: np.ndarray) -> np.ndarray:
    return AREA * (RES.h_c_w_m2_k * (t - RES.air_k) + EMISSIVITY * SIGMA_W_M2_K4 * (t**4 - RES.air_k**4))


def _time_to_cool() -> float:
    """∫_{T₁}^{T₀} C / g(T) dT by 64-point Gauss-Legendre: the integrand is smooth and positive on the interval, so
    the rule is exact to rounding, checked against 128 points within the 64 nodes' rounding, 64·ε."""

    def rule(n: int) -> float:
        x, w = np.polynomial.legendre.leggauss(n)
        t = (T0 + T1) / 2.0 + (T0 - T1) / 2.0 * x
        return (T0 - T1) / 2.0 * math.fsum(w * CAPACITY / _loss(t))

    assert math.isclose(rule(64), rule(128), rel_tol=64 * np.finfo(float).eps)
    return rule(64)


def _secant_bound(col: Columns, run: Run) -> float:
    """The leading local error, Δt²·g·|H - g'/2|/C², summed along the run from the left, times 1 + Δt·H/C: a
    leading-order estimate of the global error, not a bound (P-6)."""
    skin, total, h_max = np.array([T0]), 0.0, 0.0
    for _ in range(run.steps):
        t = float(skin[0])
        g = float(_loss(skin)[0])
        h = AREA * (RES.h_c_w_m2_k + float(secant(skin, EMISSIVITY, RES.air_k)[0]))
        g_prime = AREA * (RES.h_c_w_m2_k + 4.0 * EMISSIVITY * SIGMA_W_M2_K4 * t**3)
        total += run.dt_s**2 * g * abs(h - g_prime / 2.0) / CAPACITY**2
        h_max = max(h_max, h)
        skin = advance(skin, col, np.zeros(1), RES, run.dt_s)
    return total * (1.0 + run.dt_s * h_max / CAPACITY)


def test_the_shipped_law_cools_to_its_exact_temperature_within_the_scheme_s_bound_and_converges_at_order_1():
    """At the exact time to reach T₁, each refinement lands within its derived bound of T₁: measured at 0.49 to 0.60 of
    it, orders 0.967 to 0.996. Plants: the secant taken at the air's temperature, or the conductance 1% high, and this
    goes red (measured)."""
    col = _col(EMISSIVITY)
    seconds = _time_to_cool()
    runs = [Run(0.2, seconds / n, n) for n in (8, 16, 32, 64, 128)]
    study = converges(lambda run: _cool(col, run), runs, exact=T1)
    for run, error in zip(runs, study.errors, strict=True):
        assert error <= _secant_bound(col, run), (run.dt_s, error, _secant_bound(col, run))
    deviations = [abs(order - 1.0) for order in study.orders]
    assert deviations == sorted(deviations, reverse=True), study.orders


def test_the_secant_is_the_radiation_exactly():
    t = np.array([250.0, 293.15, 310.15, 400.0])
    assert np.allclose(
        secant(t, EMISSIVITY, RES.air_k) * (t - RES.air_k),
        EMISSIVITY * SIGMA_W_M2_K4 * (t**4 - RES.air_k**4),
        rtol=1e-15,
        atol=1e-12,
    )


# -- the steady start ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("q_w_m2", [-30.0, 0.0, 20.0, 80.0, 400.0])
def test_the_steady_start_is_the_step_s_fixed_point_from_its_fixed_guess(q_w_m2):
    """A node started at `steady` under a constant exchange stays there to rounding: the step's own fixed point,
    for heat in, none, and heat out."""
    col, dt = _col(EMISSIVITY), 0.1
    landed = np.array([q_w_m2 * AREA * dt])
    skin = steady(col, landed, RES, dt)
    after = advance(skin, col, landed, RES, dt)
    assert abs(float(after[0]) - float(skin[0])) <= 4 * float(np.spacing(skin[0]))
    assert (float(skin[0]) > RES.air_k) == (q_w_m2 > 0) or q_w_m2 == 0.0


def test_a_steady_solve_that_does_not_converge_raises():
    """A non-finite exchange never settles: an engine or data error, never input."""
    with pytest.raises(SteadySolveFailed):
        steady(_col(EMISSIVITY), np.array([math.nan]), RES, 0.1)


# -- the law over the store ------------------------------------------------------------------------------------------


def _human_like(points: int, radiating: float = 1.0) -> Any:
    skin = tuple(SimpleNamespace(area_m2=AREA) for _ in range(points))
    thermal = SimpleNamespace(
        skin_capacity_j_k=(CAPACITY,) * points, skin_emissivity=EMISSIVITY, radiating_fraction=radiating
    )
    return SimpleNamespace(skin=skin, thermal=thermal)


EXCHANGES = {"b.heat": 1, "a.heat": 1}  # each written every tick


def _store(*, joined: bool) -> Any:
    writers = {SKIN: ("tissue", "loader"), **{x: ("need/x", "tissue", "loader", "applier") for x in EXCHANGES}}
    values: dict[str, dict[int, np.ndarray]] = {f: {} for f in writers}
    bodies = BodiesDraft({1: cast(Any, SimpleNamespace(archetype=1))}, 1)
    draft = Points(values).draft(writers, bodies=bodies)
    draft.add(1, {"a.heat": np.array([0.4, 0.0]), "b.heat": np.array([0.2, 0.0])}, joined_j=0.0)
    if not joined:
        return draft
    from simcore.core import physics  # noqa: PLC0415 - the store token's holder, only to narrow as it does

    with draft.narrow(physics._STORE_TOKEN, "tissue", reads=()):
        draft.create(SKIN, 1, 2)[:] = 300.0
    return draft


def _step(law: Tissue, store: Any) -> None:
    from simcore.core import physics  # noqa: PLC0415

    held = store.found()  # taken before any law runs, as the tick takes it (sem_stimuli.md §4.1)
    with store.narrow(physics._STORE_TOKEN, "tissue", reads=law.store_reads):
        law.step(cast(Any, None), 0.1, LawInputs(tick=1, store=store, held=held), cast(Any, None))


def test_a_joiner_starts_at_its_steady_profile_under_the_exchanges_its_join_wrote_and_they_are_reset():
    law = Tissue((_human_like(2),), RES, EXCHANGES)
    store = _store(joined=False)
    _step(law, store)
    col = _col(EMISSIVITY)
    landed = np.array([0.6, 0.0])  # both exchanges, summed
    expected = advance(steady(Columns(np.full(2, CAPACITY), np.full(2, AREA), EMISSIVITY), landed, RES, 0.1),
                       Columns(np.full(2, CAPACITY), np.full(2, AREA), EMISSIVITY), landed, RES, 0.1)  # fmt: skip
    assert store.read(SKIN, 1).tolist() == expected.tolist()
    assert store.read("a.heat", 1).tolist() == [0.0, 0.0] == store.read("b.heat", 1).tolist()
    assert col.radiating_emissivity == EMISSIVITY


def test_a_tick_s_energy_closes_per_node_landed_less_what_the_reservoir_took():
    """C·(T' - T) = E - Δt·H·(T' - T_a) to rounding: what the node gained is what landed less the reservoir's
    outflow, the term the `bodies` ledger books (O274 amendment 2). Plant: an explicit step (red, measured)."""
    law = Tissue((_human_like(2),), RES, EXCHANGES)
    store = _store(joined=True)
    before = store.read(SKIN, 1).copy()
    _step(law, store)
    after = store.read(SKIN, 1)
    h = AREA * (RES.h_c_w_m2_k + secant(before, EMISSIVITY, RES.air_k))
    gained, landed, out = CAPACITY * (after - before), np.array([0.6, 0.0]), 0.1 * h * (after - RES.air_k)
    assert np.allclose(gained, landed - out, rtol=0.0, atol=64 * np.spacing(CAPACITY * after))


def test_the_skin_radiates_over_its_archetype_s_radiating_fraction_of_its_area():
    """O279 amendment 9: a skin point radiates over Ar/AD of its area, so its step is the step at emissivity ε·Ar/AD
    over the whole area, and convection still takes the whole area. Plant: drop Ar/AD from tissue's columns (red)."""
    law = Tissue((_human_like(2, radiating=0.73),), RES, EXCHANGES)
    store = _store(joined=True)
    before = store.read(SKIN, 1).copy()
    _step(law, store)
    col = Columns(np.full(2, CAPACITY), np.full(2, AREA), EMISSIVITY * 0.73)
    assert store.read(SKIN, 1).tolist() == advance(before, col, np.array([0.6, 0.0]), RES, 0.1).tolist()


def test_only_a_narrowed_law_books_the_ledger_and_only_its_own_terms():
    """`bodies.md` §8.2: a term is booked by the store law that moves the heat, narrowed as itself, and is one of the
    ledger's terms; an unnarrowed booking and a term the ledger doesn't name are refused, and nothing is booked."""
    from simcore.core import physics  # noqa: PLC0415 - the store token's holder, only to narrow as it does

    store = _store(joined=True)
    with pytest.raises(UndeclaredWriter, match="only a narrowed store law"):
        store.book("reservoir", 1, -1.0)
    with store.narrow(physics._STORE_TOKEN, "tissue", reads=()), pytest.raises(ValueError, match="'radiant'"):
        store.book("radiant", 1, 1.0)
    assert 1 not in store.booked or "radiant" not in store.booked[1]
    assert "reservoir" not in store.booked.get(1, {})


def test_exchanges_land_in_code_point_order_whatever_order_they_were_registered_in():
    assert list(Tissue((), RES, {"b.heat": 1, "a.heat": 2}).exchanges) == ["a.heat", "b.heat"]
    assert Tissue((), RES, {"b.heat": 1, "a.heat": 2}).writes == ("a.heat", "b.heat", SKIN)


def test_a_row_is_made_only_by_its_declared_writer_and_only_for_a_joiner():
    from simcore.core import physics  # noqa: PLC0415

    store = _store(joined=True)
    with pytest.raises(UndeclaredWriter):
        store.create(SKIN, 1, 2)  # not narrowed
    with store.narrow(physics._STORE_TOKEN, "tissue", reads=()), pytest.raises(ValueError, match="only for a joiner"):
        store.create(SKIN, 1, 2)  # it has a row
    with store.narrow(physics._STORE_TOKEN, "tissue", reads=()), pytest.raises(ValueError, match="only for a joiner"):
        store.create(SKIN, 7, 2)  # no such body


def test_a_window_that_leaves_a_body_without_its_skin_row_is_refused_by_its_check():
    """Plant: a tick whose tissue law never ran for a joiner. The draft's check refuses fields over different
    actors (the window runs it last, so the tick rolls back: `test_warmth.py`'s live run holds that)."""
    with pytest.raises(ValueError, match="different actors"):
        _store(joined=False).check()


def test_the_law_runs_only_with_the_store_and_a_reservoir():
    law = Tissue((_human_like(1),), None)
    with pytest.raises(RuntimeError, match="store's window"):
        law.step(cast(Any, None), 0.1, LawInputs(tick=1), cast(Any, None))
    with pytest.raises(RuntimeError, match="no tissue reservoir"):
        _step(law, _store(joined=False))
    assert Tissue((), None).step(cast(Any, None), 0.1, LawInputs(tick=1, store=_empty()), cast(Any, None))


def _empty() -> Any:
    return Points({SKIN: {}}).draft({SKIN: ("tissue",)}, bodies=BodiesDraft({}, 0))


def test_the_store_as_found_tells_a_joiner_s_archetype_and_that_it_has_no_skin_row_yet():
    """`Found`, the store as the tick found it after its joins: a body law reads a joiner's archetype from it, and
    sees that it has no row of the law's own field."""
    found = _store(joined=False).found()
    assert (found.archetype(1), found.has("a.heat", 1), found.has(SKIN, 1)) == (1, True, False)


def test_the_law_takes_no_prepared_inputs():
    with pytest.raises(RuntimeError, match="no prepared inputs"):
        Tissue((), RES).prepare(cast(Any, None), cast(Any, None), cast(Any, None))


def test_the_shipped_skin_s_whole_body_h_r_at_de_dear_s_condition_is_pinned():
    """O279 amendment 9 (D2): the human's whole-body h_r from the shipped secant, at de Dear et al. 1997's stated
    condition (33.7 °C skin, air 12 K cooler, no convection), is 4.42 W/m²·K, 1.8% below their 4.5. They report no
    scatter, so there is no pass band to hold it to; the value is pinned, so a change to ε, Ar/AD or the secant shows
    here. Plant: radiate over the whole area, Ar/AD 1 (red: 6.06, measured)."""
    human_yaml = Path(__file__).resolve().parents[1] / "content" / "bodies" / "human.yaml"
    human = load_archetype(human_yaml, tick_us=T3.tick_us)
    skin = CELSIUS_ZERO_K + 33.7
    res = Reservoir(air_k=skin - 12.0, h_c_w_m2_k=0.0)
    col = Tissue((human,), res, {})._columns[1]
    h_r = math.fsum(conductance_w_k(np.full(len(col.area_m2), skin), col, res)) / math.fsum(col.area_m2)
    assert round(h_r, 2) == 4.42, h_r
    assert round(1.0 - h_r / 4.5, 3) == 0.018, h_r  # the gap's "1.8% below"


def _joined_heat(dt_s: float) -> float:
    """The heat tissue books for a joiner's steady skin at a tick of ``dt_s``, its exchanges written every 0.1 s, so
    each landing carries 0.1 s of the writer's flux whatever the tick."""
    from simcore.core import physics  # noqa: PLC0415 - the store token's holder, only to narrow as it does

    every = round(0.1 / dt_s)
    law = Tissue((_human_like(2),), RES, dict.fromkeys(EXCHANGES, every))
    store = _store(joined=False)
    held = store.found()  # taken before any law runs, as the tick takes it (sem_stimuli.md §4.1)
    with store.narrow(physics._STORE_TOKEN, "tissue", reads=law.store_reads):
        law.step(cast(Any, None), dt_s, LawInputs(tick=every, store=store, held=held), cast(Any, None))
    return float(store.booked[1]["join"])


def test_a_joiner_s_steady_skin_is_the_same_at_any_tick_length():
    """Executor S4: a joiner's skin starts where the writer's flux, its landing over the ticks between its writes,
    balances the reservoir, so the same body joins at the same skin at a 0.1 s and a 0.05 s tick. Plant: solve the
    steady skin from the landing over one tick (red: the 0.05 s joiner's skin starts hotter, measured)."""
    assert _joined_heat(0.05) == pytest.approx(_joined_heat(0.1), rel=1e-12)


def test_a_cold_steady_skin_converges_where_the_residual_dwarfs_its_ulp():
    """Trust S2: for the human (ε·Ar/AD, the shipped reservoir) at q = -1000 W/m² the root is 86.48 K, where the
    residual's convective h_c·T_a and radiative T_a⁴ terms (about 1300 W/m²) round coarser than T's ulp, so a stop on
    T's ulp alone raised though Newton had settled (whether it does depends on how the rounding falls: -900 and -1100
    stopped). The solve now stops within the residual's own rounding, and the root balances the loss. Plant: stop on
    T's ulp alone (red: SteadySolveFailed, measured)."""
    col = Columns(np.full(1, CAPACITY), np.full(1, AREA), EMISSIVITY * 0.73)
    landed = np.array([-1000.0 * AREA * 0.1])
    t = steady(col, landed, RES, 0.1)
    loss = RES.h_c_w_m2_k * (t - RES.air_k) + col.radiating_emissivity * SIGMA_W_M2_K4 * (t**4 - RES.air_k**4)
    assert 0.0 < float(t[0]) < RES.air_k, t
    assert abs(float(loss[0]) + 1000.0) <= 1e-9, loss
