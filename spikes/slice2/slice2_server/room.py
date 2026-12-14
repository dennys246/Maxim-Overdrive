"""The data center's air, ventilated by the AI's fan, and the plume that the fan's intake draws from (plan §3.3, R1).

Two pieces, each a closed form rather than a field, gamey where marked. The sources are Heskestad's correlations as
NIST's CFAST Technical Reference Guide (NIST SP 1889v1, §3.3) states them; the review checked every constant there.

**The plume at the intake.** A fire's hot gases rise as a plume. Its centreline's temperature excess above a fire of
convective power ``Q_c`` at height ``z`` above the plume's virtual origin ``z0`` (CFAST TR eq. 3.22):

    ΔT0 = min(900 K, 9.1 · (T∞ / (g · c_p² · rho∞²))^(1/3) · Q_c^(2/3) · (z - z0)^(-5/3))

with ``z0 = 0.083 Q^(2/5) - 1.02 D`` from the total power ``Q`` in kW (eq. 3.18). With standard air the leading factor
is the handbook's 25 K for ``Q_c`` in kW; ``tests/test_slice2_room.py`` holds it to that. The excess falls off
sideways as ``ΔT0 · exp(-(r/s)²)`` with ``s = 0.14 · √(T0/T∞) · (z - z0)`` (eq. 3.24). Like CFAST, the far-field
correlation is used inside the mean flame too, bounded only by the 900 K cap Heskestad suggests. Below the virtual
origin the correlation is undefined: a point there over the fire's disc reads the cap and any other point reads
nothing (gamey: no plume reaches below where it starts). Every fire here is a free plume: the scene keeps each fuel off
the walls (owner, 2026-12-14), since a fire against a wall rises as its mirror image's (§3.3.2), about four times
hotter at the intake.

**The room's air.** One lumped node of heat capacity ``C``: the rack heats it at ``P``, and the fan, when it runs,
swaps the room's air for intake air at ``ṁ c_p (T_in - T)``. Nothing else cools it (plan §3.3: the fan alone; owner,
2026-12-14): with the fan off it only warms. Conduction through the 0.4 m wooden wall is left out: the heat field ends
at the wall's back face. With the inputs held over a tick the node is a linear first-order system, stepped exactly:

    T_eq = T_in + P / (ṁ c_p),  τ = C / (ṁ c_p),  T(t + dt) = T_eq + (T(t) - T_eq) · exp(-dt / τ)

which the closed-form test checks piece by piece across the fan's switches. The fan cools the room only while the
intake is cooler than the room: a fire under the intake turns cooling into the threat, which is the dilemma.

**The books.** The fan's air carries the plume's heat into the room, so that heat leaves the alley: ``draws`` gives
each fire's share of what the fan takes, at most its own convective power, and the sim debits it from what the fire
hands the cells. Every joule of a fire's convective power lands once, in the cells or in the room.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

G_M_S2 = 9.81
AIR_CP_J_KG_K = 1005.0
AIR_RHO_KG_M3 = 1.2
HESKESTAD = 9.1  # the centreline coefficient (CFAST TR eq. 3.22)
WIDTH = 0.14  # the 1/e radius's coefficient (eq. 3.24)
MAX_EXCESS_K = 900.0  # the centreline's ceiling, Heskestad's suggested maximum (CFAST TR, after eq. 3.25)


@dataclass(frozen=True)
class Plume:
    """What the plume needs of one fire: its total and convective powers, and where its base is, in metres."""

    power_w: float
    convective_w: float
    x_m: float
    y_m: float
    base_z_m: float
    diameter_m: float


@dataclass(frozen=True)
class Intake:
    x_m: float
    y_m: float
    z_m: float


def virtual_origin_m(fire: Plume) -> float:
    """Heskestad's virtual origin above the fire's base: ``0.083 Q^(2/5) - 1.02 D``, the total power ``Q`` in kW."""
    q_kw = fire.power_w / 1000.0
    return 0.083 * q_kw**0.4 - 1.02 * fire.diameter_m


def plume_excess_k(fire: Plume, at: Intake, *, ambient_k: float) -> float:
    """The plume's temperature excess at a point, in kelvin (eqs. 3.22 and 3.24, capped at ``MAX_EXCESS_K``)."""
    if fire.convective_w <= 0.0:
        return 0.0
    r = math.hypot(at.x_m - fire.x_m, at.y_m - fire.y_m)
    height = at.z_m - (fire.base_z_m + virtual_origin_m(fire))
    if height <= 0.0:
        return MAX_EXCESS_K if r <= fire.diameter_m / 2.0 else 0.0  # gamey: see the module's docstring
    factor = HESKESTAD * (ambient_k / (G_M_S2 * AIR_CP_J_KG_K**2 * AIR_RHO_KG_M3**2)) ** (1.0 / 3.0)
    centre = min(MAX_EXCESS_K, factor * fire.convective_w ** (2.0 / 3.0) * height ** (-5.0 / 3.0))
    sigma = WIDTH * math.sqrt((ambient_k + centre) / ambient_k) * height
    return centre * math.exp(-((r / sigma) ** 2))


def intake_c(fires: Sequence[Plume], at: Intake, *, outdoor_c: float) -> float:
    """The air at the intake: outdoor air plus the fires' plume excesses, summed (gamey: plumes don't add, but two
    fires under one intake are a later slice's) and capped as one plume is."""
    ambient_k = outdoor_c + 273.15
    return outdoor_c + min(MAX_EXCESS_K, sum(plume_excess_k(f, at, ambient_k=ambient_k) for f in fires))


def draws(fires: Sequence[Plume], at: Intake, *, outdoor_c: float, flow_kg_s: float) -> tuple[float, ...]:
    """The heat the fan takes from each fire's plume, in watts: its air's excess over the outdoor air, ``ṁ c_p ΔT``,
    shared by each fire's excess at the intake and never more than that fire's convective power."""
    ambient_k = outdoor_c + 273.15
    excess = [plume_excess_k(f, at, ambient_k=ambient_k) for f in fires]
    total = sum(excess)
    if total <= 0.0:
        return tuple(0.0 for _ in fires)
    scale = min(MAX_EXCESS_K, total) / total
    return tuple(min(f.convective_w, flow_kg_s * AIR_CP_J_KG_K * e * scale) for f, e in zip(fires, excess, strict=True))


@dataclass(frozen=True)
class RoomParams:
    capacity_j_k: float  # the air's (and, gamey, the room's light contents') heat capacity
    fan_flow_kg_s: float  # ṁ while the fan runs
    start_c: float


def step(air_c: float, p: RoomParams, *, rack_w: float, fan_on: bool, intake_c: float, dt: float) -> float:
    """The room's air one tick later, stepped exactly with the inputs held over the tick."""
    if not fan_on:
        return air_c + rack_w * dt / p.capacity_j_k  # closed and unventilated: the rack's heat only accumulates
    vent = p.fan_flow_kg_s * AIR_CP_J_KG_K
    equilibrium = intake_c + rack_w / vent
    return equilibrium + (air_c - equilibrium) * math.exp(-dt * vent / p.capacity_j_k)
