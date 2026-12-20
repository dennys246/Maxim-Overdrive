"""The world as material cells: a structure of arrays, one value per cell.

Every cell holds one value of each cell field the registry declares (``simcore.core.fields``): a material id, an
integrity in [0, 1], a temperature in °C and the id of the region that owns it (0 for none). Physics fields (heat
today; sound, light and gas later) and damage write these arrays in place, inside the write window
(``CellStore.writing``), and nowhere else: at rest every array is read-only, and nothing can make it writable again
(boundaries §4.1). Observers read published frames (``simcore.core.frames``), never the grid.

Cell ``(i, j, k)`` covers ``[i*dx, (i+1)*dx) x [j*dx, (j+1)*dx) x [k*dx, (k+1)*dx)`` in metres; z is up.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field
from functools import cached_property
from types import MappingProxyType
from typing import NoReturn, Protocol

import numpy as np
import numpy.typing as npt

from simcore.core import fields as registry
from simcore.core.checks import MAXIM_TARGET_ALIASES, entity_key, finite_real, shown
from simcore.core.debris import Debris, booked, checked, nothing_destroyed
from simcore.core.geometry import Field, GridGeometry, Mask, whole_micrometres
from simcore.core.materials import AIR_ID, MaterialTable
from simcore.core.readonly import frozen
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Text
from simcore.core.window import WindowOwner
from simcore.core.writers import Gate, WindowClosed, WriterToken

# The one rule for a region's name, whoever names it (a scene file, an imagined object, code): printable, bounded,
# and never a name Maxim resolves to the agent itself (step 3b(b) delta review, D-S1, D-S2).
REGION_NAME = Text(reserved=tuple(MAXIM_TARGET_ALIASES))

# Topology's fields: never handed out writable, so they change only through its edits, which count its batches.
_EDITED_ONLY = frozenset({"material", "original_material", "region_id"})
_TABLES = frozenset({"regions", "debris_pool", "air_fill"})  # Topology's non-cell fields
MAX_REGION_ID = 2**16 - 1  # region_id is u16 (sim_core.md §7); id 0 is unowned. judge refuses before Topology would


# A region's authored extent in metres, (min corner, max corner). It is kept beside the region's cells because the
# cells depend on the grid spacing and the authored bounds don't, so anything that asks "is this point on the region?"
# gets the same answer at every spacing.
Bounds = tuple[tuple[float, float, float], tuple[float, float, float]]
Point = tuple[float, float, float]


@dataclass(frozen=True)
class Footprint:
    """A region's authored shape in metres: its bounding box and its volume-weighted centroid."""

    bounds_m: Bounds
    centroid_m: Point


@dataclass(frozen=True)
class RegionEntry:
    """A row of the region table (sim_core.md §7): the region's id in ``region_id``, its authored footprint, and
    whether it was solid when named. Ids are given in naming order from 1 and never reused (no region is removed)."""

    id: int
    footprint: Footprint
    solid: bool  # made of a solid material when named; air regions (rooms, doorways) never own a strike point


@dataclass(frozen=True)
class Region(RegionEntry):
    """A named part of the world. ``cells`` move with the grid spacing (and lose cells to later paints);
    ``footprint``, the authored shape, doesn't, so "where is it" and "is this point on it" get the same answer at
    every spacing. The cells are the region's ``region_id`` cells (world_v2.md §2.4's one accessor), found once, when
    first read, from ``ids``: a read-only array (the store's owner at rest, its frozen view in a window), so a region
    is a snapshot of the moment it was taken and no holder can write the ids through it."""

    ids: npt.NDArray[np.generic] = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        if self.ids.flags.writeable:
            raise ValueError("a region reads a read-only region_id (boundaries §5.1)")

    @cached_property
    def cells(self) -> Mask:
        # Frozen means deep (boundaries §5.1): a read-only mask, so no holder can repaint the region through it.
        return frozen(self.ids == self.id)


class CellState(Protocol):
    """What a reduction over a region reads: a grid at rest, or a published frame (``simcore.core.frames``)."""

    @property
    def material(self) -> npt.NDArray[np.uint8]: ...

    @property
    def original_material(self) -> npt.NDArray[np.uint8]: ...

    @property
    def integrity(self) -> npt.NDArray[np.float32]: ...

    @property
    def regions(self) -> Mapping[str, Region]: ...


# What a cell window's rollback restores: the channels, the region table, the versions, the topology version and the
# debris pool with its air fill (frozen values, restored by reference).
_Saved = tuple[dict[str, npt.NDArray[np.generic]], dict[str, RegionEntry], dict[str, int], int, Debris]


def _checked_channels(channels: Mapping[str, npt.NDArray[np.generic]]) -> dict[str, npt.NDArray[np.generic]]:
    """One read-only array per registry cell field, each of its declared dtype and all of one 3-D shape, in registry
    order; anything else is a programming error, refused before any array is adopted."""
    specs = registry.cell_fields()
    names = [f.name for f in specs]
    if sorted(channels) != sorted(names):
        raise ValueError(f"the cells need exactly the registry's cell fields {names}, got {sorted(channels)}")
    shapes = {channels[n].shape for n in names}
    if len(shapes) != 1 or len(next(iter(shapes))) != 3:
        raise ValueError(f"every cell field needs one 3-D shape, got {sorted(shapes)}")
    for spec in specs:
        if channels[spec.name].dtype != spec.dtype:  # a numpy dtype equals its name
            raise ValueError(f"{spec.name} is {spec.dtype} in the registry, got {channels[spec.name].dtype}")
    return {n: frozen(channels[n]) for n in names}


class CellStore(WindowOwner[_Saved]):
    """The cells' owner: which arrays exist, and the one window in which they may be written (boundaries §4.1).

    At rest every channel and the region table are read-only. A window (``writing``, whose lifecycle is
    `simcore.core.window`'s) holds fresh writable copies as the channels while it is open, and at exit swaps in
    read-only copies of them as the new owners, so a write through a handle kept past the window lands in memory the
    world no longer reads. A region's cells are its ``region_id`` cells, so painting one moves its cells with the rest.

    Inside the window the gate (`simcore.core.writers.Gate`) decides access. A writable array goes only to a declared
    writer, and never for `material` or `original_material`, which change only through Topology's edits; anyone else
    gets a view that can't be made writable. A narrowed block's writable arrays are revoked when it ends: the store
    keeps a copy and drops the array it handed out, so a handle kept past its block writes nowhere the world reads.
    """

    def __init__(
        self,
        channels: Mapping[str, npt.NDArray[np.generic]],
        *,
        regions: Mapping[str, RegionEntry] | None = None,
        topology_version: int = 0,
        debris: Debris,
    ) -> None:
        """Cells holding ``channels``, one array per registry cell field (a new grid's, or a checkpoint's), with the
        region table ``regions``, the topology version they were left at and the debris pool with its air fill."""
        WindowOwner.__init__(self)
        self._gate = Gate()
        self._topology_version, self._debris = topology_version, debris
        self._edited = False  # Topology's open block has painted, named or destroyed something
        self._handed: set[str] = set()  # fields handed out writable in the open narrowed block
        self._views: dict[str, npt.NDArray[np.generic]] = {}  # in the window: each field's frozen read-only copy
        self._channels = _checked_channels(channels)
        self._regions: dict[str, RegionEntry] = dict(regions or {})  # in naming order, so ids rise along it
        # The region table's Region objects, kept while what they read stands, so frames share their masks (§7).
        self._region_cache: tuple[object, Mapping[str, Region]] | None = None
        # How many times each field may have changed: a cache keyed on a law's bound_reads reads these (sim_core.md
        # §7). Bumped for each block or window a field was handed writable in, and for each edit that changed it.
        self._versions: dict[str, int] = dict.fromkeys(self._channels, 0)
        self._handed_open: set[str] = set()  # handed writable outside a narrowed block (construction's window)
        self._rollbacks = 0  # never restored: a version from a rolled-back window can't be reached again
        self._copied = 0  # field values copied, a work counter (sim_core.md §10); never restored
        self._adopted = False  # a simulation owns these cells: the one owner of their time (sim_core.md §2)

    def adopt(self) -> None:
        """Hands the cells to their one simulation, the one owner of their time (sim_core.md §2). A second adoption
        raises, so no second simulation, over this grid in any world, can publish it as frame 0 or step it."""
        if self._adopted:
            raise ValueError("these cells already have their simulation (sim_core.md §2)")
        self._adopted = True

    def __copy__(self) -> NoReturn:
        """Refused: a copy would share the versions, the gate and the window with these cells, so a second simulation
        over it would move the first one's cache keys and counters (PR 4a delta 4, D4-N3)."""
        raise TypeError("cells are not copied: build a new grid from its scene (sim_core.md §2)")

    def __deepcopy__(self, memo: dict[int, object]) -> NoReturn:
        """Refused, so copying cells has one deliberate answer, a new grid from its scene; without it a deep copy fails
        only by accident, on the material table's mappingproxy (PR 4a deltas 4, 6 and 7)."""
        raise TypeError("cells are not copied: build a new grid from its scene (sim_core.md §2)")

    def _channel(self, name: str) -> npt.NDArray[np.generic]:
        """The field's array: writable inside the window only for a writer the registry declares for it, and for
        anyone else a frozen copy, whose memory is immutable bytes that reach no writable array, so an undeclared write
        raises and the copy can't be unlocked (sim_core.md §5.1). The copy is made once per change of the field: a
        writer's revocation and Topology's edits drop it. A narrowed block reads only what its writer declares."""
        arr = self._channels[name]
        if self._open or self._gate.narrowed:
            self._gate.require_read(name)  # a narrowed reader reads only what it declares, in a window or at rest
        if not self._open:
            return arr  # frozen: nothing can make it writable (readonly.frozen)
        if name not in _EDITED_ONLY and self._gate.may_write(name):
            (self._handed if self._gate.narrowed else self._handed_open).add(name)
            return arr
        return self._frozen(name)

    def _frozen(self, name: str) -> npt.NDArray[np.generic]:
        """The field read-only: at rest its owner; in a window a frozen copy, made once per change of the field."""
        if not self._open:
            return self._channels[name]
        view = self._views.get(name)
        if view is None:
            view = self._views[name] = self._counted(frozen(self._channels[name]))
        return view

    @property
    def cells_copied(self) -> int:
        """How many field values the windows have copied so far: at open, at commit, for read-only views and for
        revoked writable arrays (sim_core.md §10). A tick's count is the change over it."""
        return self._copied

    def _counted(self, arr: npt.NDArray[np.generic]) -> npt.NDArray[np.generic]:
        self._copied += arr.size
        return arr

    def field(self, name: str) -> npt.NDArray[np.generic]:
        """The cell field ``name``, under the same rules as its named property: a reader that takes every registry
        field by name (a frame, the snapshot, the digest) reads it here."""
        return self._channel(name)

    def field_version(self, name: str) -> tuple[int, int]:
        """A key that moves whenever ``name``'s values may have changed (it may move when they didn't): the grid's
        rollbacks, which never go back, and a count a rollback restores. So no key a rolled-back window reached is
        ever reached again, and a cache keyed on these, whoever owns it, can't serve a state it wasn't built from."""
        if name in _TABLES:  # they move only in Topology's batches, which bump the topology version
            return self._rollbacks, self._topology_version
        return self._rollbacks, self._versions[name]

    @property
    def topology_version(self) -> int:
        """How many of Topology's batches have changed the cells or the region table (sim_core.md §5.1, §7)."""
        return self._topology_version

    @contextmanager
    def reading(self, *, reads: tuple[str, ...]) -> Iterator[None]:
        """Narrow to a reader that writes nothing and reads only ``reads``, in a window or at rest: a law's bound,
        prepare and cache warm-up read what the law declares and nothing else (sim_core.md §5)."""
        with self._gate.narrow(None, reads):  # no writer: nothing is handed out writable, so nothing to revoke
            yield

    @contextmanager
    def as_writer(self, writer: WriterToken | None, *, reads: tuple[str, ...] | None = None) -> Iterator[None]:
        """Narrow the open window to ``writer``'s token for the block (``simcore.core.writers``): the orchestrator
        around each law's step, and Topology around each batch. A batch that changed anything bumps
        ``topology_version`` once, even if it then raised: its edits are in the window's cells until the window rolls
        back, which restores the version too. The block's writable arrays are revoked at its end."""
        self._require_window("a narrowed writer")
        with self._gate.narrow(writer, reads):
            self._edited = False
            try:
                yield
            finally:
                self._topology_version += self._edited
                self._edited = False
                for name in self._handed:
                    self._channels[name] = self._counted(self._channels[name].copy())
                    self._views.pop(name, None)
                    self._versions[name] += 1
                self._handed.clear()

    def _require_window(self, what: str) -> None:
        if not self._open:
            raise WindowClosed(f"{what} changes only inside the write window (boundaries §4.1)")

    @property
    def material(self) -> npt.NDArray[np.uint8]:
        return self._channel("material")  # type: ignore[return-value]

    @property
    def original_material(self) -> npt.NDArray[np.uint8]:
        return self._channel("original_material")  # type: ignore[return-value]

    @property
    def integrity(self) -> npt.NDArray[np.float32]:
        return self._channel("integrity")  # type: ignore[return-value]

    @property
    def temperature(self) -> Field:
        return self._channel("temperature")  # type: ignore[return-value]

    @property
    def regions(self) -> Mapping[str, Region]:
        """The region table, in naming order. A region's cells are read when first asked for: inside a window that
        is the cells as they then are, so read them after the edits that concern them."""
        if self._open or self._gate.narrowed:
            self._gate.require_read("regions")
        # Rows are only ever added, and an edit of region_id moves its version, so this key moves whenever a Region
        # would read differently; a rollback moves field_version too.
        key = (self.field_version("region_id"), self._topology_version, len(self._regions))
        if self._region_cache is None or self._region_cache[0] != key:
            ids = self._frozen("region_id")
            table = MappingProxyType({n: Region(e.id, e.footprint, e.solid, ids) for n, e in self._regions.items()})
            self._region_cache = (key, table)
        return self._region_cache[1]

    # -- the window (its lifecycle is WindowOwner's) --------------------------------------------------------------

    def _open_window(self, writer: WriterToken | None) -> _Saved:
        self._gate.open(writer)
        saved = (self._channels, self._regions, dict(self._versions), self._topology_version, self._debris)
        self._channels = {name: self._counted(arr.copy()) for name, arr in self._channels.items()}
        self._regions = dict(self._regions)
        self._views.clear()
        return saved

    def _prepare_commit(self) -> Callable[[], None]:
        channels = {name: self._counted(frozen(arr)) for name, arr in self._channels.items()}
        table = self._regions

        def install() -> None:
            self._channels, self._regions = channels, table
            for name in self._handed_open:
                self._versions[name] += 1

        return install

    def _roll_back(self, saved: _Saved) -> None:
        self._channels, self._regions, self._versions, self._topology_version, self._debris = saved
        self._rollbacks += 1

    def _close_window(self) -> None:
        self._views, self._handed_open = {}, set()
        self._gate.close()


class MaterialGrid(GridGeometry, CellStore):
    """Cells of one material table over a box in metres: painting, named regions and destruction."""

    def __init__(
        self,
        dx: float,
        shape: tuple[int, int, int],
        materials: MaterialTable,
        *,
        channels: Mapping[str, npt.NDArray[np.generic]],
        regions: Mapping[str, RegionEntry] | None = None,
        topology_version: int = 0,
        debris: Debris,
        authored: bool = False,
    ) -> None:
        """Cells over ``shape``. ``authored`` says they are a new world's, built by `empty` for construction to paint:
        only such cells may start a simulation at tick 0; a state from later in a run is restored (sim_core.md §2)."""
        GridGeometry.__init__(self, dx, shape)
        debris = checked(debris, materials)  # required, so a restore can't forget it and start an empty pool
        CellStore.__init__(self, channels, regions=regions, topology_version=topology_version, debris=debris)
        if any(arr.shape != self.shape for arr in channels.values()):
            raise ValueError(f"the cells' arrays must be {self.shape}")
        self._materials, self._authored = materials, authored

    @property
    def authored(self) -> bool:
        """Whether these are a new world's cells (`empty`'s), which `Simulation(world)` takes at tick 0."""
        return self._authored

    @property
    def materials(self) -> MaterialTable:
        return self._materials

    @property
    def debris(self) -> Debris:
        """The debris pool and its air fill (world_model §2, O249): frozen values, read like the region table."""
        if self._open or self._gate.narrowed:
            self._gate.require_read("debris_pool")
            self._gate.require_read("air_fill")
        return self._debris

    @classmethod
    def empty(
        cls,
        extent_m: tuple[float, float, float],
        materials: MaterialTable,
        *,
        dx_m: float,
        ambient_c: float = 20.0,
    ) -> MaterialGrid:
        """An all-air grid over ``extent_m`` in cells of edge ``dx_m``, the simulation's truth resolution (D20)."""
        dx = finite_real(dx_m, "dx_m")
        if not dx > 0:  # the check RigProfile made on cell_size_m before resolution left the rig
            raise Refused(f"dx_m must be positive, got {dx_m}", code=RefusalCode.OUT_OF_RANGE, field="dx_m")
        # Grid alignment is checked in integers (world_model F13): 0.6 / 0.2 is 2.9999999999999996 in floats, so a
        # float test needs a tolerance that some extent always falls across. Whole micrometres have no such edge.
        dx_um = whole_micrometres(dx, "dx_m")
        cells = []
        for e in extent_m:
            n, rest = divmod(whole_micrometres(e, "extent_m"), dx_um)
            if rest or n < 1:
                raise Refused(
                    f"extent {e} m is not a whole number of {dx} m cells; author tile extents as multiples of the "
                    "coarsest grid's cell size so every grid spacing covers the same space",
                    code=RefusalCode.OUT_OF_RANGE,
                    field="extent_m",
                )
            cells.append(n)
        shape = (cells[0], cells[1], cells[2])
        specs = registry.cell_fields()
        # Each field at its registry default, but temperature at the ambient the scene asks for (construction's).
        values = {f.name: ambient_c if f.name == "temperature" else f.default for f in specs}
        channels = {f.name: np.full(shape, values[f.name], dtype=f.dtype) for f in specs}
        return cls(dx, shape, materials, channels=channels, debris=nothing_destroyed(materials), authored=True)

    # -- writing (inside the window) ----------------------------------------

    def paint(
        self, mask: Mask, material_name: str, region: str | None = None, *, footprint: Footprint | None = None
    ) -> None:
        """Fill the cells in ``mask`` with a material at full integrity; optionally name them as a region.

        A named region needs its ``footprint``, its authored shape in metres (see ``Region``).
        """
        if region is not None and any(entity_key(r) == entity_key(region) for r in self._regions):
            raise Refused(f"region {shown(region)} already exists", code=RefusalCode.NAME_TAKEN)
        if region is not None and footprint is None:
            raise Refused(
                f"region {shown(region)} needs its authored footprint in metres", code=RefusalCode.MISSING_FIELD
            )
        self._require_edit("a paint", "material", "original_material", "integrity", "region_id", "regions")
        mid = self.materials[material_name].id
        if region is None:  # a later paint takes its cells from any earlier region
            owner = 0
        else:
            assert footprint is not None
            owner = self._new_region(region, footprint, solid=mid != AIR_ID)
        values = (("material", mid), ("original_material", mid), ("integrity", float(mid != AIR_ID)))
        if self._set_cells(mask, (*values, ("region_id", owner))) or region is not None:
            self._edited = True

    def name_region(self, region: str, mask: Mask, footprint: Footprint, *, solid: bool) -> None:
        """Name the cells in ``mask`` as a region with its footprint, without changing what they are made of.

        Names must differ under Maxim's name normalisation (``entity_key``), because Maxim resolves an NPC's
        "crate" to whichever entity normalises to it: two regions "Crate" and "crate" would let a call aimed at one
        burn the other.
        """
        self._require_edit("a region", "region_id", "regions")
        self._set_cells(
            np.asarray(mask, dtype=np.bool_), (("region_id", self._new_region(region, footprint, solid=solid)),)
        )
        self._edited = True  # a new name changes the table even when it takes no cell

    def _new_region(self, region: str, footprint: Footprint, *, solid: bool) -> int:
        """A new row of the region table for ``region``, or a Refused: its name broken or taken under Maxim's name
        normalisation, or no id left. Ids are given in naming order from 1 (sim_core.md §7)."""
        REGION_NAME.convert(region, "a region's name")
        clash = next((r for r in self._regions if entity_key(r) == entity_key(region)), None)
        if clash is not None:
            message = f"region {shown(region)} already exists" + ("" if clash == region else f" (as {shown(clash)})")
            raise Refused(message, code=RefusalCode.NAME_TAKEN)
        rid = len(self._regions) + 1  # no region is ever removed, so the count is the highest id
        if rid > MAX_REGION_ID:
            raise Refused(f"a world holds at most {MAX_REGION_ID} regions", code=RefusalCode.OUT_OF_RANGE)
        self._regions[region] = RegionEntry(rid, footprint, solid)
        return rid

    def destroy(self, mask: Mask) -> int:
        """Turn solid cells in ``mask`` to air, booking their mass and heat to the debris pool and the air that fills
        them to its air fill (world_model §2, O249). Returns how many cells were destroyed. Topology's (§5.1)."""
        self._require_edit("a destruction", "material", "integrity", "debris_pool", "air_fill")
        material = self._channels["material"]
        hit = mask & (material != AIR_ID)
        n = int(hit.sum())
        if n:
            cells = (material[hit], self._channels["temperature"][hit])  # read before the cells become air
            self._debris = booked(self._debris, cells, materials=self._materials, cell_volume_m3=self.cell_volume_m3)
            self._set_cells(hit, (("material", AIR_ID), ("integrity", 0.0)))
            self._edited = True
        return n

    def _set_cells(self, mask: Mask, values: tuple[tuple[str, float], ...]) -> bool:
        """Set each field's cells in ``mask`` to its value, in place, and drop the fields' read-only copies. Returns
        whether any value changed: a batch moves ``topology_version`` only if it changed a value (sim_core.md §5.1)."""
        changed = False
        for name, value in values:
            differs = bool((self._channels[name][mask] != value).any())
            self._channels[name][mask] = value  # in place, through the owner's dict: the writer scan sees it
            self._views.pop(name, None)
            self._versions[name] += differs
            changed = changed or differs
        return changed

    def _require_edit(self, what: str, *fields: str) -> None:
        self._require_window(what)
        self._gate.require_editor(what)
        for name in fields:
            self._gate.require_writer(name)

    # -- reading ------------------------------------------------------------

    @property
    def solid(self) -> Mask:
        solid: Mask = self.material != AIR_ID
        return solid

    def volume_m3(self, mask: Mask | None = None) -> float:
        m = self.solid if mask is None else (mask & self.solid)
        return float(m.sum()) * self.cell_volume_m3
