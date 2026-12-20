"""The debris pool (`docs/design/world_model.md` §2, O249): where destroyed solid mass and its heat go.

Destroyed solid mass is never silently deleted. When Topology destroys solid cells (`MaterialGrid.destroy`), each
cell's mass (density times volume) and sensible heat above 0 °C (rho_cp times T times volume, the reference of
`heat.heat_energy_j`) move here, per material: an inert pool in no gas, which no vent carries and which exchanges no
heat in Phase 1 (the Known gap `the-debris-pool-never-cools`). It is world-level until Phase 2's zones split it.

The cell a solid leaves becomes air at the solid's temperature, and the grid's air conducts heat it got from no
source. That air is booked apart, as `AirFill` (the Known gap `a-destroyed-cell-fills-with-air-at-the-solid-s-
temperature`), so the pool keeps each material's own heat and destruction moves the books, never empties them; the
ledger's lines are `tile_and_client.md` §5.4's. The world books no input itself (a source's power, an imagined
object's mass and heat): the Known gap `an-imagined-object-enters-the-books-on-no-input-line`.

Both are frozen values: a destruction makes new ones, so a rolled-back window restores them by reference.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from simcore.core.materials import AIR_ID, MaterialTable


@dataclass(frozen=True)
class DebrisPool:
    """Each material's destroyed mass in kg and sensible heat in J relative to 0 °C (negative below it), indexed by
    material id; air's row is always zero, since only solid cells are destroyed."""

    kg: tuple[float, ...]
    j: tuple[float, ...]

    def __post_init__(self) -> None:
        if len(self.kg) != len(self.j) or not (all(map(_mass, self.kg)) and all(map(_heat, self.j))):
            raise ValueError("a debris pool is one finite float of kg (never negative) and of J per material id")

    @classmethod
    def empty(cls, materials: MaterialTable) -> DebrisPool:
        n = _rows(materials)
        return cls((0.0,) * n, (0.0,) * n)

    @property
    def total_kg(self) -> float:
        return float(sum(self.kg))

    @property
    def total_j(self) -> float:
        return float(sum(self.j))


@dataclass(frozen=True)
class AirFill:
    """The air that has filled destroyed cells: its mass in kg (on no other book: the grid's air is not gas) and the
    heat it appeared with, in J relative to 0 °C."""

    kg: float = 0.0
    j: float = 0.0

    def __post_init__(self) -> None:
        # Floats exactly, as the digest writes them (an int would hash as u64). Mass is never negative, as nothing is
        # drawn out; heat is relative to 0 °C, so a cell destroyed below it books negative J.
        if not (_mass(self.kg) and _heat(self.j)):
            raise ValueError("an air fill is a finite float of kg (never negative) and of J")


# The debris pool and its air fill, as the grid holds them.
Debris = tuple[DebrisPool, AirFill]


def _heat(v: object) -> bool:
    return type(v) is float and math.isfinite(v)


def _mass(v: object) -> bool:
    return type(v) is float and math.isfinite(v) and v >= 0.0


def nothing_destroyed(materials: MaterialTable) -> Debris:
    """A new world's debris: an empty pool for ``materials`` and no air fill."""
    return DebrisPool.empty(materials), AirFill()


def checked(debris: Debris, materials: MaterialTable) -> Debris:
    """``debris``, refused unless its pool has one row per id of ``materials`` (the grid's table)."""
    if len(debris[0].kg) != _rows(materials):
        raise ValueError(f"a debris pool for this table has {_rows(materials)} rows, got {len(debris[0].kg)}")
    return debris


def _rows(materials: MaterialTable) -> int:
    return max(materials.by_id) + 1


def booked(
    debris: Debris,
    cells: tuple[npt.NDArray[np.generic], npt.NDArray[np.generic]],
    *,
    materials: MaterialTable,
    cell_volume_m3: float,
) -> Debris:
    """``debris`` with solid cells destroyed: ``cells`` holds their material ids and temperatures, read before the
    cells become air, in C order, so the same cells book the same bits."""
    (pool, fill), ids, temps = debris, np.asarray(cells[0], dtype=np.uint8), cells[1].astype(np.float64)
    if (ids == AIR_ID).any():
        raise ValueError("only solid cells are destroyed: an air cell reached the debris pool")
    n = len(pool.kg)
    density = np.array([materials.by_id[i].density_kg_m3 if i in materials.by_id else 0.0 for i in range(n)])
    rho_cp = np.asarray(materials.rho_cp, dtype=np.float64)
    kg = np.bincount(ids, minlength=n) * density * cell_volume_m3
    j = np.bincount(ids, weights=temps, minlength=n) * rho_cp * cell_volume_m3
    new_pool = DebrisPool(
        tuple(float(a + b) for a, b in zip(pool.kg, kg, strict=True)),
        tuple(float(a + b) for a, b in zip(pool.j, j, strict=True)),
    )
    air = materials.by_id[AIR_ID]
    new_fill = AirFill(
        fill.kg + float(ids.size * air.density_kg_m3 * cell_volume_m3),
        fill.j + float(temps.sum() * rho_cp[AIR_ID] * cell_volume_m3),
    )
    return new_pool, new_fill
