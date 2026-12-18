"""The AI's rack, its motherboard (plan §3.3): one lumped thermal node in the data center's air, tripping at its limit.

Slice 1's heat-debt node with the rack's own constants and none of the body's coolant: the rack dissipates
``heat_w`` while it runs and sheds heat to the room's air at ``hA (T - T_air)``. Held over a tick with the room's air
fixed, that is a linear first-order system, stepped exactly as the room is:

    T_eq = T_air + P / hA,  tau = C / hA,  T(t + dt) = T_eq + (T(t) - T_eq) exp(-dt / tau)

The heat it sheds over the tick is what it dissipated less what it kept, ``P dt - C (T(t + dt) - T(t))``, so the
energy the room receives is exactly the energy the rack lost: no joule is made or lost between the two nodes.

At ``trip_c`` the rack shuts down for ``trip_s``: a tripped rack is the AI unable to act, and it dissipates nothing
while it is down (gamey: a thermal shutdown, then a restart). The fan keeps whatever state it had (owner, 2026-12-14):
the trip takes away the AI's hand on it, not the fan, so a running fan can still cool the room once the fire dies, and
a rack held at or over ``trip_c`` by hot air re-arms its trip every tick until the air lets it cool. The AI's pushes
heating it are week 2's (plan §3.5).
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RackParams:
    heat_w: float  # what it dissipates while it runs
    capacity_j_k: float
    h_a_w_k: float  # to the room's air
    start_c: float
    trip_c: float
    trip_s: float


@dataclass
class Rack:
    core_c: float
    tripped_s: float = 0.0

    @property
    def tripped(self) -> bool:
        return self.tripped_s > 0.0


def start(p: RackParams) -> Rack:
    return Rack(p.start_c)


def charge(r: Rack, p: RackParams, heat_j: float) -> None:
    """Add heat the rack's own work made (the AI's thinking and acting); its trip is judged at the next ``step``."""
    r.core_c += heat_j / p.capacity_j_k


def wet(r: Rack, seconds: float) -> None:
    """Water on the rack: it stays tripped at least ``seconds`` from now (a trip already longer stands)."""
    r.tripped_s = max(r.tripped_s, seconds)


def step(r: Rack, p: RackParams, *, air_c: float, dt: float) -> float:
    """Advance the rack one tick with the room's air held at ``air_c``; return the mean power it shed to the air."""
    power = 0.0 if r.tripped else p.heat_w
    equilibrium = air_c + power / p.h_a_w_k
    before = r.core_c
    r.core_c = equilibrium + (before - equilibrium) * math.exp(-dt * p.h_a_w_k / p.capacity_j_k)
    r.tripped_s = p.trip_s if r.core_c >= p.trip_c else max(0.0, r.tripped_s - dt)
    return power - p.capacity_j_k * (r.core_c - before) / dt
