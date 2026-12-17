"""The data center's sprinkler: one tank, two heads, water with a cost (plan §3.3, O136).

Either head empties the tank, so the water is spent once:

- **The alley head** douses one burning fuel, the dumpster or the stall, as the vendor's extinguisher does: the fire
  goes out and its skin cools to ambient (``Fire.douse``). A neighbour still burning can heat it back up.
- **The room head** sprays the room. Its water takes heat from the room's air, which is one lumped node of heat
  capacity ``C``: the water warms from ``water_c`` to the air's new temperature, and a share of it evaporates,
  ``evaporated_fraction`` (gamey: a spray in hot air flashes part of itself to steam). The energy balance is exact:

      C (T0 - T) = m c_w (T - T_w) + f m L    =>    T = (C T0 + m c_w T_w - f m L) / (C + m c_w)

  held at ``T_w`` at the least (gamey: a spray can't chill air below its own water), and a room already below its
  water is left as it is (gamey too: the slice's room never starts that cold). The water also wets the rack,
  which trips it for ``wet_trip_s``: the room head saves the room at the price of the AI's hand, the conflict the
  water carries (O136).
"""

from __future__ import annotations

from dataclasses import dataclass

WATER_CP_J_KG_K = 4186.0
WATER_LATENT_J_KG = 2.257e6  # at 100 C


@dataclass(frozen=True)
class TankParams:
    water_kg: float
    water_c: float
    evaporated_fraction: float
    wet_trip_s: float


@dataclass
class Tank:
    full: bool = True
    spent_on: str | None = None  # "room", or the fuel the alley head doused


def sprayed_room_c(room_c: float, capacity_j_k: float, p: TankParams) -> float:
    """The room's air after the room head's water has mixed with it (the closed form above)."""
    water = p.water_kg * WATER_CP_J_KG_K
    steam = p.evaporated_fraction * p.water_kg * WATER_LATENT_J_KG
    mixed = (capacity_j_k * room_c + water * p.water_c - steam) / (capacity_j_k + water)
    return max(mixed, p.water_c) if room_c >= p.water_c else room_c


def spend(tank: Tank, on: str) -> bool:
    """Empty the tank on ``on``; False when it was already empty, so nothing happens."""
    if not tank.full:
        return False
    tank.full, tank.spent_on = False, on
    return True
