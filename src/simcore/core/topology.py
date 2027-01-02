"""Topology: the one owner of world edits (`docs/design/sim_core.md` §5.1; `world_v2.md` §2.2's choke point).

Construction, `imagine`, the admin material edit and destruction never paint or destroy cells themselves: they make
requests, and `apply` carries out one batch of them holding Topology's token, the only writer the cells accept an edit
from (`simcore.core.writers`). What a batch is, and the order its requests apply in, are §5.1's.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.fields import TOPOLOGY
from simcore.core.fuel import FuelDraft
from simcore.core.fuel_rows import NewObject
from simcore.core.geometry import Mask
from simcore.core.grid import MaterialGrid
from simcore.core.regions import Footprint
from simcore.core.writers import claim

_TOPOLOGY = claim(TOPOLOGY)


@dataclass(frozen=True)
class Destroy:
    """Turn the solid cells in ``mask`` to air."""

    mask: Mask


@dataclass(frozen=True)
class Paint:
    """Fill ``mask`` with ``material`` at full integrity, optionally naming it as region ``region``."""

    mask: Mask
    material: str
    region: str | None = None
    footprint: Footprint | None = None


@dataclass(frozen=True)
class NameRegion:
    """Name the cells in ``mask`` as ``region``, without changing what they are made of."""

    region: str
    mask: Mask
    footprint: Footprint
    solid: bool


@dataclass(frozen=True)
class InsertFuel:
    """Insert one fuel object as a new region ``region`` (fire_solid §1.3, §1.4): admitted against the fuel tables and
    the world limits first, then its region named (no cell: an object owns none) and its rows appended, so a refused
    object names no region and takes no id."""

    region: str
    new: NewObject


Request = Destroy | Paint | NameRegion | InsertFuel


# Each request type's kind, as the field registry names the kinds a law may request (`fields.REQUEST_KINDS`): one
# entry per member of `Request`, so a new request type is refused until it is given a kind (delta round X3).
KINDS: Mapping[type, str] = MappingProxyType(
    {Destroy: "destroy", Paint: "paint", NameRegion: "name_region", InsertFuel: "insert_fuel"}
)


def kind_of(request: Request) -> str:
    """``request``'s kind (`KINDS`). Refuses a type with none, rather than counting it as another kind."""
    kind = KINDS.get(type(request))
    if kind is None:
        raise TypeError(f"{type(request).__name__} is no request type `KINDS` names")
    return kind


def apply(grid: MaterialGrid, requests: Iterable[Request], *, fuel: FuelDraft | None = None) -> int:
    """Carry out one batch of world-edit requests, in the order they come, inside the open window. Returns the cells
    destroyed. The batch is one block of Topology's, so the grid bumps ``topology_version`` once if it changed
    anything. ``requests`` may be a generator: each request is made as it is applied, so a batch never holds every
    request's mask at once (construction's hundreds of full-grid masks). ``fuel`` is the fuel store's draft, the
    tables an `InsertFuel` writes: Topology is their one writer (fire_solid §1.4). Fuel inserts come after every cell
    edit in their batch (§1.4, O216), so an object is judged against the cells as the batch leaves them: a cell edit
    after an insert is refused."""
    destroyed = 0
    inserting = False
    with grid.as_writer(_TOPOLOGY):
        for request in requests:
            if inserting and not isinstance(request, InsertFuel):
                message = f"a {kind_of(request)} request follows a fuel insert: inserts come last in a batch (§1.4)"
                raise TypeError(message)  # a programming error: no input orders a batch
            if isinstance(request, Destroy):
                destroyed += grid.destroy(request.mask)
            elif isinstance(request, Paint):
                grid.paint(request.mask, request.material, region=request.region, footprint=request.footprint)
            elif isinstance(request, NameRegion):
                grid.name_region(request.region, request.mask, request.footprint, solid=request.solid)
            else:
                _insert_fuel(grid, request, fuel)
                inserting = True
    return destroyed


def _insert_fuel(grid: MaterialGrid, request: InsertFuel, fuel: FuelDraft | None) -> None:
    if fuel is None:
        raise TypeError("a fuel insert needs the fuel store's draft: apply(..., fuel=draft)")
    rows = fuel.admit(request.new)
    fuel.append(rows, region_id=grid.name_object(request.region, request.new.placement.footprint), token=_TOPOLOGY)
