"""Warmth (`bodies.md` §8.2, §11; O277): the core node and tissue's skin nodes, coupled through ``warmth.skin``.

Verification first, each bar derived from the scheme's error before measuring (CLAUDE.md, B30):

- **The core node's transient** (§11), effectors fixed, one skin node with emissivity 0 so the system is linear:
  C_c·T_c' = M - K·(T_c - T_s), C_s·T_s' = K·(T_c - T_s) - E - H·(T_s - T_a), a sum of two exponentials. The
  shipped step is partitioned (§8.2's one-step lag): tissue steps T_s implicitly in H against the exchange warmth
  wrote at the step before, Δt·(K·(T_c - T_s) - E); warmth then steps T_c implicitly in K against the new T_s. The
  scheme is affine in (T_c, T_s), so its error obeys e' = G·e + τ exactly, where τ is the scheme's local residual on
  the closed form, y(t + Δt) - Φ(y(t)). Each row of G sums in absolute value to at most 1 when Δt·K ≤ C_s (the skin
  row to C_s/(C_s + Δt·H), the core row to at most C_c/(C_c + Δt·K) + Δt·K/(C_c + Δt·K)), so the global error is at
  most Σ‖τⁿ‖∞ over the run (`_partitioned_bound`). Refined in time alone (the laws read no cell), the error stays
  under it and its observed order tends to 1.
- **The steady state** in closed form, effectors fixed: T_s* = T_a + (M - E)/H, T_c* = T_s* + M/K, the scheme's
  fixed point. Started there, a step moves it by its rounding only: each of the two updates rounds at most 8 times,
  half an ulp each, and G contracts, so N steps move each node by at most 8·N ulps (`_rounding_bound`).
- **The shipped initials are warmth's idle steady state with the stand-in on** (checklist "Warmth's plant": a data
  test holds each archetype's initial exchange to warmth's steady value): re-solved from the file's values, the
  human's reservoir and its skin, each written initial equals the solve to the digits it was written with.
"""

from __future__ import annotations

import dataclasses
import math
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest
import yaml

from maxim_overdrive import data
from simcore.adapters.loaders import load_archetype, load_need_file, load_tissue, read_need_documents
from simcore.core import inputs, physics
from simcore.core.body.needs.initial import initial_values, joined_heat_j
from simcore.core.body.needs.registry import ControlStep, NeedRegistry, PlantStep
from simcore.core.body.needs.run import laws
from simcore.core.body.needs.warmth import Warmth
from simcore.core.body.reservoir import CELSIUS_ZERO_K, Reservoir
from simcore.core.body.store import SKIN, BodiesDraft, Points
from simcore.core.body.tissue import SIGMA_W_M2_K4, Tissue
from simcore.core.config import T3
from simcore.core.law import LawInputs
from simcore.core.lines import Leave
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.verify import Run, converges
from tests._log import TICKS, documents, join, session, start
from tests._sim import world_of
from tests.conftest import ALL_SPACINGS, ALL_TIERS

ROOT = Path(__file__).resolve().parents[1]
FILE = load_need_file(ROOT / "data" / "needs" / "warmth.yaml")
RESERVOIR = load_tissue(ROOT / "data" / "world" / "tissue.yaml")
BLOOD = float(FILE.params["blood_conductance"]["value"])  # type: ignore[arg-type]  # W/K per L/min
LATENT = float(FILE.params["latent_heat"]["value"])  # type: ignore[arg-type]  # J/kg
CORE, EXCHANGE = "warmth.core", "warmth.skin"


@dataclasses.dataclass(frozen=True)
class Fixed(Warmth):
    """Warmth's plant with its effectors held where the test set them: no stand-in."""

    def control(self, s: ControlStep) -> None:
        """No stand-in."""


def _body(*, area: float, c_skin: float, c_core: float, emissivity: float, basal: float = 80.0) -> Any:
    thermal = SimpleNamespace(
        skin_capacity_j_k=(c_skin,),
        core_capacity_j_k=c_core,
        skin_emissivity=emissivity,
        radiating_fraction=1.0,
        basal_w=basal,
    )
    skin = (SimpleNamespace(area_m2=area),)
    return SimpleNamespace(name="human", skin=skin, thermal=thermal, points={"skin": ("p",), "body": ("body",)})


class Rig:
    """One body under the tissue law and warmth's need law, stepped as §4.1's step 3 steps them, at any Δt."""

    def __init__(self, module: Warmth, body: Any, reservoir: Reservoir, values: dict[str, Any]) -> None:
        self.registry = NeedRegistry(((FILE, module),), tick_us=T3.tick_us)
        (self.need,) = laws(self.registry, archetypes=(body,))
        self.tissue = Tissue((body,), reservoir, self.registry.exchanges_into(SKIN))
        writers = {f.name: f.writers for f in self.registry.fields}
        bodies = BodiesDraft({1: cast(Any, SimpleNamespace(archetype=1))}, 1)
        self.store = Points({f: {} for f in writers}).draft(writers, bodies=bodies)
        start = initial_values(self.registry, body, {})
        start.update({f: np.full_like(start[f], v) for f, v in values.items() if f != SKIN})
        self.store.add(1, start, joined_j=joined_heat_j(self.registry, body, start))
        if SKIN in values:  # a body that was here: its skin row stands; a joiner's tissue makes at its first step

            def stands() -> None:
                self.store.create(SKIN, 1, len(body.skin))[:] = values[SKIN]  # one value, or one per point

            self._as("tissue", stands)
        self.tick = 0

    def _as(self, writer: str, call: Any) -> None:
        with self.store.narrow(physics._STORE_TOKEN, writer):
            call()

    def step(self, dt_s: float) -> None:
        self.tick += 1
        held = self.store.found()
        inputs = LawInputs(tick=self.tick, store=self.store, held=held)
        self._as("tissue", lambda: self.tissue.step(cast(Any, None), dt_s, inputs, cast(Any, None)))
        self._as(self.need.name, lambda: self.need.step(cast(Any, None), dt_s, inputs, cast(Any, None)))

    def state(self) -> tuple[float, float]:
        return float(self.store.read(CORE, 1)[0]), float(self.store.read(SKIN, 1)[0])


# -- verification: the core node's transient, a closed form ----------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class TwoNode:
    """The core and one skin node under fixed effectors and a linear sink: conductance ``k`` and sink ``h`` in W/K,
    what the body makes and evaporates in W, capacities in J/K, the reservoir in K."""

    k: float
    h: float
    made: float
    evaporated: float
    c_core: float
    c_skin: float
    t_a: float

    def steady(self) -> np.ndarray:
        skin = self.t_a + (self.made - self.evaporated) / self.h
        return np.array([skin + self.made / self.k, skin])

    def exact(self, t: float, start: tuple[float, float]) -> np.ndarray:
        """y(t) = y* + Σ cᵢ·vᵢ·exp(λᵢt): the closed form. Its matrix is similar to a symmetric one, so both
        eigenvalues are real and negative, λ = tr/2 ± √(tr²/4 - det), each with the eigenvector (a₀₁, λ - a₀₀)."""
        a = np.array(
            [[-self.k / self.c_core, self.k / self.c_core], [self.k / self.c_skin, -(self.k + self.h) / self.c_skin]]
        )
        tr, det = a[0, 0] + a[1, 1], a[0, 0] * a[1, 1] - a[0, 1] * a[1, 0]
        root = math.sqrt(tr * tr / 4.0 - det)
        lam = np.array([tr / 2.0 - root, tr / 2.0 + root])
        v = np.array([[a[0, 1], a[0, 1]], [lam[0] - a[0, 0], lam[1] - a[0, 0]]])
        c = np.linalg.solve(v, np.array(start) - self.steady())
        return cast(np.ndarray, self.steady() + (v * np.exp(lam * t)) @ c)

    def phi(self, y: np.ndarray, dt: float) -> np.ndarray:
        """The partitioned step as §8.2 states it: the skin against the lagged exchange, then the core against it."""
        tc, ts = y
        landed = dt * (self.k * (tc - ts) - self.evaporated)
        ts1 = (self.c_skin * ts + landed + dt * self.h * self.t_a) / (self.c_skin + dt * self.h)
        tc1 = (self.c_core * tc + dt * (self.made + self.k * ts1)) / (self.c_core + dt * self.k)
        return np.array([tc1, ts1])

    def bound(self, start: tuple[float, float], dt: float, steps: int) -> np.ndarray:
        """Each node's error bound, derived: e' = G·e + τ exactly (the step is affine), so |e'| ≤ |G|·|e| + |τ|
        componentwise, τ the step's defect on the closed form; the most each node's bound reaches over the run."""
        g = np.column_stack([self.phi(np.eye(2)[i], dt) - self.phi(np.zeros(2), dt) for i in range(2)])
        e, worst = np.zeros(2), np.zeros(2)
        for n in range(steps):
            tau = np.abs(self.exact((n + 1) * dt, start) - self.phi(self.exact(n * dt, start), dt))
            e = np.abs(g) @ e + tau
            worst = np.maximum(worst, e)
        return worst


AREA, C_SKIN, C_CORE = 2.0, 70_000.0, 180_000.0  # about the human's: its skin columns and its core (O277 C1)
FLOW, SWEAT, MADE = 1.0, 0.5, 100.0  # L/min, g/min, W: fixed effectors
K = BLOOD * FLOW  # W/K
E = SWEAT / 60.0 / 1000.0 * LATENT  # W
PLANT = TwoNode(K, AREA * RESERVOIR.h_c_w_m2_k, MADE, E, C_CORE, C_SKIN, RESERVOIR.air_k)  # convection alone (ε 0)
START = (310.15, 303.15)  # (core, skin), K: off the steady state, so both exponentials move
SECONDS = 3600.0


def _partitioned_bound(run: Run) -> float:
    assert run.dt_s * K <= C_SKIN  # ‖G‖∞ ≤ 1
    taus = [
        np.max(np.abs(PLANT.exact((n + 1) * run.dt_s, START) - PLANT.phi(PLANT.exact(n * run.dt_s, START), run.dt_s)))
        for n in range(run.steps)
    ]
    return math.fsum(taus)


def _transient(run: Run) -> tuple[float, float]:
    tc, ts = START
    rig = Rig(Fixed(), _body(area=AREA, c_skin=C_SKIN, c_core=C_CORE, emissivity=0.0), RESERVOIR, {
        CORE: tc, SKIN: ts, "warmth.skin_blood_flow": FLOW, "warmth.sweat_rate": SWEAT, "warmth.metabolic_rate": MADE,
        EXCHANGE: run.dt_s * (K * (tc - ts) - E),  # what warmth wrote at the step before the run began
    })  # fmt: skip
    for _ in range(run.steps):
        rig.step(run.dt_s)
    return rig.state()


RUNS = [Run(0.2, 60.0, 60).refined_in_time(f) for f in (1, 2, 4, 8, 16)]


def test_the_core_node_s_transient_matches_its_closed_form_within_the_partitioned_bound_and_converges_at_order_1():
    exact = PLANT.exact(SECONDS, START)
    results = {run: _transient(run) for run in RUNS}
    study = converges(lambda run: results[run][0], RUNS, exact=float(exact[0]))
    for run, error in zip(RUNS, study.errors, strict=True):
        bound = _partitioned_bound(run)
        skin_error = abs(results[run][1] - float(exact[1]))
        assert max(error, skin_error) <= bound, (run.dt_s, error, skin_error, bound)
    deviations = [abs(order - 1.0) for order in study.orders]
    assert deviations == sorted(deviations, reverse=True), study.orders  # the order tends to 1 as Δt falls


def _rounding_bound(value: float, steps: int) -> float:
    return 8.0 * steps * float(np.spacing(value))


def test_with_effectors_fixed_the_steady_state_is_its_closed_form_and_stays_there():
    steady = PLANT.steady()
    tc, ts = (float(v) for v in steady)
    rig = Rig(Fixed(), _body(area=AREA, c_skin=C_SKIN, c_core=C_CORE, emissivity=0.0), RESERVOIR, {
        CORE: tc, SKIN: ts, "warmth.skin_blood_flow": FLOW, "warmth.sweat_rate": SWEAT, "warmth.metabolic_rate": MADE,
        EXCHANGE: T3.tick_seconds * (K * (tc - ts) - E),
    })  # fmt: skip
    for _ in range(100):
        rig.step(T3.tick_seconds)
    after = rig.state()
    assert abs(after[0] - tc) <= _rounding_bound(tc, 100), (after, steady)
    assert abs(after[1] - ts) <= _rounding_bound(ts, 100), (after, steady)


# -- the shipped initials: warmth's idle steady state with the stand-in on --------------------------------------------

HUMAN = load_archetype(ROOT / "content" / "bodies" / "human.yaml", tick_us=T3.tick_us)
# the skin's emissivity over its whole area: ε over the share Ar/AD that radiates, as tissue reads it (O279 amendment 9)
RADIATING_EMISSIVITY = HUMAN.thermal.skin_emissivity * HUMAN.thermal.radiating_fraction


def _commands(core: float, skin: float) -> dict[str, float]:
    """The shipped stand-in's commands for a body at ``core`` with every skin point at ``skin``."""
    effectors = {e: np.zeros(1) for e in FILE.effectors}
    points = np.full(len(HUMAN.skin), skin)
    Warmth().control(ControlStep(FILE.stand_in, {e: f.range for e, f in FILE.effectors.items()},
                                 {"core": np.array([core])}, {SKIN: points}, effectors))  # fmt: skip
    return {e: float(v[0]) for e, v in effectors.items()}


def _bisect(f: Any, lo: float, hi: float) -> float:
    """A root of ``f`` between ``lo`` and ``hi``, where it changes sign, to the last bit two floats can split."""
    f_lo = f(lo)
    assert (f_lo > 0) != (f(hi) > 0), (lo, hi)
    while (mid := (lo + hi) / 2.0) not in (lo, hi):
        if (f(mid) > 0) == (f_lo > 0):
            lo = mid
        else:
            hi = mid
    return mid


def _net_w(core: float, skin: float) -> float:
    """What the body makes less what it evaporates, under the stand-in's commands, floored at basal as the plant is."""
    c = _commands(core, skin)
    return max(c["metabolic_rate"], HUMAN.thermal.basal_w) - c["sweat_rate"] / 60.0 / 1000.0 * LATENT


def _skin_at(core: float) -> float:
    """The skin temperature every point holds at steady state: its loss per m² to the reservoir, convection and
    radiation, is the net heat per m² of the whole skin (each point's perfusion is its share of flow by area)."""
    area, eps, t_a = math.fsum(p.area_m2 for p in HUMAN.skin), RADIATING_EMISSIVITY, RESERVOIR.air_k

    def residual(skin: float) -> float:
        lost = RESERVOIR.h_c_w_m2_k * (skin - t_a) + eps * SIGMA_W_M2_K4 * (skin**4 - t_a**4)
        return lost - _net_w(core, skin) / area

    return _bisect(residual, 250.0, 320.0)


def _idle_steady() -> tuple[float, float]:
    """The core and skin where the core's balance closes too: what it makes is what blood carries to the skin."""

    def residual(core: float) -> float:
        skin = _skin_at(core)
        c = _commands(core, skin)
        return max(c["metabolic_rate"], HUMAN.thermal.basal_w) - BLOOD * c["skin_blood_flow"] * (core - skin)

    core = _bisect(residual, 305.0, 311.0)
    return core, _skin_at(core)


def _digits(written: float) -> float:
    """Half a unit in the last decimal place ``written`` was given with: the data file's rounding."""
    text = repr(written)
    places = len(text.split(".")[1]) if "." in text else 0
    return 0.5 * 10.0**-places


def test_the_human_s_initials_are_warmth_s_idle_steady_state_with_the_stand_in_on():
    """The core's, each effector's and the exchange's per m² (the steady perfusion per landing, a tick's net heat
    over the whole skin) each equal the re-solve to the digits the file wrote them with."""
    core, skin = _idle_steady()
    commands = _commands(core, skin)
    area = math.fsum(p.area_m2 for p in HUMAN.skin)
    solved = {
        ("core", FILE.stores["core"].initial["human"]): core,
        **{(e, FILE.effectors[e].initial["human"]): v for e, v in commands.items()},
        ("skin", FILE.exchanges["skin"].initial["human"]): T3.tick_seconds * _net_w(core, skin) / area,
    }
    for (name, written), value in solved.items():
        assert abs(written - value) <= _digits(written), (name, written, value)
    assert (commands["sweat_rate"], commands["metabolic_rate"]) == (0.0, HUMAN.thermal.basal_w)  # idle: no regulation


# -- the rows' rounding: core_temperature and tissue_temperature (sem_stimuli.md §2.2, O278) --------------------------

QUANTUM_K = 0.01  # both rows' quantum, °C: half of it covers the solve's error bound at the step, derived below
DILATED = 8.0  # L/min: skin blood flow's ceiling, the effector range's widest step from idle (the bound's worst case)


def _linear_human(flow: float) -> tuple[TwoNode, float, tuple[float, float]]:
    """The human under warmth's plant and tissue at fixed effectors (``flow`` L/min, basal made, nothing evaporated),
    its radiation linearised at the idle skin, since the closed form needs a linear sink; its skin area; and the idle
    state it starts from (the core's initial, the skin steady under it)."""
    core = FILE.stores["core"].initial["human"]
    start = (core, _skin_at(core))
    area = math.fsum(p.area_m2 for p in HUMAN.skin)
    h_r = 4.0 * RADIATING_EMISSIVITY * SIGMA_W_M2_K4 * start[1] ** 3
    c_skin, c_core = math.fsum(HUMAN.thermal.skin_capacity_j_k), HUMAN.thermal.core_capacity_j_k
    made = HUMAN.thermal.basal_w
    return (
        TwoNode(BLOOD * flow, area * (RESERVOIR.h_c_w_m2_k + h_r), made, 0.0, c_core, c_skin, RESERVOIR.air_k),
        area,
        start,
    )


def test_both_rows_quanta_cover_the_solve_s_error_at_the_step_and_the_shipped_step_stays_within_it():
    """O278: each row's rounding is derived from its solve's error at the step, before measuring. Derived: the
    partitioned step's componentwise bound over the widest command step the effector ranges allow (idle to full
    dilation; it peaks within 600 s), 2.18 mK for the core and 2.39 mK for the skin, under half of 0.01 °C. Measured:
    the shipped 0.1 s step against the closed form stays within that bound, which is tight here. Plant: couple the
    exchange to the core before its step (red: 2.83 and 3.40 mK, measured)."""
    plant, area, start = _linear_human(DILATED)
    steps = round(600.0 / T3.tick_seconds)
    bound = plant.bound(start, T3.tick_seconds, steps)
    assert np.all(bound <= QUANTUM_K / 2.0), bound
    linear = Reservoir(air_k=RESERVOIR.air_k, h_c_w_m2_k=plant.h / area)  # ε 0 below: all of h in the reservoir
    tc, ts = start
    rig = Rig(Fixed(), _body(area=area, c_skin=plant.c_skin, c_core=plant.c_core, emissivity=0.0), linear, {
        CORE: tc, SKIN: ts, "warmth.skin_blood_flow": DILATED, "warmth.sweat_rate": 0.0,
        "warmth.metabolic_rate": plant.made, EXCHANGE: T3.tick_seconds * plant.k * (tc - ts),
    })  # fmt: skip
    worst = np.zeros(2)
    for n in range(steps):
        rig.step(T3.tick_seconds)
        worst = np.maximum(worst, np.abs(np.array(rig.state()) - plant.exact((n + 1) * T3.tick_seconds, start)))
    # the bound is tight here (G ≥ 0 and τ of one sign), so the scheme's rounding gets its allowance
    assert np.all(worst <= bound + _rounding_bound(tc, steps)), (worst, bound)


def _through_the_row(kelvin: float) -> float:
    """A value as its row carries it: in celsius, an int64 count of the row's quantum, ties to even (§5), back in K."""
    return float(np.round((kelvin - CELSIUS_ZERO_K) / QUANTUM_K)) * QUANTUM_K + CELSIUS_ZERO_K


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="The SEM stimulus laws step (checklists.md): the stand-in reads the core and the skin raw, a plain mean "
    "over points, not through core_temperature's and thermo_skin's rows (area pooling, celsius, the 0.01 °C quantum)",
)
def test_the_stand_in_reads_the_core_and_the_skin_through_their_rows_one_tick_late():
    """O277 amendment 6 (Q-B): until Maxim drives the effectors, the stand-in sees what an agent would, the rows as the
    tick found them: the core's row, and the skin pooled by area. Its commands for a body whose skin varies by point,
    off the quantum, are the commands for those row values."""
    core = FILE.stores["core"].initial["human"] + 0.0123456
    skin = np.array([294.0 + 6.0 * (i % 7) / 7.0 + 0.00123 * i for i in range(len(HUMAN.skin))])
    areas = np.array([p.area_m2 for p in HUMAN.skin])
    rig = Rig(Warmth(), HUMAN, RESERVOIR, {CORE: core, SKIN: skin})
    rig.step(T3.tick_seconds)
    commanded = {e: float(rig.store.read(f"warmth.{e}", 1)[0]) for e in FILE.effectors}
    pooled = math.fsum(areas * skin) / math.fsum(areas)
    assert commanded == pytest.approx(_commands(_through_the_row(core), _through_the_row(pooled)), rel=1e-9)


# -- on the shipped path: the game's needs in a simulation -------------------------------------------------------------


def _points(sim: Simulation, name: str) -> np.ndarray:
    return cast(np.ndarray, sim.checkpoint().bodies.points[name][1])  # type: ignore[attr-defined]


def test_a_joined_human_holds_still_through_its_first_second_at_ambient():
    """PH2-N3: a body joins at warmth's idle steady state, its skin solved steady at its join tick from the exchange its
    join wrote, so its first second moves it only by the file's rounding. Derived before measuring, the most each node
    can move: the offset the written digits leave from the true steady state (the core's own digits; the skin's from
    the exchange's digits per landing and the core's carried by blood, each over the skin's conductance per m²) plus
    8 ulps a step of rounding. Plant: land a zero exchange on the join tick (red, measured)."""
    sim = start(needs=data.needs(T3.tick_us))
    assert sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes[0].success
    core, skin = _points(sim, CORE).copy(), _points(sim, SKIN).copy()
    for _ in range(10):  # one second
        sim.step([])
    written_core = FILE.stores["core"].initial["human"]
    written_exchange = FILE.exchanges["skin"].initial["human"]
    flow = FILE.effectors["skin_blood_flow"].initial["human"]
    area = math.fsum(p.area_m2 for p in HUMAN.skin)
    eps, t_a = RADIATING_EMISSIVITY, RESERVOIR.air_k
    conductance = RESERVOIR.h_c_w_m2_k + eps * SIGMA_W_M2_K4 * (skin**2 + t_a**2) * (skin + t_a)  # W/(m² K)
    carried = BLOOD * flow / area * _digits(written_core)  # W/m² of perfusion the core's rounding moves
    skin_offset = (_digits(written_exchange) / T3.tick_seconds + carried) / conductance
    assert abs(float(_points(sim, CORE)[0]) - float(core[0])) <= _digits(written_core) + _rounding_bound(core[0], 10)
    assert np.all(np.abs(_points(sim, SKIN) - skin) <= skin_offset + 8.0 * 10 * np.spacing(skin))


# -- the plant's floor and the stand-in's directions -------------------------------------------------------------------


def _plant(command_w: float) -> tuple[float, float, dict[str, float]]:
    """One plant step of 1 s with no blood flow and no sweat: the core's gain is what the body made, and booked."""
    body = _body(area=AREA, c_skin=C_SKIN, c_core=C_CORE, emissivity=0.0, basal=80.0)
    core, exchange = np.array([310.0]), np.zeros(1)
    booked: dict[str, float] = {}
    means = {"metabolic_rate": command_w, "skin_blood_flow": 0.0, "sweat_rate": 0.0}
    Warmth().plant(PlantStep(1.0, FILE.stores, FILE.params, {"core": core}, means, {}, {SKIN: np.array([300.0])},
                             {"skin": exchange}, body, booked))  # fmt: skip
    return float(core[0] - 310.0) * C_CORE, float(exchange[0]), booked


@pytest.mark.parametrize(("command", "made"), [(0.0, 80.0), (79.0, 80.0), (80.0, 80.0), (250.0, 250.0)])
def test_the_body_makes_at_least_its_basal_heat_whatever_commands_it(command, made):
    """Bio-faithful N-2: the floor is the plant's, per archetype, so it covers a join's initial and any controller's
    command alike. With no flow the exchange stays empty and the core gains the heat made, to rounding."""
    gained, exchange, booked = _plant(command)
    assert exchange == 0.0
    assert booked == {"metabolic": made, "evaporation": 0.0}
    assert math.isclose(gained, made, rel_tol=0.0, abs_tol=float(np.spacing(310.0)) * C_CORE)


def test_each_term_is_its_own_heat_and_perfusion_stays_apart_from_evaporation():
    """The checklist's per-term ledger plant: one plant step of 1 s with blood flowing and sweat on. The core loses
    exactly the perfusion it sends; the exchange carries that perfusion less the evaporation, which leaves from the
    skin; and each booked term is its own heat (perfusion is held, never booked). The closure test sees only the
    sum, so a bug that moves evaporation onto the core goes unseen there. Plant: take evaporation off the core instead
    of the exchange (red, measured)."""
    body = _body(area=AREA, c_skin=C_SKIN, c_core=C_CORE, emissivity=0.0, basal=80.0)
    core, skin, exchange = np.array([310.0]), np.array([300.0]), np.zeros(1)
    booked: dict[str, float] = {}
    means = {"metabolic_rate": 100.0, "skin_blood_flow": FLOW, "sweat_rate": SWEAT}
    Warmth().plant(PlantStep(1.0, FILE.stores, FILE.params, {"core": core}, means, {}, {SKIN: skin},
                             {"skin": exchange}, body, booked))  # fmt: skip
    perfusion = K * (float(core[0]) - 300.0)  # W, against the core's new value: the core is implicit in it
    rounding = float(np.spacing(310.0)) * C_CORE
    assert math.isclose((float(core[0]) - 310.0) * C_CORE, 100.0 - perfusion, rel_tol=0.0, abs_tol=rounding)
    assert math.isclose(float(exchange[0]), perfusion - E, rel_tol=0.0, abs_tol=rounding)
    assert booked == {"metabolic": 100.0, "evaporation": -E}


def _stand_in(core: float, skin: float) -> dict[str, float]:
    return _commands(core, skin)


def test_the_stand_in_constricts_and_shivers_in_the_cold_and_dilates_and_sweats_in_the_heat():
    """Gagge's two-node control, by direction (BF-8): a cold core under cold skin shivers with the flow constricted and
    no sweat; a warm core under warm skin dilates and sweats at resting heat. Its set points come from the file."""
    sp = {k: float(v["value"]) for k, v in FILE.stand_in.items()}  # type: ignore[arg-type]
    cold = _stand_in(sp["core_set_point"] - 0.5, sp["skin_set_point"] - 5.0)
    warm = _stand_in(sp["core_set_point"] + 0.5, sp["skin_set_point"] + 2.0)
    assert cold["metabolic_rate"] > sp["resting_metabolism"]
    assert cold["sweat_rate"] == 0.0
    assert cold["skin_blood_flow"] < sp["basal_blood_flow"] < warm["skin_blood_flow"]
    assert warm["sweat_rate"] > 0.0
    assert warm["metabolic_rate"] == sp["resting_metabolism"]


def test_the_stand_in_s_commands_stop_at_each_effector_s_range():
    """The range is the ceiling (bodies.md §6.4): a core 20 K hot asks for more flow and sweat than any body gives."""
    hot = _stand_in(330.0, 320.0)
    assert (hot["skin_blood_flow"], hot["sweat_rate"]) == (FILE.effectors["skin_blood_flow"].range.hi,
                                                         FILE.effectors["sweat_rate"].range.hi)  # fmt: skip


def test_warmth_s_core_is_perceivable_and_its_commands_are_not():
    """O278: the core is `core_temperature`'s source; an effector is the NPC's own command, never a stimulus."""
    sensed = {f.name: f.perceivable for f in data.needs(T3.tick_us).fields}
    assert sensed[CORE]
    assert sensed[SKIN]
    assert not any(sensed[f"warmth.{e}"] for e in FILE.effectors)


# -- the `bodies` ledger ----------------------------------------------------------------------------------------------

ZERO_C_K = 273.15  # the world's heat reference, 0 °C (`heat.heat_energy_j`)


def _content_j(core: np.ndarray, skin: np.ndarray, exchange: np.ndarray) -> float:
    """A body's heat above 0 °C: its core, its skin nodes, and what warmth wrote that tissue hasn't landed yet."""
    columns = np.array(HUMAN.thermal.skin_capacity_j_k)
    return math.fsum(
        [HUMAN.thermal.core_capacity_j_k * (float(core[0]) - ZERO_C_K), *(columns * (skin - ZERO_C_K)), *exchange]
    )


def _closure_bound(ticks: int, core_k: float, skin_k: np.ndarray) -> float:
    """8 roundings a node a tick, half an ulp of its C·T each, over every tick."""
    per_tick = HUMAN.thermal.core_capacity_j_k * float(np.spacing(core_k))
    per_tick += math.fsum(np.array(HUMAN.thermal.skin_capacity_j_k) * np.spacing(skin_k))
    return 8.0 * ticks * per_tick


@pytest.mark.parametrize(
    "seconds",
    [60, pytest.param(3600, marks=[pytest.mark.slow, pytest.mark.skipif(not ALL_TIERS, reason="a world hour")])],
)
def test_the_bodies_ledger_closes_from_a_join_over_its_span(seconds):
    """O277 C5, amendment 7: the heat a body holds, measured from 0 °C, is what its terms booked and nothing else: the
    join term (its core and its exchanges from the applier, its skin from tissue's steady solve), then metabolism,
    evaporation and the reservoir, tick by tick. The checklist's span is a world hour (slow); a minute runs always.
    Plants: compute perfusion in tissue too; drop the metabolic source from the core but not its booking; book no
    join from the applier (each red, measured)."""
    sim = start(needs=data.needs(T3.tick_us))
    booked = [math.fsum(sim.step([join(1, tick=sim.tick, key="runner_a")]).ledger[1].values())]
    for _ in range(seconds * 10 - 1):
        booked.append(math.fsum(sim.step([]).ledger[1].values()))
    core, skin, exchange = _points(sim, CORE), _points(sim, SKIN), _points(sim, EXCHANGE)
    residual = _content_j(core, skin, exchange) - math.fsum(booked)
    assert abs(residual) <= _closure_bound(len(booked), float(core[0]), skin), residual


def test_a_checkpoint_taken_on_the_join_tick_restores_and_steps_bit_identical():
    """Wire W-2: a body's join tick leaves its skin solved steady and `warmth.skin` written for its next landing; both
    are saved, so a checkpoint taken then steps as the live run does, digest for digest. Plant: save the exchange as
    zeros (red, measured: the restore refuses the state against the checkpoint's digests, member 8)."""
    live = start(needs=data.needs(T3.tick_us))
    assert live.step([join(1, tick=live.tick, key="runner_a")]).outcomes[0].success
    restored = Simulation.restore(live.checkpoint())
    for _ in range(30):
        assert restored.step([]).digest == live.step([]).digest


def _a_joined_human_after(dx_m: float, ticks: int) -> dict[str, np.ndarray]:
    sim = Simulation.from_documents(
        documents(), dx_m=dx_m, config=T3, needs=data.needs(T3.tick_us), laws=DEFAULT_LAWS, rows=()
    )
    assert sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes[0].success
    for _ in range(ticks):
        sim.step([])
    return {name: _points(sim, name) for name in (CORE, SKIN, EXCHANGE, *(f"warmth.{e}" for e in FILE.effectors))}


def test_the_body_s_heat_is_the_same_on_every_grid():
    """The checklist's cross-tier test of the plant: warmth and tissue read no cell (a fixed reservoir, PH2-S1), so a
    joined human's every warmth and tissue row after a minute is bit-identical at every grid spacing. Plant: make
    tissue's step depend on the grid it is handed (red, measured)."""
    rows = {dx: _a_joined_human_after(dx, 600) for dx in ALL_SPACINGS}
    first = rows[ALL_SPACINGS[0]]
    for dx, at in rows.items():
        assert all(np.array_equal(at[name], first[name]) for name in first), dx


def _runs(sim: Simulation, records: list[Any] | None = None) -> tuple[bool, int]:
    report = sim.step(records or [])
    return report.physics, report.work.frames_published


def test_a_store_law_runs_a_tick_only_while_its_store_holds_a_row():
    """O282's cause (3): tissue and warmth are due every tick, so a tick with no record, no physics and nothing busy
    runs, publishing its frame, while a body's rows are in their store, and is quiet before it joins and after it
    leaves. Plant: drop cause (3) from ``Simulation.step`` (red: the body's ticks go quiet)."""
    sim = Simulation.from_documents(
        documents(), dx_m=0.2, config=T3, needs=data.needs(T3.tick_us), laws=DEFAULT_LAWS, rows=()
    )
    assert [_runs(sim) for _ in range(4)] == [(False, 1), (False, 0), (False, 0), (False, 0)]  # tick 1: items rest
    assert _runs(sim, [join(1, tick=sim.tick, key="runner_a")]) == (True, 1)  # tick 5, physics, with the join
    assert [_runs(sim) for _ in range(4)] == [(False, 1)] * 4  # ticks 6-9: the store holds the body's rows
    assert _runs(sim, [Leave(apply_tick=sim.tick, actor_id=1)]) == (True, 1)  # tick 10
    assert [_runs(sim) for _ in range(4)] == [(False, 0)] * 4  # ticks 11-14: its store is empty again


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="O274: body irradiance is split out of 3b into its own PR stacked on it (owner, 2026-12-24, relayed: "
    "'agreed on splitting irradiance out'); until it lands no body absorbs a source's radiant flux, so the `bodies` "
    "ledger's `irradiance` term stays zero. Flips when that PR's law books the flux.",
)
def test_a_body_beside_a_fire_books_the_radiant_flux_it_absorbs():
    """O274: in the shipped session's fires (the pilot kindled at the south wall, its bodies a metre or two away),
    every tick a source burns books a positive `irradiance` term for each body (`bodies.md` §8.2)."""
    sim, schedule = start(needs=data.needs(T3.tick_us)), session()
    burning: list[float] = []
    for tick in range(1, TICKS + 1):
        report = sim.step(schedule.get(tick, []))
        if world_of(sim).sources:
            burning.extend(terms.get("irradiance", 0.0) for terms in report.ledger.values())
    assert burning, "the session's fire never burned: the gate would test nothing"
    assert min(burning) > 0.0


def test_the_shipped_needs_are_built_from_a_file_for_each_and_no_other():
    """`inputs.needs`, the core's reader of the game's need files: each shipped need's document, read by the need file's
    format, and refused when one is missing or one names a need the engine doesn't ship."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    assert [n.name for n in inputs.needs({"warmth": document}, tick_us=T3.tick_us).needs] == ["warmth"]
    with pytest.raises(Refused) as missing:
        inputs.needs({}, tick_us=T3.tick_us)
    assert (missing.value.code, missing.value.field) == (RefusalCode.MISSING_FIELD, "needs")
    with pytest.raises(Refused) as unknown:
        inputs.needs({"warmth": document, "hunger": document}, tick_us=T3.tick_us)
    assert (unknown.value.code, unknown.value.field) == (RefusalCode.UNKNOWN_KIND, "needs")


def test_the_needs_gate_reads_each_shipped_need_s_file_from_its_directory(tmp_path):
    """`read_need_documents`, the file gate: ``<name>.yaml`` for each shipped need, as parsed, and a missing file is an
    error naming it, never a world without that need; the core judges each at the tick."""
    shipped = ROOT / "data" / "needs" / "warmth.yaml"
    (tmp_path / "warmth.yaml").write_bytes(shipped.read_bytes())
    documents = read_need_documents(tmp_path)
    assert documents == {"warmth": yaml.safe_load(shipped.read_text())}
    with pytest.raises(Refused) as uneven:
        inputs.needs(documents, tick_us=7)  # 0.1 s is no whole number of 7 us ticks
    assert (uneven.value.code, uneven.value.field) == (RefusalCode.OUT_OF_RANGE, "cadence_s")
    (tmp_path / "warmth.yaml").unlink()
    with pytest.raises(FileNotFoundError, match=r"warmth\.yaml"):
        read_need_documents(tmp_path)
