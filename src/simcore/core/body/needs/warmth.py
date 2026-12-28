"""Warmth (`bodies.md` §8.2's "Warmth through the interface"; O277 C2, C3, C7): a body's core as one node, coupled to
tissue's skin nodes by blood, with an ANALOG stand-in controller until an agent drives its effectors.

**The plant** (the world's physics) steps the core over the law's period at the effectors' means and writes, per skin
point, the exchange ``warmth.skin``: that point's conduction less its share of evaporation, which tissue lands at its
next step (the exchange's one-step lag, §8.2). With ``k`` the blood's conductance per flow and ``h`` the tissue's
passive conductance per m², the conductance to point ``i`` is ``Kᵢ = k · SBF · aᵢ/A + h · aᵢ``: a share of the skin
blood flow by area, and the tissue between (Gagge 1986's ``(5.28 + 1.163·SKBF)``, O284). The core is stepped
implicitly in its own temperature against the skin as step 3's tissue law left it,

    T_c' = (C_c·T_c + Δt·(M + Σ Kᵢ·T_sᵢ)) / (C_c + Δt·ΣKᵢ),

so the core is stable at any step, and each point's conduction is ``Δt·Kᵢ·(T_c' - T_sᵢ)``, which sums to what the core
lost (equal in exact arithmetic, to rounding in floats): the exchange books conduction antisymmetrically
(`sim_core.md` §5.1). Evaporation is ``sweat · latent heat``, shared by area; the plant books it and the heat made
in the `bodies` ledger as it writes them. ``M`` is the
mean of ``metabolic_rate`` floored at the archetype's basal metabolism (Bio-faithful N-2), so neither a controller
nor a join's initial takes a body below it.

**The stand-in** is Gagge's two-node control in its 1986 form (Gagge, Fobelets and Berglund 1986, appendix B, whose
one listing gives the form and every constant; O277 C7, amendment 8): from the
warm and cold signals of the core and of the mean skin against their set points, skin blood flow is a ratio of the
warm core and cold skin signals and shivering their cold product (BF-8); sweating is the warm mean body's, a weighted
mean of skin and core, scaled by the warm skin's. The weight is 1986's set-point 0.10 for both, where 1986 weights
the actual mean body by blood flow (`known_gaps/warmth-s-stand-in-departs-from-gagge-1986.md`). It reads
the core and the skin as the tick's step 3 left them, as an agent reads tick T's frame (O277 amendment 6, D3); raw,
not through the rows' pooling, units and rounding, and the skin's plain mean over points, not an area mean: that read
is the strict red gate "The SEM stimulus laws step (checklists.md)" flips. Every constant is in ``data/needs/
warmth.yaml``, each marked with where it came from; those with no primary source are listed in `known_gaps/
warmth-s-unsourced-body-values.md`.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from simcore.core.body.need_files import NeedFile
from simcore.core.body.needs.module import Array, Constant, ControlStep, PlantStep, require_constants
from simcore.core.body.reservoir import CELSIUS_ZERO_K
from simcore.core.body.spec import Archetype
from simcore.core.body.store import SKIN
from simcore.core.refusals import RefusalCode, Refused

CORE = "core"
METABOLIC = "metabolic_rate"  # W
BLOOD_FLOW = "skin_blood_flow"  # L/min
SWEAT = "sweat_rate"  # g/min
EXCHANGE = "skin"  # the exchange into tissue.skin, `warmth.skin`
CORE_TOP_K = 10_000.0  # core_temperature's valid range is 0-10,000 K (sem_stimuli.md §2.2): its store's bounds, exactly
_G_PER_KG, _S_PER_MIN = 1000.0, 60.0
_PARAMS = {  # what the plant reads, each in its unit and on the range its law is defined on (Trust S1)
    "blood_conductance": Constant("W/K per L/min", lo_open=True),
    "passive_conductance": Constant("W/(m2 K)"),
    "latent_heat": Constant("J/kg", lo_open=True),
}
_STAND_IN = {  # what the stand-in reads, likewise
    "core_set_point": Constant("K", lo_open=True),
    "skin_set_point": Constant("K", lo_open=True),
    "skin_weight": Constant("ratio", hi=1.0),
    "basal_blood_flow": Constant("L/min"),
    "dilation": Constant("L/min per K"),
    "constriction": Constant("1/K"),
    "sweating": Constant("g/min per K"),
    "sweat_skin_scale": Constant("K", lo_open=True),  # a divisor
    "shivering": Constant("W/K2"),
    "resting_metabolism": Constant("W"),
}


def _param(params: object, name: str) -> float:
    value: float = params[name]["value"]  # type: ignore[index]  # the format read a float
    return value


@dataclass(frozen=True)
class Warmth:
    """The need ``warmth``: its law ``two_node``, its one store, three effectors, no plant input, and its read."""

    name: str = "warmth"
    law: str = "two_node"
    version: int = 1
    stores: tuple[str, ...] = (CORE,)
    effectors: tuple[str, ...] = (BLOOD_FLOW, METABOLIC, SWEAT)
    plant_inputs: tuple[str, ...] = ()
    reads: tuple[str, ...] = (SKIN,)
    perceivable: tuple[str, ...] = (CORE,)  # core_temperature's source (sem_stimuli.md §2.2, O278; Bio-faithful N1)

    def plant(self, s: PlantStep) -> None:
        core, skin, dt = s.stores[CORE], s.reads[SKIN], s.dt_s
        areas = np.array([p.area_m2 for p in s.body.skin], dtype=np.float64)
        share = areas / math.fsum(areas)
        made = max(s.means[METABOLIC], s.body.thermal.basal_w)
        blood = _param(s.params, "blood_conductance") * s.means[BLOOD_FLOW] * share  # W/K per point
        k = blood + _param(s.params, "passive_conductance") * areas  # with the tissue's own, per m² (Gagge 1986)
        evaporated = s.means[SWEAT] / _S_PER_MIN / _G_PER_KG * _param(s.params, "latent_heat") * share  # W per point
        capacity = s.body.thermal.core_capacity_j_k
        after = (capacity * core + dt * (made + math.fsum(k * skin))) / (capacity + dt * math.fsum(k))
        exchange = s.exchanges[EXCHANGE]
        exchange += dt * k * (after - skin) - dt * evaporated  # a second write before landing adds (§8.2)
        core[:] = after
        s.booked["metabolic"] = dt * made
        s.booked["evaporation"] = -dt * math.fsum(evaporated)

    def content_j(self, stores: Mapping[str, Array], body: Archetype) -> float:
        """The core's heat: its capacity, the body's less its skin columns', over its temperature above 0 °C."""
        return body.thermal.core_capacity_j_k * (float(stores[CORE][0]) - CELSIUS_ZERO_K)

    def check(self, file: NeedFile) -> None:
        """Every constant the plant and the stand-in read, and the one exchange the plant writes, into tissue's skin."""
        what = f"need {file.name}"
        require_constants(what, "params", file.params, _PARAMS)
        require_constants(what, "stand_in", file.stand_in, _STAND_IN)
        exchange = file.exchanges.get(EXCHANGE)
        if set(file.exchanges) != {EXCHANGE} or exchange is None or exchange.target != SKIN:
            message = f"{what}: its plant writes one exchange, {EXCHANGE!r} into {SKIN}, not {sorted(file.exchanges)}"
            raise Refused(message, code=RefusalCode.DANGLING_REFERENCE, field="exchanges")
        bounds = file.stores[CORE].bounds
        if (bounds.lo, bounds.hi) != (0.0, CORE_TOP_K):  # physical impossibility only (bodies.md §8.1, O289)
            message = f"{what}: store {CORE}'s bounds must be [0, {CORE_TOP_K:g}] K, not [{bounds.lo!r}, {bounds.hi!r}]"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="bounds")
        for name in (BLOOD_FLOW, SWEAT, METABOLIC):  # a rate the plant books: never below zero (delta 2 Trust D2-SF1)
            r = file.effectors[name].range
            if r.lo < 0.0:
                message = f"{what}: effector {name}'s range must start at 0 or above, not [{r.lo:g}, {r.hi:g}]"
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field=name)

    def stable_period_s(self, file: NeedFile, body: Archetype) -> float:
        """P·Kᵢ ≤ C_sᵢ at every point at the flow range's ceiling: the lagged exchange then never overshoots the
        skin's own step (the closed-form test's ‖G‖∞ ≤ 1), so the coupling neither oscillates nor diverges."""
        areas = np.array([p.area_m2 for p in body.skin], dtype=np.float64)
        flow = file.effectors[BLOOD_FLOW].range.hi
        k = _param(file.params, "blood_conductance") * flow * areas / math.fsum(areas)
        k += _param(file.params, "passive_conductance") * areas
        # a point with no coupling bounds no period; a float quotient past the largest float is inf, as it should be
        # (delta 3 Trust D3-Z: an underflowed or subnormal k divided as an array warned)
        bounds = (float(c) / float(ki) for c, ki in zip(body.thermal.skin_capacity_j_k, k, strict=True) if ki > 0.0)
        return min(bounds, default=math.inf)

    def control(self, s: ControlStep) -> None:
        sp = s.stand_in
        core = float(s.stores[CORE][0])
        skin = math.fsum(s.reads[SKIN]) / len(s.reads[SKIN])  # a plain mean: the red gate's read pools by area
        core_set, skin_set, weight = (_param(sp, p) for p in ("core_set_point", "skin_set_point", "skin_weight"))
        warm_core, cold_core = _signals(core, core_set)
        warm_skin, cold_skin = _signals(skin, skin_set)
        warm_body, _ = _signals(weight * skin + (1.0 - weight) * core, weight * skin_set + (1.0 - weight) * core_set)
        dilate = _param(sp, "basal_blood_flow") + _param(sp, "dilation") * warm_core
        commands = {
            BLOOD_FLOW: dilate / (1.0 + _param(sp, "constriction") * cold_skin),
            SWEAT: _grown(_param(sp, "sweating") * warm_body, warm_skin / _param(sp, "sweat_skin_scale")),
            METABOLIC: _param(sp, "resting_metabolism") + _param(sp, "shivering") * cold_core * cold_skin,
        }
        for name, value in commands.items():
            r = s.ranges[name]
            _set(s.effectors[name], min(max(value, r.lo), r.hi))  # the effector's range is the ceiling (§6.4)


_LN_FLOAT_MAX = math.log(float.fromhex("0x1.fffffffffffffp+1023"))  # the largest float's, 709.78: exp raises above


def _grown(base: float, exponent: float) -> float:
    """``base · e^exponent``, which the effector's range then clips; past the largest float it is ``inf``, above any
    ceiling, where ``math.exp`` would raise (3b delta 3 Trust D3-SF1: an accepted file overflowed every join's tick,
    the shipped one at a skin mean near 7,900 K). Below that, the same product as before, bit for bit."""
    if exponent <= _LN_FLOAT_MAX:
        return base * math.exp(exponent)
    if base <= 0.0:  # no warm body, no sweat, however warm the skin: 0 · e^x, never 0 · inf
        return 0.0
    return math.inf if math.log(base) + exponent > _LN_FLOAT_MAX else math.exp(math.log(base) + exponent)


def _signals(value: float, set_point: float) -> tuple[float, float]:
    """Gagge's warm and cold signals: how far above, and how far below, the set point a temperature stands."""
    return max(value - set_point, 0.0), max(set_point - value, 0.0)


def _set(effector: Array, value: float) -> None:
    effector[:] = value
