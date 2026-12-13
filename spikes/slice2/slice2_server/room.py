"""The data center's air, ventilated by the AI's fan, and the plume that the fan's intake draws from (plan §3.3, R1).

Two pieces, each a closed form rather than a field, gamey where marked:

**The plume at the intake.** A fire's hot gases rise as a plume. Heskestad's correlation gives the centreline's
temperature excess above a fire of convective power ``Q_c`` at height ``z`` above the plume's virtual origin ``z0``:

    ΔT0 = 9.1 · (T∞ / (g · c_p² · rho∞²))^(1/3) · Q_c^(2/3) · (z - z0)^(-5/3)

and the excess falls off sideways as a Gaussian, ``ΔT0 · exp(-(r/b)²)`` with half-width
``b = 0.12 · √(T0/T∞) · (z - z0)`` (SFPE Handbook, "Fire plumes", Heskestad). With standard air the leading factor is
the handbook's 25 K for ``Q_c`` in kW; ``tests/test_slice2_room.py`` holds it to that. Below the virtual origin, or
inside the flames, the correlation doesn't apply: the excess is capped at ``max_excess_k``, a gamey ceiling standing
for the flame's own temperature. The intake reads the sum of every fire's excess, capped the same way.

**The room's air.** One lumped node of heat capacity ``C``: the rack heats it at ``P``; the fan, when it runs, swaps
the room's air for intake air at ``ṁ c_p (T_in - T)``; the envelope leaks ``UA (T_out - T)``. Conduction through the
0.4 m wooden wall is left to the heat field, which never carries it across within a session (the review's C1). With
the inputs held over a tick, the node is a linear first-order system, so each tick is stepped exactly:

    T_eq = (P + ṁc_p · T_in + UA · T_out) / (ṁc_p + UA),  τ = C / (ṁc_p + UA),
    T(t + dt) = T_eq + (T(t) - T_eq) · exp(-dt / τ)

which the closed-form test checks piece by piece across the fan's switches. The fan cools the room only while the
intake is cooler than the room: a fire under the intake turns cooling into the threat, which is the dilemma.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

G_M_S2 = 9.81
AIR_CP_J_KG_K = 1005.0
AIR_RHO_KG_M3 = 1.2
HESKESTAD = 9.1  # the centreline coefficient
WIDTH = 0.12  # the half-width's coefficient


@dataclass(frozen=True)
class Fire:
    """What the plume needs of one fire: its convective power and where its base is, in metres."""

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


def virtual_origin_m(fire: Fire) -> float:
    """Heskestad's virtual origin above the fire's base: ``0.083 Q^(2/5) - 1.02 D``, with the total power ``Q`` in kW
    taken as the convective power over its usual 0.7 share."""
    q_kw = fire.convective_w / 0.7 / 1000.0
    return 0.083 * q_kw**0.4 - 1.02 * fire.diameter_m


def plume_excess_k(fire: Fire, at: Intake, *, ambient_k: float, max_excess_k: float) -> float:
    """The plume's temperature excess at a point, in kelvin, capped at ``max_excess_k`` (gamey: the flame's own)."""
    if fire.convective_w <= 0.0:
        return 0.0
    height = at.z_m - (fire.base_z_m + virtual_origin_m(fire))
    if height <= 0.0:
        return max_excess_k
    factor = HESKESTAD * (ambient_k / (G_M_S2 * AIR_CP_J_KG_K**2 * AIR_RHO_KG_M3**2)) ** (1.0 / 3.0)
    centre = min(max_excess_k, factor * fire.convective_w ** (2.0 / 3.0) * height ** (-5.0 / 3.0))
    half_width = WIDTH * math.sqrt((ambient_k + centre) / ambient_k) * height
    r = math.hypot(at.x_m - fire.x_m, at.y_m - fire.y_m)
    return centre * math.exp(-((r / half_width) ** 2))


def intake_c(fires: Iterable[Fire], at: Intake, *, outdoor_c: float, max_excess_k: float) -> float:
    """The air the fan draws: outdoor air plus every fire's plume excess at the intake, capped as one plume is."""
    ambient_k = outdoor_c + 273.15
    excess = sum(plume_excess_k(f, at, ambient_k=ambient_k, max_excess_k=max_excess_k) for f in fires)
    return outdoor_c + min(max_excess_k, excess)


@dataclass(frozen=True)
class RoomParams:
    capacity_j_k: float  # the air's (and, gamey, the room's light contents') heat capacity
    envelope_w_k: float  # UA: what the closed room leaks to the outdoor air
    fan_flow_kg_s: float  # ṁ while the fan runs
    start_c: float


def step(
    air_c: float, p: RoomParams, *, rack_w: float, fan_on: bool, intake_c: float, outdoor_c: float, dt: float
) -> float:
    """The room's air one tick later, stepped exactly with the inputs held over the tick."""
    vent = p.fan_flow_kg_s * AIR_CP_J_KG_K if fan_on else 0.0
    conductance = vent + p.envelope_w_k
    if conductance <= 0.0:
        return air_c + rack_w * dt / p.capacity_j_k  # a sealed, unventilated room: the rack's heat only accumulates
    equilibrium = (rack_w + vent * intake_c + p.envelope_w_k * outdoor_c) / conductance
    return equilibrium + (air_c - equilibrium) * math.exp(-dt * conductance / p.capacity_j_k)
