"""Warmth (`bodies.md` §8.2, §11; O277): the core node and tissue's skin nodes, coupled through ``warmth.skin``.

Verification first, each bar derived from the scheme's error before measuring (AGENTS.md, B30):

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

import copy
import dataclasses
import itertools
import math
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest
import yaml

from maxim_overdrive import data
from simcore.adapters.loaders import MAX_NEED_FILES, load_archetype, load_need_file, load_tissue, read_need_documents
from simcore.core import inputs, physics
from simcore.core.body.need_files import NEED_FILE, NeedFile
from simcore.core.body.needs.initial import initial_values, joined_heat_j
from simcore.core.body.needs.module import Constant, ControlStep, PlantStep, require_constants
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.needs.run import NeedLaw, laws
from simcore.core.body.needs.warmth import METABOLIC, Warmth
from simcore.core.body.reservoir import CELSIUS_ZERO_K, Reservoir
from simcore.core.body.store import SKIN, BodiesDraft, Points, SkinBoundExceeded, StoreBoundExceeded
from simcore.core.body.tissue import SIGMA_W_M2_K4, SteadySolveFailed, Tissue
from simcore.core.config import T3
from simcore.core.law import LawInputs
from simcore.core.lines import Leave
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.core.stimuli.schema import CORE_TEMPERATURE, TISSUE_TEMPERATURE
from simcore.verify import Run, converges
from tests._log import TICKS, documents, join, session, start
from tests._sim import world_of
from tests.conftest import ALL_SPACINGS, ALL_TIERS

ROOT = Path(__file__).resolve().parents[1]
FILE = load_need_file(ROOT / "data" / "needs" / "warmth.yaml")
RESERVOIR = load_tissue(ROOT / "data" / "world" / "tissue.yaml")
BLOOD = float(FILE.params["blood_conductance"]["value"])  # type: ignore[arg-type]  # W/K per L/min
LATENT = float(FILE.params["latent_heat"]["value"])  # type: ignore[arg-type]  # J/kg
PASSIVE = float(FILE.params["passive_conductance"]["value"])  # type: ignore[arg-type]  # W/(m² K)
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
        with self.store.narrow(physics._STORE_TOKEN, writer, reads=self.store.found().rows):  # stands in for any law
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

    def _modes(self, start: tuple[float, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The eigenvalues λ, the eigenvectors as columns and the start's coefficients on them. The matrix is similar
        to a symmetric one, so both eigenvalues are real and negative, λ = tr/2 ± √(tr²/4 - det), each with the
        eigenvector (a₀₁, λ - a₀₀)."""
        a = np.array(
            [[-self.k / self.c_core, self.k / self.c_core], [self.k / self.c_skin, -(self.k + self.h) / self.c_skin]]
        )
        tr, det = a[0, 0] + a[1, 1], a[0, 0] * a[1, 1] - a[0, 1] * a[1, 0]
        root = math.sqrt(tr * tr / 4.0 - det)
        lam = np.array([tr / 2.0 - root, tr / 2.0 + root])
        v = np.array([[a[0, 1], a[0, 1]], [lam[0] - a[0, 0], lam[1] - a[0, 0]]])
        return lam, v, np.linalg.solve(v, np.array(start) - self.steady())

    def exact(self, t: float, start: tuple[float, float]) -> np.ndarray:
        """y(t) = y* + Σ cᵢ·vᵢ·exp(λᵢt): the closed form."""
        lam, v, c = self._modes(start)
        return cast(np.ndarray, self.steady() + (v * np.exp(lam * t)) @ c)

    def exact_many(self, times: np.ndarray, start: tuple[float, float]) -> np.ndarray:
        """`exact` at each of ``times``, one row per time, the modes found once."""
        lam, v, c = self._modes(start)
        return cast(np.ndarray, self.steady() + (np.exp(np.outer(times, lam)) * c) @ v.T)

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
K = BLOOD * FLOW + PASSIVE * AREA  # W/K: blood, and the tissue between (Gagge 1986)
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
    ranges = {e: f.range for e, f in FILE.effectors.items()}
    stores = {"core": np.array([core])}
    Warmth().control(ControlStep(stand_in=FILE.stand_in, ranges=ranges, stores=stores, reads={SKIN: points},
                                 effectors=effectors))  # fmt: skip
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
        area = math.fsum(p.area_m2 for p in HUMAN.skin)
        conductance = BLOOD * c["skin_blood_flow"] + PASSIVE * area
        return max(c["metabolic_rate"], HUMAN.thermal.basal_w) - conductance * (core - skin)

    core = _bisect(residual, 300.0, 311.0)
    return core, _skin_at(core)


def _digits(written: float) -> float:
    """Half a unit in the last decimal place ``written`` was given with: the data file's rounding."""
    text = repr(written)
    places = len(text.split(".")[1]) if "." in text else 0
    return 0.5 * 10.0**-places


def test_the_human_s_initials_are_warmth_s_idle_steady_state_with_the_stand_in_on():
    """The core's, each effector's and the exchange's per m² (the steady conduction per landing, a tick's net heat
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
    # 20 °C air: no sweat, and the core sits below its set point, so the stand-in shivers (+55%); untuned, as the
    # owner ruled (O277 amendment 10; known_gaps/warmth-s-resting-skin-is-2-4-k-cold.md)
    assert commands["sweat_rate"] == 0.0
    assert commands["metabolic_rate"] > HUMAN.thermal.basal_w


# -- the rows' rounding: core_temperature and tissue_temperature (sem_stimuli.md §2.2, O278) --------------------------

# Each row's quantum, read from its one declaration so this derivation and the rows can't disagree (checklists.md):
# its half covers its node's error (O278 am. 3). A step in celsius is a step in kelvin.
SKIN_QUANTUM_K, CORE_QUANTUM_K = TISSUE_TEMPERATURE.quantum, CORE_TEMPERATURE.quantum
PEAK_S = 600.0  # every corner pair's bound peaks inside it (derived below)
Command = tuple[float, float, float]  # skin blood flow (L/min), sweat (g/min), made (W)


def _corners() -> list[Command]:
    """The effector box's corners, what is made floored at basal as the plant floors it: where the searches look for
    each node's worst. The error is not affine in the command (it is concave along a stretch of flow, delta 1 D-3), so
    a corner is where the worst was found, not where it must be."""
    flow, sweat, made = (FILE.effectors[e].range for e in ("skin_blood_flow", "sweat_rate", "metabolic_rate"))
    basal = HUMAN.thermal.basal_w
    return list(itertools.product((flow.lo, flow.hi), (sweat.lo, sweat.hi), (max(made.lo, basal), made.hi)))


def _linear_human(command: Command) -> TwoNode:
    """The human under warmth's plant and tissue at a fixed command, its radiation linearised at the idle skin, since
    the closed form needs a linear sink."""
    flow, sweat, made = command
    area = math.fsum(p.area_m2 for p in HUMAN.skin)
    h_r = 4.0 * RADIATING_EMISSIVITY * SIGMA_W_M2_K4 * _skin_at(FILE.stores["core"].initial["human"]) ** 3
    c_skin, c_core = math.fsum(HUMAN.thermal.skin_capacity_j_k), HUMAN.thermal.core_capacity_j_k
    evaporated = sweat / 60.0 / 1000.0 * LATENT
    return TwoNode(BLOOD * flow + PASSIVE * area, area * (RESERVOIR.h_c_w_m2_k + h_r), made, evaporated, c_core, c_skin,
                   RESERVOIR.air_k)  # fmt: skip


def _in_flight(before: TwoNode, start: tuple[float, float]) -> float:
    """The exchange the old command's plant wrote on the tick before the step, which tissue lands at the step."""
    return T3.tick_seconds * (before.k * (start[0] - start[1]) - before.evaporated)


def _first_step(before: TwoNode, after: TwoNode, start: tuple[float, float]) -> np.ndarray:
    """The partitioned step at ``after``'s command landing ``before``'s exchange: the skin, then the core against it."""
    dt, (tc, ts) = T3.tick_seconds, start
    ts1 = (after.c_skin * ts + _in_flight(before, start) + dt * after.h * after.t_a) / (after.c_skin + dt * after.h)
    tc1 = (after.c_core * tc + dt * (after.made + after.k * ts1)) / (after.c_core + dt * after.k)
    return np.array([tc1, ts1])


def _lagged_bound(before: TwoNode, after: TwoNode, steps: int) -> np.ndarray:
    """Each node's error bound from ``before``'s steady state when the command steps to ``after``'s, derived: the
    first step lands ``before``'s exchange (its defect on the closed form is exact), then e' = G·e + τ componentwise,
    as `TwoNode.bound`; the most each node's bound reaches over the run."""
    dt, start = T3.tick_seconds, (float(before.steady()[0]), float(before.steady()[1]))
    exact = after.exact_many(dt * np.arange(steps + 1), start)
    origin = after.phi(np.zeros(2), dt)  # the step is affine: φ(y) = G·y + φ(0)
    signed = np.column_stack([after.phi(np.eye(2)[i], dt) - origin for i in range(2)])
    g, taus = np.abs(signed), np.abs(exact[2:] - exact[1:-1] @ signed.T - origin)
    e = np.abs(exact[1] - _first_step(before, after, start))
    worst = e.copy()
    for tau in taus:
        e = g @ e + tau
        worst = np.maximum(worst, e)
    return cast(np.ndarray, worst)


def _worst_pairs() -> dict[tuple[Command, Command], np.ndarray]:
    steps = round(PEAK_S / T3.tick_seconds)
    corners = _corners()
    return {(c0, c1): _lagged_bound(_linear_human(c0), _linear_human(c1), steps)
            for c0, c1 in itertools.product(corners, corners) if c0 != c1}  # fmt: skip


def _scheme_errors() -> np.ndarray:
    """Each node's worst error over the corner-to-corner steps, the partitioned scheme itself against the closed form
    from ``before``'s steady state with its exchange in flight: the scheme's own error at the step, in floating point
    (its rounding is under a picokelvin here), where `_lagged_bound` bounds it componentwise. All 56 pairs at once:
    the step is affine, φ(y) = G·y + φ(0)."""
    steps, dt = round(PEAK_S / T3.tick_seconds), T3.tick_seconds
    pairs = [(c0, c1) for c0, c1 in itertools.product(_corners(), _corners()) if c0 != c1]
    olds, news = [_linear_human(c0) for c0, _ in pairs], [_linear_human(c1) for _, c1 in pairs]
    starts = [(float(o.steady()[0]), float(o.steady()[1])) for o in olds]
    origins = np.array([n.phi(np.zeros(2), dt) for n in news])
    gs = np.array([np.column_stack([n.phi(np.eye(2)[i], dt) - n.phi(np.zeros(2), dt) for i in range(2)]) for n in news])
    exact = np.stack([n.exact_many(dt * np.arange(1, steps + 1), s) for n, s in zip(news, starts, strict=True)], axis=1)
    y = np.array([_first_step(o, n, s) for o, n, s in zip(olds, news, starts, strict=True)])
    worst = np.zeros_like(y)
    for row in exact:
        worst = np.maximum(worst, np.abs(y - row))
        y = np.einsum("pij,pj->pi", gs, y) + origins
    return worst.max(axis=0)


# The hold at which the nonlinear (Radau) reference opens its widest core-skin gap, 77.05 K (3b delta 1 Physics, its
# addendum 2, measured): this linearised model opens 76.33 K there, and its own widest hold, 6,831.5 s, moves the skin's
# worst transient by 0.05 mK (delta 2 D2-4)
HOLD_S = 7325.1


def _transient_errors(steps: int = 3000) -> np.ndarray:
    """Each node's worst error after a step from a transient the effector ranges reach: from the steady state of no
    flow, no sweat and the most made, full sweat held ``HOLD_S`` (the skin cools in about 3,000 s, the core in about
    17,000 s, so the core-skin gap opens to 76.3 K here, 77 K nonlinear, over a steady start's 37.7 K), then full
    flow, no sweat: the old exchange lands on the widest gap, e = Δt·(ΔK·gap - ΔE)/C_s. The independent Physics
    reader's searches (corner steps, an interior grid, square waves, two-step sequences,
    `_durable/bodies_heat/core_quantum/report_physics.md`) found none worse. The hold is the closed form's, so only
    the switch's own error is measured."""
    flow, sweat, made = (FILE.effectors[e].range for e in ("skin_blood_flow", "sweat_rate", "metabolic_rate"))
    start, held, after = (_linear_human(c) for c in ((flow.lo, sweat.lo, made.hi), (flow.lo, sweat.hi, made.hi),
                                                      (flow.hi, sweat.lo, made.hi)))  # fmt: skip
    dt, steady = T3.tick_seconds, (float(start.steady()[0]), float(start.steady()[1]))
    there = held.exact_many(np.array([HOLD_S]), steady)[0]
    at = (float(there[0]), float(there[1]))
    y, worst = _first_step(held, after, at), np.zeros(2)
    for row in after.exact_many(dt * np.arange(1, steps + 1), at):
        worst = np.maximum(worst, np.abs(y - row))
        y = after.phi(y, dt)
    return worst


def _skin_ceiling_estimate() -> float:
    """A reasoned estimate of the skin's worst error, not a bound: the lag's closed form, e = Δt·(ΔK·gap + E)/C_s,
    at the widest core-skin gap with the core frozen at its hottest steady state (no flow, no sweat, the most made)
    and the skin at its own steady state under full sweat and no flow against that core."""
    flow, sweat, made = (FILE.effectors[e].range for e in ("skin_blood_flow", "sweat_rate", "metabolic_rate"))
    hot, held, after = (_linear_human(c) for c in ((flow.lo, sweat.lo, made.hi), (flow.lo, sweat.hi, made.hi),
                                                    (flow.hi, sweat.lo, made.hi)))  # fmt: skip
    core = float(hot.steady()[0])
    skin = (held.k * core + held.h * held.t_a - held.evaporated) / (held.k + held.h)
    return T3.tick_seconds * ((after.k - held.k) * (core - skin) + held.evaporated) / held.c_skin


def _shipped(before: Command, after: Command, steps: int) -> tuple[np.ndarray, np.ndarray]:
    """The worst error of each node, the shipped plant and tissue stepping from ``before``'s steady state at
    ``after``'s command with ``before``'s exchange in flight, against the closed form; and the most they part from
    the partitioned scheme the bound is derived for, its lagged first step then φ."""
    old, new = _linear_human(before), _linear_human(after)
    tc, ts = (float(v) for v in old.steady())
    area = math.fsum(p.area_m2 for p in HUMAN.skin)
    linear = Reservoir(air_k=RESERVOIR.air_k, h_c_w_m2_k=new.h / area)  # ε 0 below: all of h in the reservoir
    rig = Rig(Fixed(), _body(area=area, c_skin=new.c_skin, c_core=new.c_core, emissivity=0.0), linear, {
        CORE: tc, SKIN: ts, "warmth.skin_blood_flow": after[0], "warmth.sweat_rate": after[1],
        "warmth.metabolic_rate": after[2], EXCHANGE: _in_flight(old, (tc, ts)),
    })  # fmt: skip
    exact = new.exact_many(T3.tick_seconds * np.arange(1, steps + 1), (tc, ts))
    worst, parted, scheme = np.zeros(2), np.zeros(2), _first_step(old, new, (tc, ts))
    for n in range(steps):
        rig.step(T3.tick_seconds)
        state = np.array(rig.state())
        worst = np.maximum(worst, np.abs(state - exact[n]))
        parted = np.maximum(parted, np.abs(state - scheme))
        scheme = new.phi(scheme, T3.tick_seconds)
    return worst, parted


def test_each_rows_quantum_covers_its_nodes_lagged_bound_and_the_shipped_path_stays_within_it():
    """O278 amendment 3 (D1): each row's rounding is derived from its node's error at the step, with the old
    command's exchange in flight, as the shipped path lands it, over every state the effector ranges admit. From each
    corner's steady state (the 56 corner-to-corner steps): the skin's componentwise bound, 31.81 mK, is tight (the
    first step's lag); the core's, 16.78 mK, is loose, its scheme's own error 1.089 mK. From a transient the ranges
    reach (`_transient_errors`, the independent Physics reader's worst found): the skin's error is 62.4 mK, over
    half of 0.1 °C, so the skin takes 0.2 °C; the core's is 2.05 mK here, from the exact state after the hold, and
    2.08 mK on the nonlinear model from that state (1.89 mK over the whole path, where the hold's own error partly
    cancels), under half of 0.01 °C. Each peaks at an unsurvivable state (Known gap
    body-rows-quanta-are-set-by-unsurvivable-states).
    No proven bound over every reachable state exists (it needs an optimal-control bound): the skin's ceiling is a
    reasoned estimate, the lag's closed form at the widest gap a core frozen at its hottest allows: 89.4 K and
    72.7 mK here, radiation linearised; 90.9 K and 74.0 mK on the nonlinear model (the reader's).
    Measured from the worst start of each node and from idle: the shipped 0.1 s step is the scheme to rounding.
    Plants: write the exchange against the core before its step (red: the shipped path parts from the scheme by
    3.7 mK); a 0.002 °C core quantum (red at the core)."""
    bounds = _worst_pairs()
    skin_pair = max(bounds, key=lambda pair: bounds[pair][1])
    core_pair = max(bounds, key=lambda pair: bounds[pair][0])
    core_scheme, skin_scheme = _scheme_errors()
    assert skin_scheme == pytest.approx(bounds[skin_pair][1], rel=1e-6)  # the skin's componentwise bound is tight
    assert bounds[core_pair][0] > CORE_QUANTUM_K / 2.0  # the core's componentwise bound, 16.78 mK, is loose...
    assert core_scheme <= CORE_QUANTUM_K / 2.0  # ...so its rounding is its scheme's own error, 1.089 mK
    core_transient, skin_transient = _transient_errors()  # a reachable transient: each node's worst found
    assert core_scheme < core_transient <= CORE_QUANTUM_K / 2.0
    assert skin_scheme < 0.1 / 2.0 < skin_transient <= SKIN_QUANTUM_K / 2.0  # the transient sets the skin's quantum
    assert _skin_ceiling_estimate() <= SKIN_QUANTUM_K / 2.0  # a reasoned estimate, not a proven bound
    idle: Command = (FILE.effectors["skin_blood_flow"].initial["human"], 0.0,
                     FILE.effectors["metabolic_rate"].initial["human"])  # fmt: skip
    steps = round(PEAK_S / T3.tick_seconds)
    for pair in {skin_pair, core_pair, (idle, max(_corners()))}:
        bound = bounds.get(pair, None)
        if bound is None:
            bound = _lagged_bound(_linear_human(pair[0]), _linear_human(pair[1]), steps)
        worst, parted = _shipped(*pair, steps)
        rounding = _rounding_bound(float(_linear_human(pair[0]).steady()[0]), steps)
        assert np.all(parted <= rounding), (pair, parted)  # the shipped path is the scheme the bound is derived for
        assert np.all(worst <= bound + rounding), (pair, worst, bound)


def _through_the_row(kelvin: float, quantum: float) -> float:
    """A value as its row carries it: in celsius, an int64 count of the row's quantum, ties to even (§5), back in K."""
    return float(np.round((kelvin - CELSIUS_ZERO_K) / quantum)) * quantum + CELSIUS_ZERO_K


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="The SEM stimulus laws step (checklists.md): the stand-in reads the core and the skin raw, a plain mean "
    "over points, not through core_temperature's and thermo_skin's rows (area pooling, celsius, their quanta)",
)
def test_the_stand_in_reads_the_core_and_the_skin_through_their_rows_one_tick_late():
    """O277 amendment 6 (Q-B; D3): until Maxim drives the effectors, the stand-in sees what an agent would, the rows
    of tick T's frame: the core's row, and the skin pooled by area, as the tick's step 3 left them. Its commands for a
    body whose skin varies by point, rising with each point's area so the plain and pooled means round to different
    quanta (Executor S2), are the commands for those row values. A precondition miss raises RuntimeError, outside the
    gate's ``raises=``."""
    core = FILE.stores["core"].initial["human"] + 0.0123456
    areas = np.array([p.area_m2 for p in HUMAN.skin])
    skin = 294.0 + 6.0 * (areas - areas.min()) / (areas.max() - areas.min()) + 0.00123 * np.arange(len(areas))
    rig = Rig(Warmth(), HUMAN, RESERVOIR, {CORE: core, SKIN: skin})
    rig.step(T3.tick_seconds)
    commanded = {e: float(rig.store.read(f"warmth.{e}", 1)[0]) for e in FILE.effectors}
    left_core, left_skin = float(rig.store.read(CORE, 1)[0]), rig.store.read(SKIN, 1)
    pooled = math.fsum(areas * left_skin) / math.fsum(areas)
    plain = math.fsum(left_skin) / len(left_skin)
    if _through_the_row(pooled, SKIN_QUANTUM_K) == _through_the_row(plain, SKIN_QUANTUM_K):
        raise RuntimeError(f"the pooled and plain skin means round alike: {pooled}, {plain}")
    rows = _through_the_row(left_core, CORE_QUANTUM_K), _through_the_row(pooled, SKIN_QUANTUM_K)
    assert commanded == pytest.approx(_commands(*rows), rel=1e-9)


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
    """One plant step of 1 s with no blood flow, no passive conductance and no sweat: the core's gain is what the body
    made, and booked."""
    body = _body(area=AREA, c_skin=C_SKIN, c_core=C_CORE, emissivity=0.0, basal=80.0)
    core, exchange = np.array([310.0]), np.zeros(1)
    booked: dict[str, float] = {}
    means = {"metabolic_rate": command_w, "skin_blood_flow": 0.0, "sweat_rate": 0.0}
    insulated = {**FILE.params, "passive_conductance": {"value": 0.0}}
    Warmth().plant(PlantStep(dt_s=1.0, specs=FILE.stores, params=insulated, stores={"core": core}, means=means,
                             plant={}, reads={SKIN: np.array([300.0])}, exchanges={"skin": exchange}, body=body,
                             booked=booked))  # fmt: skip
    return float(core[0] - 310.0) * C_CORE, float(exchange[0]), booked


@pytest.mark.parametrize(("command", "made"), [(0.0, 80.0), (79.0, 80.0), (80.0, 80.0), (250.0, 250.0)])
def test_the_body_makes_at_least_its_basal_heat_whatever_commands_it(command, made):
    """Bio-faithful N-2: the floor is the plant's, per archetype, so it covers a join's initial and any controller's
    command alike. With nothing conducting the exchange stays empty and the core gains the heat made, to rounding."""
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
    Warmth().plant(PlantStep(dt_s=1.0, specs=FILE.stores, params=FILE.params, stores={"core": core}, means=means,
                             plant={}, reads={SKIN: skin}, exchanges={"skin": exchange}, body=body,
                             booked=booked))  # fmt: skip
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
    restored = Simulation.restore(live.checkpoint(), tables={})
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


def test_a_store_its_laws_leave_torn_rolls_the_whole_tick_back(monkeypatch):
    """Code round AD-2: a join tick on which tissue never makes the joiner's skin row leaves the store over different
    actors. The window refuses it before anything commits, so the clock, the bodies and the store stay as they were:
    the same join then gives the digests of a world that never tried it. Plant: run the check after the commit, as
    `Points.commit` did (red: the retried join is refused as a duplicate id)."""
    sims = [
        Simulation.from_documents(
            documents(), dx_m=0.2, config=T3, needs=data.needs(T3.tick_us), laws=DEFAULT_LAWS, rows=()
        )
        for _ in range(2)
    ]
    torn, clean = sims
    for sim in sims:
        sim.step([])
    tick, skin_step, need_step = torn.tick, Tissue._step_body, NeedLaw._step_body

    def skip_skinless(step: Any) -> Any:  # a joiner's skin is never made, so no law may step that body
        def skipping(self: Any, store: Any, *args: Any, **kwargs: Any) -> None:
            if store.has(SKIN, args[0] if step is skin_step else args[1]):
                step(self, store, *args, **kwargs)

        return skipping

    with monkeypatch.context() as m:
        m.setattr(Tissue, "_step_body", skip_skinless(skin_step))
        m.setattr(NeedLaw, "_step_body", skip_skinless(need_step))
        with pytest.raises(ValueError, match="different actors"):
            torn.step([join(1, tick=tick, key="runner_a")])
    assert torn.tick == tick  # the refused tick never moved the clock
    for _ in range(3):
        records = [join(1, tick=tick, key="runner_a")] if torn.tick == tick else []
        report, expected = torn.step(records), clean.step(records)
        assert all(o.success for o in report.outcomes), report.outcomes
        assert report.digest == expected.digest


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
    every tick a source burns books a positive `irradiance` term for each body (`bodies.md` §8.2). A session in which
    no fire burns beside a body raises RuntimeError, outside the gate's ``raises=`` (Executor S1)."""
    sim, schedule = start(needs=data.needs(T3.tick_us)), session()
    burning: list[float] = []
    for tick in range(1, TICKS + 1):
        report = sim.step(schedule.get(tick, []))
        if world_of(sim).sources:
            burning.extend(terms.get("irradiance", 0.0) for terms in report.ledger.values())
    if not burning:
        raise RuntimeError("no fire burned beside a body: the gate would test nothing")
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


def test_the_needs_gate_reads_every_need_file_in_its_directory(tmp_path):
    """`read_need_documents`, the file gate: every ``<name>.yaml`` in the directory, as parsed, keyed by need; the
    core judges each at the tick, refusing a missing shipped need (never a world without it) and an extra one (AD-8:
    a stray file was silently not loaded), and the gate refuses anything else in the directory. Plant: read only the
    shipped needs' files, as before (red: the stray need loads unseen)."""
    shipped = ROOT / "data" / "needs" / "warmth.yaml"
    (tmp_path / "warmth.yaml").write_bytes(shipped.read_bytes())
    documents = read_need_documents(tmp_path)
    assert documents == {"warmth": yaml.safe_load(shipped.read_text())}
    with pytest.raises(Refused) as uneven:
        inputs.needs(documents, tick_us=7)  # 0.1 s is no whole number of 7 us ticks
    assert (uneven.value.code, uneven.value.field) == (RefusalCode.OUT_OF_RANGE, "cadence_s")
    (tmp_path / "hunger.yaml").write_bytes(shipped.read_bytes())
    with pytest.raises(Refused) as extra:
        inputs.needs(read_need_documents(tmp_path), tick_us=T3.tick_us)
    assert (extra.value.code, extra.value.field) == (RefusalCode.UNKNOWN_KIND, "needs")
    (tmp_path / "hunger.yaml").unlink()
    (tmp_path / "warmth.yaml").unlink()
    with pytest.raises(Refused) as missing:
        inputs.needs(read_need_documents(tmp_path), tick_us=T3.tick_us)
    assert (missing.value.code, missing.value.field) == (RefusalCode.MISSING_FIELD, "needs")
    (tmp_path / "couplings").mkdir()  # bodies.md §8.2's directory: refused, not skipped, until a coupling ships
    with pytest.raises(Refused) as stray:
        read_need_documents(tmp_path)
    assert stray.value.code is RefusalCode.BAD_NAME


def test_the_needs_gate_refuses_a_directory_past_its_count_as_it_lists_it(tmp_path):
    """Trust N-C: ``MAX_NEED_FILES``, 64, bounds the listing; a 65th entry is refused with its code as the directory is
    listed, before any file is read: every file is then made unreadable YAML, which a read would refuse with another
    code first (delta 2 D2-N3). Plants: list with no bound, or raise the bound (red: 65 files read)."""
    assert MAX_NEED_FILES == 64
    for n in range(MAX_NEED_FILES):
        (tmp_path / f"n{n:02d}.yaml").write_text("{}\n")
    assert len(read_need_documents(tmp_path)) == MAX_NEED_FILES
    for n in range(MAX_NEED_FILES):
        (tmp_path / f"n{n:02d}.yaml").write_text("[unclosed\n")
    with pytest.raises(Refused) as unread:
        read_need_documents(tmp_path)
    assert unread.value.code is not RefusalCode.OVER_BUDGET  # 64 unreadable files are refused as unreadable
    (tmp_path / "n64.yaml").write_text("[unclosed\n")
    with pytest.raises(Refused) as over:
        read_need_documents(tmp_path)
    assert over.value.code is RefusalCode.OVER_BUDGET


def _warmth_at(cadence_s: float) -> Any:
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    document["law"]["cadence_s"] = cadence_s
    return inputs.needs({"warmth": document}, tick_us=T3.tick_us)


def test_a_need_slower_than_its_plant_is_stable_at_is_refused_as_the_world_is_built():
    """Code round P-2: the exchange lands a period late, so the coupling is stable only while P·Kᵢ ≤ C_sᵢ at the flow
    range's ceiling; the review measured a 600 s cadence diverging (365 K after 40 steps). A cadence just over the
    human's stable period is refused when the laws are built, never inside a tick; one under it is built. Plant:
    drop the check (red: the 600 s need is built)."""
    stable = Warmth().stable_period_s(FILE, HUMAN)
    under = math.floor(stable / T3.tick_seconds) * T3.tick_seconds
    assert len(laws(_warmth_at(round(under, 1)), archetypes=(HUMAN,))) == 1
    for cadence in (round(under + T3.tick_seconds, 1), 600.0):
        with pytest.raises(Refused, match="stable at for archetype human") as over:
            laws(_warmth_at(cadence), archetypes=(HUMAN,))
        assert (over.value.code, over.value.field) == (RefusalCode.OUT_OF_RANGE, "cadence_s")


@pytest.mark.parametrize("coupling", [1e-200, 1e-160])
def test_a_coupling_too_weak_to_bound_the_period_leaves_it_unbounded_without_a_warning(coupling):
    """Delta 3 Trust D3-Z: the flow ceiling times the blood conductance underflowed to 0 with no passive conductance,
    and the period's bound divided by it (a RuntimeWarning, an error under the suite's settings). A point with no
    coupling bounds no period; one with a subnormal coupling bounds it beyond any cadence. Plant: divide every point
    (red: the warning)."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    document["params"]["blood_conductance"]["value"] = coupling
    document["params"]["passive_conductance"]["value"] = 0.0
    document["effectors"]["skin_blood_flow"]["range"] = [0.0, coupling]
    document["effectors"]["skin_blood_flow"]["initial"] = [{"archetype": "human", "value": 0.0}]
    file = NeedFile.from_document(NEED_FILE.read(document, "need file warmth"), name="warmth")
    Warmth().check(file)
    assert Warmth().stable_period_s(file, HUMAN) == math.inf


def _drop(section: str, name: str) -> Any:
    return lambda doc: doc[section].pop(name)


def _set(section: str, name: str, key: str, value: Any) -> Any:
    return lambda doc: doc[section][name].__setitem__(key, value)


def _rename_exchange(doc: dict[str, Any]) -> None:
    doc["exchanges"]["surface"] = doc["exchanges"].pop("skin")


def _add(section: str) -> Any:
    """A constant the law never reads, a copy of one it does."""
    return lambda doc: doc[section].__setitem__("gain", dict(next(iter(doc[section].values()))))


def _aim_exchange_at_store(doc: dict[str, Any]) -> None:
    doc["exchanges"]["skin"]["target"] = "warmth.core"


def _range(
    effector: str, lo: float, hi: float, *, initial: float | None = None, passive: float | None = None
) -> Callable[[dict[str, Any]], None]:
    def edit(doc: dict[str, Any]) -> None:
        doc["effectors"][effector]["range"] = [lo, hi]  # its initial inside it, so the format's own check passes
        start = lo if initial is None else initial
        doc["effectors"][effector]["initial"] = [{"archetype": "human", "value": start}]
        if passive is not None:
            doc["params"]["passive_conductance"]["value"] = passive

    return edit


def _core_bounds(lo: float, hi: float) -> Callable[[dict[str, Any]], None]:
    return lambda doc: doc["stores"]["core"].__setitem__("bounds", [lo, hi])  # the initial, 309.75 K, stays inside


def _drop_section(section: str) -> Callable[[dict[str, Any]], None]:
    return lambda doc: doc.pop(section)


@pytest.mark.parametrize(
    ("edit", "code", "field"),
    [
        (_drop("effectors", "skin_blood_flow"), RefusalCode.DANGLING_REFERENCE, "effectors"),
        (_drop("effectors", "sweat_rate"), RefusalCode.DANGLING_REFERENCE, "effectors"),
        (_drop("effectors", "metabolic_rate"), RefusalCode.DANGLING_REFERENCE, "effectors"),
        (_drop_section("effectors"), RefusalCode.DANGLING_REFERENCE, "effectors"),
        # refused before the member sets, by NeedFile.from_document ("declares no store"): green with either order
        (_drop("stores", "core"), RefusalCode.MISSING_FIELD, "stores"),
    ],
    ids=["no-skin_blood_flow", "no-sweat_rate", "no-metabolic_rate", "no-effectors", "no-core-store"],
)
def test_a_warmth_file_missing_one_of_its_modules_members_is_refused_not_a_crash(edit, code, field):
    """Delta 3 Architecture B-1: ``Warmth.check`` reads its effectors by name, and registration called it before it
    held the file's stores and effectors to the module's, so a file missing one raised a bare ``KeyError`` at the
    gate. Plant: call ``module.check`` before the member sets in ``registry._need`` (red: ``KeyError``)."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    edit(document)
    with pytest.raises(Refused) as refused:
        inputs.needs({"warmth": document}, tick_us=T3.tick_us)
    assert (refused.value.code, refused.value.field) == (code, field), refused.value


@pytest.mark.parametrize(
    ("edit", "code", "field"),
    [
        (_drop("params", "blood_conductance"), RefusalCode.MISSING_FIELD, "params"),
        (_drop("stand_in", "dilation"), RefusalCode.MISSING_FIELD, "stand_in"),
        (_add("params"), RefusalCode.UNKNOWN_FIELD, "params"),
        (_add("stand_in"), RefusalCode.UNKNOWN_FIELD, "stand_in"),
        (_set("params", "blood_conductance", "unit", "K"), RefusalCode.OUT_OF_RANGE, "blood_conductance"),
        (_set("params", "blood_conductance", "value", -1e6), RefusalCode.OUT_OF_RANGE, "blood_conductance"),
        (_set("params", "blood_conductance", "value", 0.0), RefusalCode.OUT_OF_RANGE, "blood_conductance"),
        (_set("params", "latent_heat", "value", -1e12), RefusalCode.OUT_OF_RANGE, "latent_heat"),
        (_set("stand_in", "sweat_skin_scale", "value", 0.0), RefusalCode.OUT_OF_RANGE, "sweat_skin_scale"),
        (_set("stand_in", "skin_weight", "value", 1.5), RefusalCode.OUT_OF_RANGE, "skin_weight"),
        (_set("stand_in", "shivering", "value", -1.0), RefusalCode.OUT_OF_RANGE, "shivering"),
        (_rename_exchange, RefusalCode.DANGLING_REFERENCE, "exchanges"),
        (_aim_exchange_at_store, RefusalCode.DANGLING_REFERENCE, "exchanges"),
        # delta 2 Trust D2-SF1: a negative rate passed (sweat heating the skin by about 2 kW, a negative metabolism),
        # or was refused as a cadence, or divided by zero with no passive conductance
        (_range("sweat_rate", -100.0, -50.0), RefusalCode.OUT_OF_RANGE, "sweat_rate"),
        (_range("metabolic_rate", -400.0, -300.0), RefusalCode.OUT_OF_RANGE, "metabolic_rate"),
        (_range("skin_blood_flow", -5.0, -1.0), RefusalCode.OUT_OF_RANGE, "skin_blood_flow"),
        (_range("skin_blood_flow", -1.0, 0.0, passive=0.0), RefusalCode.OUT_OF_RANGE, "skin_blood_flow"),
        # delta 3 Executor SF-1: a range across zero, and one a hair below it, each with an initial at or above zero,
        # so neither a check on the range's top nor one on the initial passes them
        (_range("sweat_rate", -1.0, 5.0, initial=0.0), RefusalCode.OUT_OF_RANGE, "sweat_rate"),
        (_range("metabolic_rate", -1e-9, 300.0, initial=100.0), RefusalCode.OUT_OF_RANGE, "metabolic_rate"),
        # delta 5 Trust D5-SF1 route d (O289): bounds narrowed to the body's own range passed, and the stand-in drove
        # the core across them (a set point of 311 K under [0, 309.76] at tick 64; 300 K over [309.75, 10000] at tick
        # 2); one widened past core_temperature's valid range, 0-10,000 K (sem_stimuli.md §2.2), passed too
        (_core_bounds(0.0, 309.76), RefusalCode.OUT_OF_RANGE, "bounds"),
        (_core_bounds(309.75, 10_000.0), RefusalCode.OUT_OF_RANGE, "bounds"),
        (_core_bounds(0.0, 100_000.0), RefusalCode.OUT_OF_RANGE, "bounds"),
    ],
)
def test_a_warmth_file_its_law_cannot_run_on_is_refused_at_registration(edit, code, field):
    """Trust S1 (PR 3a's SF-2 for every module): each edit passed the gate and raised inside a later tick's window
    (KeyError, ZeroDivisionError, StoreBoundExceeded) or ran unphysical; now registration refuses it. Plant: skip
    ``Warmth.check`` (red: every case registers but the exchange aimed at a store, which the registry's own exchange
    check already refuses, measured). The module's own gate refuses each the same way, so the refusal is its."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    edit(document)
    with pytest.raises(Refused) as refused:
        inputs.needs({"warmth": document}, tick_us=T3.tick_us)
    assert (refused.value.code, refused.value.field) == (code, field), refused.value
    file = NeedFile.from_document(NEED_FILE.read(document, "need file warmth"), name="warmth")
    with pytest.raises(Refused) as direct:
        Warmth().check(file)
    assert (direct.value.code, direct.value.field) == (code, field), direct.value


_GAIN = {"gain": Constant("W/K", lo=0.0, hi=10.0, lo_open=True)}


@pytest.mark.parametrize(
    ("given", "code", "field"),
    [
        ({}, RefusalCode.MISSING_FIELD, "params"),
        (
            {"gain": {"unit": "W/K", "value": 1.0}, "spare": {"unit": "W/K", "value": 1.0}},
            RefusalCode.UNKNOWN_FIELD,
            "params",
        ),
        ({"gain": {"unit": "K", "value": 1.0}}, RefusalCode.OUT_OF_RANGE, "gain"),
        ({"gain": {"unit": "W/K", "value": 0.0}}, RefusalCode.OUT_OF_RANGE, "gain"),  # an open lower bound excludes it
        ({"gain": {"unit": "W/K", "value": 10.5}}, RefusalCode.OUT_OF_RANGE, "gain"),
    ],
)
def test_require_constants_refuses_each_constant_its_law_cannot_read(given, code, field):
    """`require_constants`, the gate every module's ``check`` reads its constants through, on its own edges: a missing
    or stray constant, another unit, an open lower bound's own value and a value over the upper bound."""
    with pytest.raises(Refused) as refused:
        require_constants("need test", "params", given, _GAIN)
    assert (refused.value.code, refused.value.field) == (code, field), refused.value


def test_require_constants_admits_a_closed_bound_and_the_upper_bound_itself():
    closed = {"gain": Constant("W/K", lo=0.0, hi=10.0)}
    require_constants("need test", "params", {"gain": {"unit": "W/K", "value": 0.0}}, closed)
    require_constants("need test", "params", {"gain": {"unit": "W/K", "value": 10.0}}, _GAIN)


@pytest.mark.parametrize("per_landing", [-140.0, 1e12])
def test_exchange_initials_no_steady_skin_balances_are_refused_as_the_world_is_built(per_landing):
    """Trust S2: an initial the format accepts but no skin between 0 K and 10,000 K balances (below about -130 J/m²
    a landing at 0.1 s, or far above) raised inside the join tick's window; the world now refuses it as it is built.
    The shipped initial builds. Plant: skip ``Tissue.check_joins`` (red: both build)."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    document["exchanges"]["skin"]["initial"] = [{"archetype": "human", "value": per_landing}]
    needs = inputs.needs({"warmth": document}, tick_us=T3.tick_us)
    with pytest.raises(Refused) as refused:
        Simulation.from_documents(documents(), dx_m=0.2, config=T3, needs=needs, laws=DEFAULT_LAWS, rows=())
    assert (refused.value.code, refused.value.field) == (RefusalCode.OUT_OF_RANGE, "exchanges")


def _extreme() -> Simulation:
    """A world whose warmth file the gates accept with set points of 1 K and a sweat ceiling of 2e6 g/min, a human
    joined: the uncapped evaporation drives its skin below 0 K, to -45.9 K on the step after tick 5, where tissue's
    guard raises; without the guard it bottoms at -103.1 K (at 2.448 MJ/kg; 3b delta 1, Trust N-A; delta 2 D2-2)."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    document["stand_in"]["skin_set_point"]["value"] = 1.0
    document["stand_in"]["core_set_point"]["value"] = 1.0
    document["effectors"]["sweat_rate"]["range"] = [0.0, 2.0e6]
    needs = inputs.needs({"warmth": document}, tick_us=T3.tick_us)
    sim = Simulation.from_documents(documents(), dx_m=0.2, config=T3, needs=needs, laws=DEFAULT_LAWS, rows=())
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    return sim


def test_a_skin_driven_below_0_k_raises_as_a_need_store_past_its_bounds_does():
    """Delta 1 Trust N-A: tissue holds its skin to tissue_temperature's valid range, 0 to 10,000 K, as a need's store
    is held: an engine error, never a silent unphysical state. The shipped file never reaches it. The extreme file
    reaches it through the uncapped evaporation; once the cap lands (O288) it may not, and this test then needs a
    plant that does. Plant: drop the bound (red: ten ticks run, the skin below 0 K)."""
    sim = _extreme()
    with pytest.raises(SkinBoundExceeded, match=r"^tissue's skin left \[0, 10000\] K for actor 1: "):
        _step(sim, ticks=10)


@pytest.mark.xfail(
    strict=True,
    raises=SkinBoundExceeded,
    reason="O288: the evaporative cap's own branch (Gagge 1986's E_max, its drip rule and skin diffusion; design note "
    "first): the plant evaporates sweat times latent heat at any skin temperature, so an accepted file drives the "
    "skin below 0 K and the guard raises (Known gap `sweat-evaporates-whatever-the-air-holds`, Known gap "
    "`body-rows-quanta-are-set-by-unsurvivable-states`)",
)
def test_a_skin_under_any_accepted_file_stays_physical_without_raising():
    """Known gaps sweat-evaporates-whatever-the-air-holds and body-rows-quanta-are-set-by-unsurvivable-states: a body
    the gates accept stays physical, its skin within 0 to 10,000 K after every tick of a minute, with no guard firing.
    Red until the plant caps evaporation at E_max; the cap turns it green and this gate is then removed. Held after
    every tick, not at the end: unguarded, the skin falls to -103.1 K and climbs back to 4.8 K 600 steps after the
    join (tick 602), which an end-state check reads as passing (delta 2 D2-1). Plants: drop tissue's guard (red: an
    AssertionError at the first tick below 0 K, not an XPASS); a need store's breach alone (red: StoreBoundExceeded
    is not its raises=)."""
    sim = _extreme()
    for _ in range(600):
        sim.step([])
        skin = _points(sim, SKIN)
        assert np.all((skin >= 0.0) & (skin <= 10_000.0)), skin


def _warmth_world(
    edit: Callable[[dict[str, Any]], None],
    *,
    subject: frozenset[str],
    body: Callable[[dict[str, Any]], None] | None = None,
    tissue: Callable[[dict[str, Any]], None] | None = None,
) -> Simulation | None:
    """A world whose warmth file is the shipped one with ``edit`` applied, its human archetype the shipped one with
    ``body`` applied, its tissue file the shipped one with ``tissue`` applied (O291), and runner_a joined; or ``None``
    when registration or the world's build refuses a file on one of its gap's ``subject`` fields (delta 8 Physics P8-4:
    the archetype authors a factor of the core's exchange, so its refusal can close a gap too): the red gates below
    count that refusal as their bar met, so the step that refuses such files flips them as surely as one that bounds the
    body (3b delta 5 Architecture D5-1). A refusal on another field is no fix of the gap: it fails, with its message
    (delta 6 Executor SF1, Trust D6-N2). So does a refusal a format reader makes, which names its field ``range`` (the
    need format) or none (the archetype and tissue formats, on ``area_m2`` and the room's factors, O291): a fix placed
    there reads red, never green (delta 7 Trust D7-N2, delta 9 Trust N2). A strict pass is necessary, not sufficient: a
    refusal with any threshold flips a gate, so its closer checks the cited capacities against the breaking files its
    gap measures (delta 7 Executor SF1, Trust D7-N3)."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    edit(document)
    world = documents()
    if body is not None:
        archetype = cast("dict[str, Any]", copy.deepcopy(world.archetypes["human"]))  # as parsed: a mapping
        body(archetype)
        world = dataclasses.replace(world, archetypes={"human": archetype})
    if tissue is not None:
        room = cast("dict[str, Any]", copy.deepcopy(world.tissue))  # as parsed: a mapping
        tissue(room)
        world = dataclasses.replace(world, tissue=room)
    try:  # the build's refusals too: a stability refusal (``cadence_s``) is off every subject, so it fails
        needs = inputs.needs({"warmth": document}, tick_us=T3.tick_us)
        sim = Simulation.from_documents(world, dx_m=0.2, config=T3, needs=needs, laws=DEFAULT_LAWS, rows=())
    except Refused as refused:
        if refused.field not in subject:
            raise RuntimeError(f"refused off the gap's subject {sorted(subject)}: {refused}") from refused
        return None
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    if 1 not in sim.checkpoint().bodies.points.get("warmth.core", {}):  # type: ignore[attr-defined]
        raise RuntimeError("runner_a's join did not land")  # a precondition: never a red gate's raises=
    return sim


def _commanded_ceiling(doc: dict[str, Any]) -> None:
    _range("metabolic_rate", 0.0, 1e12, initial=123.6)(doc)
    doc["effectors"]["metabolic_rate"]["wire_scale"] = {"num": 1, "den": 2**31 - 1}
    doc["stand_in"]["shivering"]["value"] = 1e12  # the shipped set point, 309.95 K, is enough (delta 6 Executor SF1)


def _metabolic_floor(doc: dict[str, Any]) -> None:
    _range("metabolic_rate", 1e9, 2e9)(doc)
    doc["effectors"]["metabolic_rate"]["wire_scale"] = {"num": 1, "den": 1000}


@pytest.mark.xfail(
    strict=True,
    raises=StoreBoundExceeded,
    reason="The viability law's design step (checklists.md, O289) refuses at registration an effector range beyond "
    "cited physiological capacity. Today the format accepts a metabolic floor or commanded ceiling that heats the core "
    "past its store's bound, and the tick rolls back (Known gap "
    "`an-accepted-warmth-file-can-heat-the-core-past-its-bound`)",
)
def test_a_core_under_an_accepted_metabolic_range_stays_inside_its_bounds():
    """Known gap an-accepted-warmth-file-can-heat-the-core-past-its-bound (3b delta 4 Trust D4-SF1, delta 5 Trust
    D5-SF1): a metabolic floor of 1e9 W at a wire scale of 1/1000 heats the core past 10,000 K at tick 18, and a
    commanded ceiling of 1e12 W (shivering 1e12 W/K2, the shipped set point) at tick 2; the guard raises. One fix
    closes both, so they flip together. Met when registration refuses each file, or the core stays inside its bounds
    for 40 ticks. A skin breach fails it outright, so the skin's gate (O288) can't hold it. Plants: drop the store's
    bound check (red: AssertionError on the core, not an XPASS); refuse a metabolic range over 1e7 W in
    ``Warmth.check`` (XPASS: the refusal meets the bar, though [9e6, 1e7] W still breaks the core 2,596 ticks after
    the join); a skin breach instead (red: AssertionError); an off-subject refusal of the ceiling's file alone (red:
    RuntimeError, every case runs before the bar, delta 7 Trust D7-N1). ``raises=StoreBoundExceeded`` is exact only
    while ``warmth.core`` is the one store that raises it plainly (``needs/run.py``'s store check); deferred until a
    second need store registers under ``DEFAULT_LAWS``, when the exception carries its store and the gate checks it
    (delta 7, the coordinating session)."""
    breaches: list[StoreBoundExceeded] = []
    for edit in (_metabolic_floor, _commanded_ceiling):
        try:  # the join tick inside it too: a skin breach there is a StoreBoundExceeded (delta 6 Trust D6-SF1)
            sim = _warmth_world(edit, subject=frozenset({METABOLIC}))
            if sim is None:
                continue
            for _ in range(40):
                sim.step([])
                core = _points(sim, "warmth.core")
                assert np.all((core >= 0.0) & (core <= 10_000.0)), (edit.__name__, core)
        except SkinBoundExceeded as skin:
            raise AssertionError(f"{edit.__name__}: the skin, not the core, left its bounds: {skin}") from skin
        except StoreBoundExceeded as breach:  # the bar, raised once every case has run (delta 7 Trust D7-N1)
            breaches.append(breach)
    if breaches:
        raise breaches[0]


def _cut_off(doc: dict[str, Any]) -> None:
    doc["params"]["passive_conductance"]["value"] = 0.0
    doc["stand_in"]["basal_blood_flow"]["value"] = 0.0
    doc["stand_in"]["dilation"]["value"] = 0.0


def _barely_coupled(doc: dict[str, Any]) -> None:
    """The cut with no exact zero: a refusal of zeros alone leaves it, and its core keeps heat as the cut's does."""
    doc["params"]["passive_conductance"]["value"] = 1e-7
    doc["stand_in"]["basal_blood_flow"]["value"] = 1e-300
    doc["stand_in"]["dilation"]["value"] = 1e-300
    _range("skin_blood_flow", 1e-300, 8.0, initial=0.0550334229)(doc)


def _blood_cut(doc: dict[str, Any]) -> None:
    """The blood term alone cut, everything else shipped (delta 8 Physics P8-1): a refusal that misses it stays red."""
    doc["params"]["blood_conductance"]["value"] = 1e-300


def _stand_in_cut(doc: dict[str, Any]) -> None:
    """The stand-in's basal flow and dilation alone cut, everything else shipped (delta 9 Trust SF1): a refusal of the
    conductances and areas alone stays red."""
    doc["stand_in"]["basal_blood_flow"]["value"] = 1e-300
    doc["stand_in"]["dilation"]["value"] = 1e-300


def _basal_flow_cut(doc: dict[str, Any]) -> None:
    """The stand-in's basal flow alone at 1e-300, everything else shipped (delta 11 Trust SF1): dilation alone moves
    nothing at the join, so the stand-in cut is met by refusing dilation, and only this case demands basal flow's."""
    doc["stand_in"]["basal_blood_flow"]["value"] = 1e-300


def _flow_ceiling_cut(doc: dict[str, Any]) -> None:
    """The flow range's ceiling alone at 1e-300, its floor the shipped 0 and everything else shipped (delta 10 Trust
    SF2): the stand-in commands any flow, and the range holds it at none."""
    _range("skin_blood_flow", 0.0, 1e-300, initial=0.0)(doc)


def _constriction_cut(doc: dict[str, Any]) -> None:
    """The stand-in's constriction alone at 1e3 /K, everything else shipped (delta 10 Trust SF2; owner, 2026-12-28,
    O291)."""
    doc["stand_in"]["constriction"]["value"] = 1e3


def _warmth_as_shipped(doc: dict[str, Any]) -> None:
    """The warmth file as shipped: the case's cut is in the archetype."""


def _basal_metabolism_at_most(archetype: dict[str, Any]) -> None:
    """The archetype's basal metabolism at 1,000 W, the format's maximum, both files otherwise shipped (delta 11 Trust
    SF2; owner, 2026-12-28, O291): a floor under the metabolic command no command lowers."""
    archetype["basal_metabolic_w"] = 1000.0


def _area_cut(archetype: dict[str, Any]) -> None:
    """Every skin point at 1e-4 m² (shipped 0.01505 to 0.06524), the warmth file shipped (delta 8 Physics P8-4)."""
    for point in archetype["sites"]["skin"]:
        point["area_m2"] = 1e-4


_COUPLING = frozenset(
    {
        "passive_conductance",
        "blood_conductance",
        "skin_blood_flow",
        "basal_blood_flow",
        "dilation",
        "constriction",
        "area_m2",
    }
)
# not a coupling factor: a metabolic floor this bar sees (O291), so its case meets the bar only on its own field and the
# coupling cases never on it (delta 12 Executor N2)
_BASAL_METABOLISM = frozenset({"basal_metabolic_w"})
_Edit = Callable[[dict[str, Any]], None]
_CUTS: tuple[tuple[_Edit, _Edit | None, frozenset[str]], ...] = (
    (_cut_off, None, _COUPLING),
    (_barely_coupled, None, _COUPLING),
    (_blood_cut, None, _COUPLING),
    (_stand_in_cut, None, _COUPLING),
    (_basal_flow_cut, None, _COUPLING),
    (_flow_ceiling_cut, None, _COUPLING),
    (_constriction_cut, None, _COUPLING),
    (_warmth_as_shipped, _area_cut, _COUPLING),
    (_warmth_as_shipped, _basal_metabolism_at_most, _BASAL_METABOLISM),
)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="The viability law's design step (checklists.md, O289, O291) refuses at registration a coupling below "
    "cited physiological capacity: each factor of the core's exchange with the skin, wherever its file authors it (the "
    "passive and blood conductances, the skin areas in the archetype, the stand-in's basal flow, dilation and "
    "constriction, the flow range's floor and ceiling), each against a cited value; and the archetype's basal "
    "metabolism beyond cited human capacity (O291). Today the formats accept a cut coupling or such a floor, and the "
    "core keeps what it makes (Known gap `an-accepted-warmth-file-can-cut-the-core-off-from-the-skin`)",
)
def test_a_core_under_an_accepted_coupling_sheds_heat_to_the_skin():
    """Known gap an-accepted-warmth-file-can-cut-the-core-off-from-the-skin (3b delta 5 Physics D5-1, delta 6 P6-1,
    P6-2, delta 8 P8-1, P8-4, delta 9 Trust SF1, delta 10 Trust SF2, delta 11 Trust SF1, SF2): one case per factor a
    refusal could miss. With passive conductance, basal flow and dilation 0 nothing leaves the core, which warms at
    4.40e-4 K/s once the stand-in rests at the basal 80 W and passes 10,000 K about 255 days after the join; at 1e-7
    W/(m2 K), every other zero a hair above it, the same to 1e-10 K; the blood term alone at 1e-300; the stand-in's
    basal flow and dilation alone at 1e-300, and its basal flow alone (dilation alone moves the core 0.000 quanta: it is
    inert at the join, where the core starts below its set point, so no case at this bar can demand its refusal, and the
    viability step's margin file holds it; owner, 2026-12-28); the flow range's ceiling alone at 1e-300, its floor the
    shipped 0; the stand-in's constriction alone at 1e3 /K (owner, 2026-12-28, O291); every skin point at 1e-4 m2, the
    warmth file shipped; and the archetype's basal metabolism at 1,000 W, the format's maximum, a floor under the
    metabolic command (O291). The breach is too slow to step to, so the bar is the core's rise over 1,000 ticks from the
    join, under one quantum of its row, ``core_temperature``'s 0.01 K, the least an agent can feel. In kelvin, not
    joules: an edited archetype moves the core's capacity (its skin columns' capacity joins the core's), so the shipped
    human's would misstate it (delta 8). Measured: the cut and the barely coupled core 6.44 quanta, the blood cut 1.695,
    the stand-in cut 1.696, the basal flow cut 1.696, the flow ceiling cut 1.695, the constriction cut 1.694, the area
    cut 2.573, the basal metabolism 43.607; the shipped coupling 3.2e-10 K, its authored start relaxing toward
    equilibrium (three windows in a row keep 5.84, 5.21 and 4.83e-5 J), above the scheme's rounding, under 7.2e-11 K
    (delta 7 Physics P7-3, Executor N1). The area feeds both the core's exchange and the skin's with the room, mostly
    the latter (with the core's coupling held at shipped, 2.211 of its 2.573 quanta remain), and it is no seal: counting
    evaporation, 688 of the 8,729 J made leaves the body. A delta-8 precondition that the case leak under 1% guarded
    that seal, a mechanism the measurements disproved (delta 9 Physics P9-3, Trust SF2, Executor SF1), so it is gone:
    the bar is the gap's symptom whatever the mechanism. The preconditions left guard against a vacuous pass: the join
    lands, every tick books the joiner, and the body makes more than a quantum of any core. Met too when registration or
    the world's build refuses a file on one of its case's fields: a coupling case on the coupling's, the basal
    metabolism case on ``basal_metabolic_w`` alone, so neither meets the bar on the other's (delta 12 Executor N2); the
    archetype reader refuses ``area_m2`` with no field, so a floor there reads red off the subject (delta 9 Trust N2).
    Plants: restore the shipped coupling (XPASS); refuse a zero passive conductance (red); an off-subject refusal of one
    case alone (red: RuntimeError, every case runs before the bar, delta 7 Trust D7-N1); refuse every factor but blood,
    but area, or but the stand-in's (red); refuse the list before delta 10 (passive, blood, basal flow, dilation, area),
    alone or with constriction or with the flow ceiling but not both (red); refuse every factor but basal flow (red), or
    every coupling factor but not basal metabolism (red); refuse dilation alone (red), and every factor and basal
    metabolism but dilation (XPASS: the dilation limit's proof, delta 12 Executor X1); refuse every factor and basal
    metabolism on its field (XPASS); a basal metabolism ceiling in the archetype format, which names no field (red:
    RuntimeError); refuse the basal metabolism case on a coupling field (red: RuntimeError, Executor X5); the area case
    at 1e-9 m2, which the stability check refuses on ``cadence_s`` (red: RuntimeError)."""
    rise_by: dict[str, float] = {}
    for edit, body, subject in _CUTS:
        case = edit.__name__ if body is None else body.__name__
        sim = _warmth_world(edit, subject=subject, body=body)
        if sim is not None:
            rise_by[case] = _core_rise(sim, case)
    assert all(rise < CORE_QUANTUM_K for rise in rise_by.values()), rise_by  # once every case has run (D7-N1)


def _core_rise(sim: Simulation, case: str) -> float:
    """The joined core's rise over 1,000 ticks, after the preconditions that keep a red gate's pass from being vacuous:
    every tick books the joiner, and the body makes more than a quantum of any core. They raise RuntimeError, never a
    gate's ``raises=``."""
    body_j_k = HUMAN.thermal.core_capacity_j_k + math.fsum(HUMAN.thermal.skin_capacity_j_k)
    most_j = body_j_k * CORE_QUANTUM_K  # the most a core of any skin keeps in a quantum: the whole body's capacity
    start = float(_points(sim, "warmth.core")[0])
    ledgers = [sim.step([]).ledger for _ in range(1000)]
    if any(1 not in ledger for ledger in ledgers):
        raise RuntimeError(f"{case}: a tick booked nothing for runner_a")
    made = math.fsum(ledger[1]["metabolic"] for ledger in ledgers)
    if not made > most_j:
        raise RuntimeError(f"{case}: the body made {made} J, under one quantum of any core ({most_j} J)")
    return float(_points(sim, "warmth.core")[0]) - start


def _room_pair(value: float) -> tuple[str, Callable[[dict[str, Any]], None], Callable[[dict[str, Any]], None]]:
    """The convection coefficient and the skin's emissivity both at ``value``, the rest shipped."""
    return (
        f"pair {value:g}",
        lambda archetype: archetype.__setitem__("skin_emissivity", value),
        lambda tissue: tissue.__setitem__("h_c_w_m2_k", value),
    )


def _h_c_at_posture(fraction: float) -> tuple[str, Callable[[dict[str, Any]], None], Callable[[dict[str, Any]], None]]:
    """h_c at 1e-6 and the radiating fraction at a living posture's, the rest shipped (delta 10 P10-1; owner,
    2026-12-28, O291): the optics are a real body's, so only an h_c refusal meets the bar."""
    return (
        f"h_c 1e-06, radiating fraction {fraction:g}",
        lambda archetype: archetype.__setitem__("radiating_fraction", fraction),
        lambda tissue: tissue.__setitem__("h_c_w_m2_k", 1e-6),
    )


def _archetype_only(name: str) -> tuple[str, Callable[[dict[str, Any]], None], Callable[[dict[str, Any]], None]]:
    """One archetype factor of the skin's radiation at 1e-300, the rest shipped."""
    return (f"{name} 1e-300", lambda archetype: archetype.__setitem__(name, 1e-300), lambda _tissue: None)


_ROOM = frozenset({"h_c_w_m2_k", "skin_emissivity", "radiating_fraction"})
_ROOM_CUTS = (
    _room_pair(1e-3),
    _room_pair(1e-6),
    _archetype_only("skin_emissivity"),
    _archetype_only("radiating_fraction"),
    _h_c_at_posture(0.70),  # seated Ar/AD, Fanger 1970 (secondhand: a calculator page quotes it)
    _h_c_at_posture(0.613),  # the lowest found, sideways sitting (secondhand: a search summary of AIJ Trans 388)
)


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="The viability law's design step (checklists.md, O291) refuses at registration each room-side factor of the "
    "skin's exchange below a cited value: the convection coefficient against heat-transfer sources, the skin's "
    "emissivity and radiating fraction against skin optics. Today the formats accept factors no body has, and the "
    "core heats (Known gap `an-accepted-room-exchange-can-heat-the-core`)",
)
def test_a_core_under_an_accepted_room_exchange_rises_under_a_quantum():
    """Known gap an-accepted-room-exchange-can-heat-the-core (3b delta 9 Physics P9-2; owner, 2026-12-28, O291): the
    tissue format accepts any ``h_c_w_m2_k`` above 0, and the archetype format any ``skin_emissivity`` and
    ``radiating_fraction`` above 0. The join starts the skin at its steady temperature for the authored heat flux, so
    with the room cut the skin starts hot and heats the core. Cases: h_c and the skin's emissivity both at 1e-3 (a join
    skin of 829.00 °C, 56.43 MJ above the shipped join's in the skin, the core up 146.71 K in 1,000 ticks) and at 1e-6
    (5,937.30 °C, up 1,108.51 K); the skin's emissivity alone, and the radiating fraction alone, at 1e-300 (6.2 quanta
    each); and h_c at 1e-6 with a living posture's radiating fraction, the rest shipped: seated, 0.70 (Fanger 1970,
    secondhand: a calculator page quotes it; 1.51 quanta), and the lowest found, 0.613 sideways sitting (secondhand: a
    search summary of a Japanese-subject study, AIJ Transactions 388; 4.08). At the shipped, cited h_c (3.4 W/(m2 K), de
    Dear's still air) both postures stay under the bar (0.023 and 0.095 quanta), so only an h_c refusal meets it; a
    physiological room that moves the core is correct physics, not this gap (delta 11 Executor N1, Physics P11-2, P11-3,
    Bio-faithful BF11-3, BF11-4); both postures are cases because a refusal on a room field meets the bar, so an optics
    floor cited at 0.70 refuses the 0.613 case and leaves the 0.70 one (delta 10 P10-1, SF10-1, Trust SF1). These case
    values must stay at or above the optics floors the closer cites, or no case demands the h_c floor. The bar is the
    cut-off gate's: the core's rise over 1,000 ticks from the join under one quantum of ``core_temperature``, 0.01 K, at
    the shipped air; the shipped files rise 0.0 quanta. It sees only the heat the join injects: a join that started the
    skin no warmer than the shipped join's would flip it with the room still cut (the 1e-3 pair keeps 364 kJ of the
    364.4 kJ it makes over an hour, delta 10 Executor SF1, its plant J1), so the viability step's margin file holds the
    room factors whatever the join does (owner, 2026-12-28, O291). The skin-area case stays in the cut-off gate alone; a
    tiny h_c at the shipped optics is the convection gate's (it crashes at or below about 9e-9 and rises 0.75 quanta at
    1e-6). Met too when registration or the world's build refuses a file on one of the room's fields; a format reader's
    refusal names none, so a floor placed in the tissue or archetype format reads red (RuntimeError), as does any
    off-subject refusal and the preconditions (``_core_rise``); every case runs before the bar (delta 7 Trust D7-N1).
    Plants (field-named refusals planted where the world is built): restore the shipped room factors (XPASS); refuse h_c
    below 1 alone (red: XFAIL); refuse the optics below 0.9 and 0.6 (red: XFAIL, the posture cases stay), or below 0.95
    and 0.70 (red: XFAIL, the 0.70 case stays); add h_c below 1 to either (XPASS); an h_c floor of 1 in the tissue
    format (red: RuntimeError, no field)."""
    rise_by: dict[str, float] = {}
    for case, body, tissue in _ROOM_CUTS:
        sim = _warmth_world(_warmth_as_shipped, subject=_ROOM, body=body, tissue=tissue)
        if sim is not None:
            rise_by[case] = _core_rise(sim, case)
    assert all(rise < CORE_QUANTUM_K for rise in rise_by.values()), rise_by  # once every case has run (D7-N1)


def _skin_initial(per_landing: float) -> Callable[[dict[str, Any]], None]:
    """The warmth file's skin exchange initial at ``per_landing`` J/m2 per landing, the rest shipped."""

    def edit(doc: dict[str, Any]) -> None:
        doc["exchanges"]["skin"]["initial"] = [{"archetype": "human", "value": per_landing}]

    edit.__name__ = f"initial {per_landing:g}"
    return edit


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="The viability law's design step (checklists.md, O291) refuses at registration a skin exchange initial "
    "whose join skin no living body has, against a cited range (bodies.md 8.1). Today the format accepts one, and that "
    "skin's heat or cold moves the core (Known gap `an-accepted-skin-initial-can-heat-or-cool-the-core`)",
)
def test_a_core_under_an_accepted_skin_initial_moves_under_a_quantum():
    """Known gap an-accepted-skin-initial-can-heat-or-cool-the-core (3b delta 10 Trust; owner, 2026-12-28, O291): the
    warmth file authors the skin exchange's initial, the heat per m2 each landing carries at the join, and the join
    starts each skin node at its steady temperature for it. The world's build refuses only an initial no skin between 0
    and 10,000 K balances (``Tissue.check_joins``), so it accepts one whose join skin no living body has, and that
    skin's heat or cold moves the core. Its reference air is the shipped 293.15 K: the join skin depends on the room too
    (the shipped initial at -20 °C air starts a -10.05 °C skin, -6.67 quanta; at 40 °C, 47.20 °C, +17.78; the ten-times
    case at -100 °C, 12.46 °C, -1.95), a validation miss of its own (Known gap
    `the-join-starts-the-skin-from-a-flux-solved-for-one-room`; delta 11 Physics P11-1, Bio-faithful SF11-1). Cases,
    each outside any living skin at the reference air: ten times the shipped 6.15839667 J/m2 (a join skin of 87.47 °C,
    the core up 643.52 quanta in 1,000 ticks), 1e4 (970.59 °C, up 15,827.29) and -50 (-62.46 °C, down 36.44). The bar is
    the room gate's quantum on the core's change either way, since a cold start is the same defect as a hot one: under
    0.01 K over 1,000 ticks from the join at the shipped air; the shipped file moves 3.2e-10 K. A physiological start
    moves the core too, correctly (12.3 J/m2, a 35.71 °C skin, up 2.92 quanta), so the fix is no narrow range: it
    refuses only a join skin no living body has (bodies.md 8.1), and its closer's margin file checks these cases stay
    outside its cited range (owner, 2026-12-28). Met too when registration or the world's build refuses a case on
    ``exchanges``, the field both the build's refusal and warmth's exchange check name (a refusal elsewhere fails with
    RuntimeError, as do the preconditions, ``_core_rise``); every case runs before the bar. Plants (refusals planted in
    ``Warmth.check``): an initial outside [-10, 30] refused on ``exchanges``, which keeps the physiological 0, 3 and
    12.3 (XPASS; delta 11 Executor N2); outside [1, 20] likewise (XPASS); refused above 20 only, or below 1 only (red:
    XFAIL); refused on another field (red: RuntimeError); the shipped initial in every case (XPASS)."""
    moved_by: dict[str, float] = {}
    for edit in (_skin_initial(61.5839667), _skin_initial(1e4), _skin_initial(-50.0)):
        sim = _warmth_world(edit, subject=frozenset({"exchanges"}))
        if sim is not None:
            moved_by[edit.__name__] = _core_rise(sim, edit.__name__)
    assert all(abs(moved) < CORE_QUANTUM_K for moved in moved_by.values()), moved_by  # once every case has run


@pytest.mark.xfail(
    strict=True,
    raises=SteadySolveFailed,
    reason="Tissue's steady solve for every accepted convection coefficient (checklists.md, a step after 5b PR (3b)): "
    "today an accepted h_c_w_m2_k at or below about 9e-9 leaves the join's steady skin solve unconverged after its 64 "
    "steps, and the join tick rolls back (Known gap `an-accepted-convection-coefficient-crashes-the-join`)",
)
def test_a_join_under_any_accepted_convection_coefficient_reaches_a_steady_skin():
    """Known gap an-accepted-convection-coefficient-crashes-the-join (3b delta 8; owner, 2026-12-27): the tissue format
    accepts any ``h_c_w_m2_k`` above 0, and ``tissue.steady`` starts Newton at the convective root, T_air + q/h_c, far
    above the answer for a tiny h_c (6.16e13 K at 1e-12). While radiation dominates, each step removes only about a
    quarter of the excess, so the solve needs more than its 64 steps at or below about 9e-9 (65 at 9e-9 and 9.2e-9, 66
    at 6e-9, 67 at 5e-9; 9.5e-9 and 1e-8 stop at 64; delta 10 Physics P10-2, Executor N1): at 1e-12 the 64th step is
    6.2e5 K, and below about 1e-76, t**4 overflows inside the loop to NaN (delta 9 Physics P9-1, Bio-faithful SF9-1,
    Executor SF2). Each raises ``SteadySolveFailed`` (a RuntimeError whose docstring says "never input"). The cases span
    the band, so a fix for one part of it still reads red. Met when the join lands with a finite, physical skin for
    each. ``steady`` runs only on the join's tick, so nothing at build can raise the gate's type (delta 9, the
    coordinating session's question). Preconditions raise RuntimeError, outside ``raises=``: registration and the
    world's build accept the file (a cited h_c floor at registration is the viability step's, not this gap's fix: should
    it land first, this gate fails loudly and its closer tests the solve below that floor), and the join is reached.
    Every case runs before the bar (delta 7 Trust D7-N1). Plants: Newton started at T_air + q / max(h_c, 1), or at the
    lower of the convective and radiative roots (XPASS: the bar flips on a converging solve); 1e-6 in place of every
    case (XPASS: they run today); a registration floor of 1e-3 on h_c (red: RuntimeError, refused at registration); a
    radiative start only when t**4 overflows (red: XFAIL, the band's upper part still fails)."""
    failures: list[SteadySolveFailed] = []
    for h_c in (9e-9, 1e-12, 1e-50, 1e-300):  # the band: its edge, deep in it, and NaN
        world = documents()
        tissue = cast("dict[str, Any]", copy.deepcopy(world.tissue))  # as parsed: a mapping
        tissue["h_c_w_m2_k"] = h_c
        world = dataclasses.replace(world, tissue=tissue)
        try:
            sim = Simulation.from_documents(
                world, dx_m=0.2, config=T3, needs=data.needs(T3.tick_us), laws=DEFAULT_LAWS, rows=()
            )
        except Refused as refused:
            raise RuntimeError(
                f"h_c {h_c}: refused at registration, so the join is never reached: {refused}"
            ) from refused
        try:  # numpy's overflow is reported, not raised, outside the tests: as the engine meets it, the solve fails
            with np.errstate(over="ignore", invalid="ignore"):
                sim.step([join(1, tick=sim.tick, key="runner_a")])
        except SteadySolveFailed as failed:  # the bar, raised once every case has run
            failures.append(failed)
            continue
        if 1 not in sim.checkpoint().bodies.points.get("tissue.skin", {}):  # type: ignore[attr-defined]
            raise RuntimeError(f"h_c {h_c}: runner_a's join did not land")
        skin = _points(sim, "tissue.skin")
        assert np.all(np.isfinite(skin) & (skin > 0.0) & (skin <= 10_000.0)), (h_c, skin)
    if failures:
        raise failures[0]


@pytest.mark.parametrize("scale", [0.4, 1e-3])
def test_a_sweat_command_past_the_largest_float_is_the_effectors_ceiling(scale):
    """Delta 3 Trust D3-SF1: the stand-in's sweat command grows as exp(warm skin / scale), and ``math.exp`` raised
    ``OverflowError`` past about 709.78, so a file the gates accept (a skin set point of 1 K, a scale of 0.4 K) made
    every join's tick roll back. The shipped file reaches it too, at a skin mean near 7,900 K, inside tissue's valid
    range. A command past the largest float is past every ceiling: the effector sits at its range's top. Plant: call
    ``math.exp`` unguarded (red: OverflowError)."""
    document = yaml.safe_load((ROOT / "data" / "needs" / "warmth.yaml").read_text())
    document["stand_in"]["skin_set_point"]["value"] = 1.0
    document["stand_in"]["sweat_skin_scale"]["value"] = scale
    needs = inputs.needs({"warmth": document}, tick_us=T3.tick_us)
    sim = Simulation.from_documents(documents(), dx_m=0.2, config=T3, needs=needs, laws=DEFAULT_LAWS, rows=())
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    sim.step([])
    assert _points(sim, "warmth.sweat_rate")[0] == document["effectors"]["sweat_rate"]["range"][1]


@pytest.mark.parametrize(
    ("base", "exponent", "grown"),
    [
        (2.0, 1.0, 2.0 * math.e),  # inside the float range: the product as before
        (0.0, 800.0, 0.0),  # no warm body: no sweat, never 0 · inf
        (1e-300, 800.0, math.exp(math.log(1e-300) + 800.0)),  # past exp's range, its product inside the float's
        (1.0, 800.0, math.inf),  # past every ceiling
    ],
)
def test_the_grown_command_is_total_over_its_exponent(base, exponent, grown):
    """Delta 3 Trust D3-SF1's helper on each branch. Plant: return ``base * math.exp(exponent)`` (red: three raise)."""
    from simcore.core.body.needs import warmth  # noqa: PLC0415 - its private helper

    assert warmth._grown(base, exponent) == grown


def _step(sim: Simulation, *, ticks: int) -> None:
    for _ in range(ticks):
        sim.step([])


def test_a_per_tick_law_writing_body_points_and_cells_is_refused_as_the_world_is_built():
    """AD-10: O282 classes a per-tick law as a store law, due only while its store holds a row, by its writes; one
    writing both kinds would stop editing cells in a world with no bodies. Such a law is refused; the shipped kinds
    classify as before. Plant: drop the refusal (red: the mixed law is not refused, measured)."""
    from simcore.core import simulation  # noqa: PLC0415 - its private classifier, as the build calls it

    points = {SKIN}
    mixed = cast(Any, SimpleNamespace(name="mixed", writes=(SKIN, "temperature")))
    with pytest.raises(ValueError, match=r"\['mixed'\] write both"):
        simulation._ticking_kinds([mixed], points)
    store_law, cell_law = (cast(Any, SimpleNamespace(name=n, writes=w)) for n, w in (("t", (SKIN,)), ("h", ("x",))))
    assert simulation._ticking_kinds([store_law], points) == (False, True)
    assert simulation._ticking_kinds([cell_law], points) == (True, False)
