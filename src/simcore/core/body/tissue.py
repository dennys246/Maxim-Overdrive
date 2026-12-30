"""The tissue law (`bodies.md` §8.2; `sem_stimuli.md` §4.1's step 3; O201, O277): one skin node per ``skin`` point, its
column over the point's depths, exchanging heat with the fixed reservoir (`body.reservoir`) and with the needs whose
exchanges target it.

Each tick, for each body in ascending ``actor_id``, the law lands every exchange into ``tissue.skin`` (J per point, the
sum of its fields in code-point order of their names, `bodies.md` §8.2) and resets it, then steps each node over the
tick against the reservoir: convection h_c and radiation through the exact secant h_r = εσ(T² + T_a²)(T + T_a), taken
at the step's start. The step is linearly implicit in T at that secant,

    T' = (C·T + E + Δt·H·T_a) / (C + Δt·H),   H = A·(h_c + h_r(T)),

first order in Δt (the core-node transient's bar, `bodies.md` §11, states the scheme's error) and stable at any step,
so the law takes the whole tick. A body that joined this tick has no ``tissue.skin`` row yet (the applier writes only
the exchanges' initials, `boundaries.md` §6.4): the law starts its node at the fixed point of that same step under the
exchange its join wrote, the steady skin profile, found by Newton's method from a fixed guess, so a body at steady
state stays there to rounding.

It books two terms of the `bodies` ledger (`body.store.LEDGER_TERMS`): what each step gave the reservoir,
``-Δt·Σ H·(T' - T_a)``, and at a joiner's first step the steady skin's heat above 0 °C, the join term (O277 C5).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType

import numpy as np
import numpy.typing as npt

from simcore.core.body.reservoir import CELSIUS_ZERO_K, Reservoir
from simcore.core.body.spec import Archetype
from simcore.core.body.store import SKIN, TISSUE_LAW, SkinBoundExceeded
from simcore.core.exposure import Exposure
from simcore.core.grid import MaterialGrid
from simcore.core.law import STATELESS, Cadence, Changes, LawInputs, LawState, StoreDraft
from simcore.core.refusals import RefusalCode, Refused

SIGMA_W_M2_K4 = 5.670374419e-8  # the Stefan-Boltzmann constant (CODATA 2018, exact from the SI's defining constants)
_NEWTON_MAX = 64  # at the shipped h_c it converges in under 40 steps; not at or below about 9e-9 W/(m2 K) (Known gap)
SKIN_TOP_K = 10_000.0  # the top of tissue_temperature's valid range (sem_stimuli.md §2.2): the hottest steady skin

Array = npt.NDArray[np.float64]


class SteadySolveFailed(RuntimeError):
    """The join tick's steady solve did not converge: an engine or data error, never input."""


@dataclass(frozen=True)
class Columns:
    """One archetype's skin nodes: each point's capacity C (J/K) and area A (m²), and the skin's emissivity over its
    whole area, ε·Ar/AD: radiating from Ar/AD of the area at ε is the secant at ε·Ar/AD over all of it (O279
    amendment 9)."""

    capacity_j_k: Array
    area_m2: Array
    radiating_emissivity: float  # ε·Ar/AD, for loss to the surroundings only: absorption takes ε itself


@dataclass(frozen=True)
class Tissue:
    """The tissue law over a world's archetypes (by 1-based number, as a body's row holds it) and its reservoir.
    ``exchanges`` maps every registered exchange field that targets ``tissue.skin`` to the ticks between its writer's
    writes; the law lands and resets each, so each is one of its writes (`bodies.md` §8.2), and a joiner's steady
    solve takes each at its rate, its landing over those ticks (Executor S4)."""

    archetypes: Sequence[Archetype]
    reservoir: Reservoir | None  # None only in a world with no archetype, where no body joins (BodyContent)
    exchanges: Mapping[str, int] = field(default_factory=dict)
    _columns: Mapping[int, Columns] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        columns = {
            n: Columns(
                np.array(a.thermal.skin_capacity_j_k, dtype=np.float64),
                np.array([p.area_m2 for p in a.skin], dtype=np.float64),
                a.thermal.skin_emissivity * a.thermal.radiating_fraction,
            )
            for n, a in enumerate(self.archetypes, start=1)
        }
        object.__setattr__(self, "_columns", MappingProxyType(columns))
        ordered = dict(sorted(self.exchanges.items()))  # code-point order: the sum's (§8.2)
        object.__setattr__(self, "exchanges", MappingProxyType(ordered))

    @property
    def name(self) -> str:
        return TISSUE_LAW

    @property
    def version(self) -> int:
        return 1

    @property
    def cadence(self) -> Cadence:
        return Cadence.PER_TICK

    @property
    def reads(self) -> tuple[str, ...]:
        return ()  # no cell field: the reservoir is fixed in Phase 1 (PH2-S1)

    @property
    def writes(self) -> tuple[str, ...]:
        return tuple(sorted((SKIN, *self.exchanges)))

    @property
    def store_reads(self) -> tuple[str, ...]:
        return self.writes  # it steps the skin from its row and lands each exchange from its row (O269)

    @property
    def bound_reads(self) -> tuple[str, ...]:
        return ()

    def new_state(self, grid: MaterialGrid) -> LawState:
        return STATELESS

    def prepare(self, grid: MaterialGrid, state: LawState, exposure: Exposure) -> LawInputs:
        raise RuntimeError("a per-tick law is given no prepared inputs (LawInputs' per-tick contract)")

    def stable_dt(self, grid: MaterialGrid, state: LawState) -> float:
        return math.inf  # linearly implicit at a non-negative conductance: stable at any step

    def step(self, grid: MaterialGrid, dt_s: float, inputs: LawInputs, state: LawState) -> Changes:
        if inputs.store is None:
            raise RuntimeError("the tissue law runs with the store's window")
        for actor in inputs.store.actors():
            self._step_body(inputs.store, actor, dt_s)
        return Changes()

    def check_joins(self, initials: Mapping[str, Mapping[str, float]], dt_s: float) -> None:
        """Refuse, as the world is built, exchange initials (J/m² a landing, by field and archetype name) that no
        steady skin between 0 K and ``SKIN_TOP_K`` balances (Trust S2): a joiner's solve would raise inside the
        window. The flux per m² is the same at every point, each exchange's initial over its writer's period. An
        archetype an exchange gives no initial can't join, so has nothing to check."""
        if self.reservoir is None:
            return
        for archetype in self.archetypes:
            q = math.fsum(initials[x].get(archetype.name, 0.0) / every for x, every in self.exchanges.items()) / dt_s
            emissivity = archetype.thermal.skin_emissivity * archetype.thermal.radiating_fraction
            coldest, hottest = (_loss(np.array([t]), emissivity, self.reservoir)[0] for t in (0.0, SKIN_TOP_K))
            if not coldest < q <= hottest:
                message = (
                    f"archetype {archetype.name}'s exchange initials give {q:g} W/m², which no steady skin balances: "
                    f"from {coldest:g} at 0 K to {hottest:g} at {SKIN_TOP_K:g} K"
                )
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="exchanges")

    def _step_body(self, store: StoreDraft, actor: int, dt_s: float) -> None:
        """Land the body's exchanges, start a joiner's nodes at their steady profile, then step every node."""
        if self.reservoir is None:  # BodyContent refuses archetypes without one, so no body could have joined
            raise RuntimeError("a body joined a world with no tissue reservoir")
        col, res = self._columns[store.archetype(actor)], self.reservoir
        landed, per_tick = self._land(store, actor, len(col.area_m2))
        if store.has(SKIN, actor):
            skin = store.writable(SKIN, actor)
        else:
            skin = store.create(SKIN, actor, len(col.area_m2))
            skin[:] = steady(col, per_tick, res, dt_s)
            store.book("join", actor, math.fsum(col.capacity_j_k * (skin - CELSIUS_ZERO_K)))
        conductance = conductance_w_k(skin, col, res)  # at the step's start, as `advance` takes it
        skin[:] = advance(skin, col, landed, res, dt_s)
        if not (np.all(skin >= 0.0) and np.all(skin <= SKIN_TOP_K)):  # as a need's store is held (delta 1 Trust N-A)
            raise SkinBoundExceeded(f"tissue's skin left [0, {SKIN_TOP_K:g}] K for actor {actor}: {skin}")
        store.book("reservoir", actor, -dt_s * math.fsum(conductance * (skin - res.air_k)))  # what the step gave up

    def _land(self, store: StoreDraft, actor: int, points: int) -> tuple[Array, Array]:
        """Every exchange into the skin, summed in code-point order of its field's name, then reset (§8.2); and the
        same sum with each exchange over the ticks between its writes, its energy per tick, which a steady skin
        balances whatever the writer's cadence."""
        landed, per_tick = np.zeros(points, dtype=np.float64), np.zeros(points, dtype=np.float64)
        for name, every in self.exchanges.items():
            exchange = store.writable(name, actor)
            landed += exchange
            per_tick += exchange / every
            exchange[:] = 0.0
        return landed, per_tick


def _loss(skin_k: Array, emissivity: float, res: Reservoir) -> Array:
    """Each node's loss per m² to the reservoir, W/m²: h_c·(T - T_a) + εσ(T⁴ - T_a⁴)."""
    t_a = res.air_k
    return res.h_c_w_m2_k * (skin_k - t_a) + emissivity * SIGMA_W_M2_K4 * (skin_k**4 - t_a**4)


def secant(skin_k: Array, emissivity: float, air_k: float) -> Array:
    """The exact radiative secant per point, W/(m² K): εσ(T⁴ - T_a⁴) = h_r·(T - T_a)."""
    return emissivity * SIGMA_W_M2_K4 * (skin_k * skin_k + air_k * air_k) * (skin_k + air_k)


def advance(skin_k: Array, col: Columns, landed: Array, res: Reservoir, dt_s: float) -> Array:
    """One linearly implicit step of each node: the secant at the step's start, the exchange landed whole."""
    conductance = conductance_w_k(skin_k, col, res)
    return (col.capacity_j_k * skin_k + landed + dt_s * conductance * res.air_k) / (
        col.capacity_j_k + dt_s * conductance
    )


def conductance_w_k(skin_k: Array, col: Columns, res: Reservoir) -> Array:
    """Each node's conductance to the reservoir, H = A·(h_c + h_r(T)), at the exact secant taken at ``skin_k``."""
    return col.area_m2 * (res.h_c_w_m2_k + secant(skin_k, col.radiating_emissivity, res.air_k))


def steady(col: Columns, landed: Array, res: Reservoir, dt_s: float) -> Array:
    """Each node's fixed point of `advance` under ``landed``: the T at which the exchange's flux per area,
    q = E/(A·Δt), equals h_c·(T - T_a) + εσ(T⁴ - T_a⁴) (h_r·(T - T_a) is that radiation exactly). The loss is
    increasing and convex for T > 0, so Newton's method from the convective root (above the answer when q ≥ 0, below
    it when q < 0, after which one step lands above it) converges monotonically from its first step above; a fixed
    guess and a fixed stopping rule make it deterministic. It stops when a step is within what the residual's own
    rounding moves T by, so a cold root, where the residual's terms dwarf T's ulp, still stops (Trust S2);
    `Tissue.check_joins` keeps q where a root exists."""
    q, emissivity = landed / (col.area_m2 * dt_s), col.radiating_emissivity
    h_c, t_a = res.h_c_w_m2_k, res.air_k
    t = t_a + q / h_c
    for _ in range(_NEWTON_MAX):
        slope = h_c + 4.0 * emissivity * SIGMA_W_M2_K4 * t**3
        step = (_loss(t, emissivity, res) - q) / slope
        t = t - step
        scale = h_c * (np.abs(t) + t_a) + emissivity * SIGMA_W_M2_K4 * (t**4 + t_a**4) + np.abs(q)
        if np.all(np.abs(step) <= 4.0 * (np.spacing(t) + np.spacing(scale) / slope)):
            return t
    raise SteadySolveFailed(f"the steady skin solve did not converge in {_NEWTON_MAX} steps: {t}")
