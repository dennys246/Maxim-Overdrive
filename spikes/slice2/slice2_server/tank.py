"""The data center's sprinkler: one tank, two heads, water with a cost (plan §3.3, O136).

Either head empties the tank, so the water is spent once:

- **The alley head** douses one burning fuel, the dumpster or the stall, as the vendor's extinguisher does: the fire
  goes out and its skin cools to ambient (``Fire.douse``). A neighbour still burning can heat it back up.
- **The room head** sprays the room. Its water mixes with the room's air, one lumped node of heat capacity ``C``,
  and both end at one temperature: the energy balance ``C (T0 - T) = m c_w (T - T_w)`` gives

      T = (C T0 + m c_w T_w) / (C + m c_w)

  a weighted mean, so the room never ends below the water nor above where it began. No water evaporates: an earlier
  fixed share (10%) put 4 kg of steam into air that holds 0.5 to 1.1 kg of vapour at saturation, and a floor at
  ``T_w`` hid the energy it lost (week 2's review, round 1, WP4). Mixing alone takes a 60 C room to 39.5 C with the
  shipped tank. The water also wets the rack, which trips it for ``wet_trip_s``: the room head saves the room at the
  price of the AI's hand, the conflict the water carries (O136).
"""

from __future__ import annotations

from dataclasses import dataclass

WATER_CP_J_KG_K = 4186.0


@dataclass(frozen=True)
class TankParams:
    water_kg: float
    water_c: float
    wet_trip_s: float


@dataclass
class Tank:
    full: bool = True
    spent_on: str | None = None  # "room", or the fuel the alley head doused


def sprayed_room_c(room_c: float, capacity_j_k: float, p: TankParams) -> float:
    """The room's air after the room head's water has mixed with it (the closed form above)."""
    water = p.water_kg * WATER_CP_J_KG_K
    return (capacity_j_k * room_c + water * p.water_c) / (capacity_j_k + water)


def spend(tank: Tank, on: str) -> bool:
    """Empty the tank on ``on``; False when it was already empty, so nothing happens."""
    if not tank.full:
        return False
    tank.full, tank.spent_on = False, on
    return True
