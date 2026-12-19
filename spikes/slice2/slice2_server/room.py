"""The data center's air, ventilated by the AI's fan, and the fires' plumes its intake draws from (plan §3.3, R1).

Two pieces, each a closed form rather than a field, gamey where marked. The sources are Heskestad's correlations as
NIST's CFAST Technical Reference Guide (NIST SP 1889v1, §3.3) states them; the review checked every constant there.

**The plume at the intake.** A fire's hot gases rise as a plume. Its centreline's temperature excess above a fire of
convective power ``Q_c`` at height ``z`` above the plume's virtual origin ``z0`` (CFAST TR eq. 3.22):

    ΔT0 = min(900 K, 9.1 · (T∞ / (g · c_p² · rho∞²))^(1/3) · Q_c^(2/3) · (z - z0)^(-5/3))

with ``z0 = D (-1.02 + 1.4 Q*^(2/5))`` from the total power's ``Q* = Q / (rho∞ c_p T∞ √g D^(5/2))`` (eq. 3.18), the
same ``Q*`` as the mean flame height's (eq. 3.19). With standard air the leading factor is the handbook's 25 K for
``Q_c`` in kW; ``tests/test_slice2_room.py`` holds it to that. The excess falls off
sideways as ``ΔT0 · exp(-(r/s)²)`` with ``s = 0.14 · √(T0/T∞) · (z - z0)`` (eq. 3.24). Like CFAST, the far-field
correlation is used inside the mean flame too, bounded only by the 900 K cap Heskestad suggests. Below the virtual
origin the correlation is undefined: a point there over the fire's disc reads the cap and any other point reads
nothing (gamey: no plume reaches below where it starts). Every fire here is a free plume: the scene keeps each fuel off
the walls (owner, 2026-12-14), since a fire against a wall rises as its mirror image's (§3.3.2), about four times
hotter at the intake.

**The room's air.** One lumped node of heat capacity ``C``: the rack heats it at ``P``, and the fan, when it runs,
swaps the room's air for intake air at ``ṁ c_p (T_in - T)``. Nothing else cools it (plan §3.3: the fan alone; owner,
2026-12-14): with the fan off it only warms. Conduction through the 0.4 m wooden wall and its 1.92 m^2 of glass is
left out: the heat field ends at the wall's back face (known gap: slice 2's window passes no heat). With the inputs
held over a tick the node is a linear first-order system, stepped exactly:

    T_eq = T_in + P / (ṁ c_p),  τ = C / (ṁ c_p),  T(t + dt) = T_eq + (T(t) - T_eq) · exp(-dt / τ)

which the closed-form test checks piece by piece across the fan's switches. The fan cools the room only while the
intake is cooler than the room: a fire under the intake turns cooling into the threat, which is the dilemma.

**What the fan draws.** Not the point excess at the intake (the centreline there can be several hundred kelvin), but a
mixed sample: each fire gets the part of the fan's flow its excess there claims, and that part takes the fire's heat
only in proportion to the plume's mass it is of, ``Q_c · min(ṁ_i, ṁ(z)) / ṁ(max(z, L))``, with the plume's mass from
Heskestad's entrainment (eq. 3.17), and nothing at or below the fuel, where no heat has been released (DD1). Below the
mean flame the mass shrinks to the fuel (``ṁ(L) · z / L``, the same section) and so, gamey, does the heat released below
``z`` (the guide says nothing of the energy inside the flame): the fan takes the plume's mass at the intake, never more
than it holds, over the flame tip's flow, so an intake at height ``z`` inside the flame takes at most ``Q_c · z / L``
(the build review's DQ1 and DS1). Gamey too: where several plumes reach the intake, the fan's flow is split among them
by their excesses there, a rule that counts the fan's air once (plumes merge, which is a later slice's work) rather than
a merged plume's correlation (DQ2, DN1).

**The books.** The fan's air carries that heat into the room, so it leaves the alley: the sim debits each fire's draw
from what the fire hands the cells. Every joule of a fire's
convective power lands once: in the cells, or in the fan's air, which heats the room and leaves with its exhaust.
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


def _q_star(fire: Plume, ambient_k: float) -> float:
    """The fire's dimensionless total power, ``Q / (rho∞ c_p T∞ √g D^(5/2))`` (CFAST TR eqs. 3.18 and 3.19)."""
    return fire.power_w / (AIR_RHO_KG_M3 * AIR_CP_J_KG_K * ambient_k * math.sqrt(G_M_S2) * fire.diameter_m**2.5)


def virtual_origin_m(fire: Plume, *, ambient_k: float) -> float:
    """Heskestad's virtual origin above the fire's base (CFAST TR eq. 3.18): ``z0 = D (-1.02 + 1.4 Q*^(2/5))``."""
    return fire.diameter_m * (-1.02 + 1.4 * _q_star(fire, ambient_k) ** 0.4)


def plume_excess_k(fire: Plume, at: Intake, *, ambient_k: float) -> float:
    """The plume's temperature excess at a point, in kelvin (eqs. 3.22 and 3.24, capped at ``MAX_EXCESS_K``)."""
    if fire.convective_w <= 0.0 or at.z_m <= fire.base_z_m:
        return 0.0  # no plume, or below the fuel, where none rises (the build review's delta 5, DV1)
    r = math.hypot(at.x_m - fire.x_m, at.y_m - fire.y_m)
    height = at.z_m - (fire.base_z_m + virtual_origin_m(fire, ambient_k=ambient_k))
    if height <= 0.0:
        return MAX_EXCESS_K if r <= fire.diameter_m / 2.0 else 0.0  # gamey: see the module's docstring
    factor = HESKESTAD * (ambient_k / (G_M_S2 * AIR_CP_J_KG_K**2 * AIR_RHO_KG_M3**2)) ** (1.0 / 3.0)
    centre = min(MAX_EXCESS_K, factor * fire.convective_w ** (2.0 / 3.0) * height ** (-5.0 / 3.0))
    sigma = WIDTH * math.sqrt((ambient_k + centre) / ambient_k) * height
    return centre * math.exp(-((r / sigma) ** 2))


def flame_height_m(fire: Plume, *, ambient_k: float) -> float:
    """Heskestad's mean flame height above the fuel (CFAST TR eq. 3.19): ``L = D (-1.02 + 3.7 Q*^(2/5))``."""
    return fire.diameter_m * (-1.02 + 3.7 * _q_star(fire, ambient_k) ** 0.4)


def plume_flow_kg_s(fire: Plume, z_m: float, *, ambient_k: float) -> float:
    """The mass the plume carries at height ``z_m``: Heskestad's entrainment (CFAST TR eq. 3.17) above the mean
    flame, and below it the flame tip's flow in proportion to the height over the fuel (the same section)."""
    above_base, tip = z_m - fire.base_z_m, flame_height_m(fire, ambient_k=ambient_k)
    if 0.0 < above_base < tip:
        return _entrained(fire, tip, ambient_k) * above_base / tip
    return _entrained(fire, above_base, ambient_k)


def _entrained(fire: Plume, above_base_m: float, ambient_k: float) -> float:
    height = above_base_m - virtual_origin_m(fire, ambient_k=ambient_k)
    if height <= 0.0:
        return 0.0
    q_c = fire.convective_w
    lead = 0.196 * (G_M_S2 * AIR_RHO_KG_M3**2 / (AIR_CP_J_KG_K * ambient_k)) ** (1.0 / 3.0)
    tail = 2.9 * q_c ** (2.0 / 3.0) / ((math.sqrt(G_M_S2) * AIR_CP_J_KG_K * AIR_RHO_KG_M3 * ambient_k) ** (2.0 / 3.0))
    return lead * q_c ** (1.0 / 3.0) * height ** (5.0 / 3.0) * (1.0 + tail / height ** (5.0 / 3.0))


def draws(fires: Sequence[Plume], at: Intake, *, outdoor_c: float, flow_kg_s: float) -> tuple[float, ...]:
    """The heat the fan's air takes from each fire's plume, in watts (the module's "What the fan draws"): the fan's
    flow split among the fires by their excesses at the intake, each part taking ``ṁ_i c_p ΔT_i`` (the excesses
    capped together as one plume is), and never more than its share of the plume's mass carries (``_share``; the build
    review's DP1, DQ1, DQ2, DS1 and DD1)."""
    ambient_k = outdoor_c + 273.15
    excess = [plume_excess_k(f, at, ambient_k=ambient_k) for f in fires]
    total = sum(excess)
    if total <= 0.0:
        return tuple(0.0 for _ in fires)
    capped = min(MAX_EXCESS_K, total)
    return tuple(
        min(
            _share(f, at, flow_kg_s * e / total, ambient_k) * f.convective_w,
            flow_kg_s * AIR_CP_J_KG_K * capped * e / total,
        )
        for f, e in zip(fires, excess, strict=True)
    )


def _share(fire: Plume, at: Intake, flow_kg_s: float, ambient_k: float) -> float:
    """The part of the fire's heat a flow of ``flow_kg_s`` carries off: the mass it takes from the plume at the intake
    (never more than the plume holds there), over the plume's mass where all its heat has been released, at the
    intake or, inside the flame, at its tip (the build review's DQ1 and DS1)."""
    if at.z_m <= fire.base_z_m:
        return 0.0  # at or below the fuel no heat has been released yet (the build review's DD1)
    tip_z_m = fire.base_z_m + flame_height_m(fire, ambient_k=ambient_k)
    whole = plume_flow_kg_s(fire, max(at.z_m, tip_z_m), ambient_k=ambient_k)
    if whole <= 0.0:
        return 0.0  # a fire with no plume (no power): no share, never a division by zero (DZ3)
    return min(flow_kg_s, plume_flow_kg_s(fire, at.z_m, ambient_k=ambient_k)) / whole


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
