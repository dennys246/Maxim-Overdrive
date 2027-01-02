"""The fuel store (fire_solid §1.1 to §1.4): every fuel object, its segments and its nodes, as keyed column tables.

Three tables, each a mapping of column name to a read-only numpy array, rows sorted by key: ``objects`` by
``object_id``, ``segments`` by (``object_id``, ``seg``), ``nodes`` by (``object_id``, ``seg``, ``part``, ``node``).
``contact`` (§3.2) is derived and arrives with contact (PR (6)). The nodes are kept unpadded, in key order: the padded
layout the solid steps (§1.2) is derived from them, so the stored state, its digest and its rebuild don't depend on
the padding; the padded count is what the world limit judges (``padded_nodes``).

An object enters as a Topology request (§1.4, O216): the batch names its region, then appends its rows, all inside the
tick's one window. The store changes only through its window (`FuelStore.drafting`), whose draft becomes the store once
everything inside it has committed, as the item and body tables do, so a tick that raises inside its window changes
nothing here (a publication that raises after it leaves the tick standing, `Simulation.step`; 4a's round 1, Wire W6).
Ids come from the persisted counter, which only grows, so rows append in key order; a refusal consumes no id.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from typing import cast, final

import numpy as np
import numpy.typing as npt

from simcore.core.fields import TOPOLOGY
from simcore.core.fuel_catalogue import FuelCatalogue
from simcore.core.fuel_geometry import OVERLAP_TOLERANCE_UM, holds_m, solid_of
from simcore.core.fuel_rows import (
    MAX_OBJECT_ID,
    OBJECTS,
    SEGMENTS,
    Columns,
    NewObject,
    Placed,
    Rows,
    build_rows,
    component_order,
    empty_columns,
    frozen_columns,
    node_spec,
    placement_of,
)
from simcore.core.geometry import Point
from simcore.core.overlap import Solid
from simcore.core.overlap_index import OverlapIndex
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.regions import RegionEntry
from simcore.core.window import WindowOwner
from simcore.core.world_limits import WorldLimits
from simcore.core.writers import UndeclaredWriter, WindowClosed, holds


@dataclass(frozen=True)
class _Built:
    """An overlap index and the geometry column it was built from (`Tables.solids`)."""

    geometry: npt.NDArray[np.generic]
    index: OverlapIndex


@dataclass(frozen=True)
class Tables:
    """The three tables and the counter: what the store holds at rest, and what a draft changes. ``area_m2`` is the
    fuel surface, the sum of the segments' areas, kept in insertion order so it is the same float on a rebuild.
    ``solids`` is derived, never stored: each object's shape, in row order, for the overlap test's broad phase. It is
    kept with the geometry column it was built from and rebuilt, when read, for any other: a column is read-only, so
    the same array is the same geometry. Tables made with new objects (a restore, ``dataclasses.replace``) can't
    judge by another table's shapes (review Dd1, Ad6, Wd5), and tables that keep their objects keep it (Fd2)."""

    objects: Columns
    segments: Columns
    nodes: Columns
    next_object_id: int
    area_m2: float = 0.0
    _built: _Built | None = field(default=None, compare=False, repr=False)

    @property
    def solids(self) -> OverlapIndex:
        if self._built is None or self._built.geometry is not self.objects["geometry"]:
            shapes = (_solid(self.objects, i) for i in range(self.objects_count))
            object.__setattr__(self, "_built", _Built(self.objects["geometry"], OverlapIndex(shapes)))
        assert self._built is not None  # set just above; for the type checker
        return self._built.index

    @classmethod
    def empty(cls, components: int) -> Tables:
        """No object, the counter at 1 (ids are given from 1), the nodes' density ``components`` wide."""
        return cls(empty_columns(OBJECTS), empty_columns(SEGMENTS), empty_columns(node_spec(components)), 1)

    @property
    def objects_count(self) -> int:
        return len(self.objects["object_id"])

    @property
    def segments_count(self) -> int:
        return len(self.segments["seg"])

    @property
    def nodes_count(self) -> int:
        return len(self.nodes["node"])

    @property
    def widest_part(self) -> int:
        """The most nodes any part holds: the padded layout's width (§1.2)."""
        return int(self.nodes["node"].max()) + 1 if self.nodes_count else 0

    def padded_nodes(self, *, segments: int, widest: int) -> int:
        """§1.3's padded node count: every part of every segment padded to the widest part."""
        return 2 * segments * widest


def _solid(objects: Columns, i: int) -> Solid:
    """Row ``i``'s object as the overlap test's shape."""
    return solid_of(placement_of(int(objects["kind"][i]), objects["geometry"][i]))


def object_only(tables: Tables, regions: Mapping[str, RegionEntry]) -> frozenset[str]:
    """fire_solid §2 (O215): the object-only regions, each with no cells and an object row in any state, burnt-out
    included. A fuel object's region is named with no cell (`grid.name_object`) and nothing gives it one before
    `subcell_solids.md` S3, so its row alone names it; a gone cell region has no row and stays ``region_gone``."""
    ids = frozenset(int(i) for i in tables.objects["region_id"])
    return frozenset(name for name, entry in regions.items() if entry.id in ids)


def object_shape(tables: Tables, region_id: int) -> Solid | None:
    """The actual shape of region ``region_id``'s fuel object, a slab's box or a rod's cylinder, never its footprint's
    box (O299, its points ruled by the owner); None when no object row names the region. In 6.0b an object holds its
    placed shape in every state: nothing changes its shape before 6.1."""
    rows = np.flatnonzero(tables.objects["region_id"] == region_id)
    return None if rows.size == 0 else _solid(tables.objects, int(rows[0]))


def object_shapes(tables: Tables, regions: Mapping[str, RegionEntry]) -> dict[str, Solid]:
    """Each object-only region (``object_only``'s) by name, with its object's actual shape, from one pass over the rows,
    so no name lacks a shape (delta 5, NIT 1)."""
    first: dict[int, int] = {}
    for i, region_id in enumerate(tables.objects["region_id"]):
        first.setdefault(int(region_id), i)
    return {n: _solid(tables.objects, first[e.id]) for n, e in sorted(regions.items()) if e.id in first}


def object_holds(tables: Tables, region_id: int, point: Point) -> bool | None:
    """Whether region ``region_id``'s fuel object holds ``point``, in metres, its surface included
    (``fuel_geometry.holds_m``); None when no object row names the region."""
    shape = object_shape(tables, region_id)
    return None if shape is None else holds_m(shape, point)


def judge(tables: Tables, rows: Rows, limits: WorldLimits) -> None:
    """Refuse ``rows`` before they are stored when the store with them would pass a world limit (§1.3), or the counter
    is spent (§1.1). Nothing is changed either way; the rows, one object's, bounded by its kind's largest size, are
    already built (review A6)."""
    if tables.next_object_id > MAX_OBJECT_ID:
        message = f"no object id is left: the counter reached {MAX_OBJECT_ID} and is never wrapped (fire_solid §1.1)"
        raise Refused(message, code=RefusalCode.OBJECT_IDS_EXHAUSTED)
    segments = tables.segments_count + len(rows.segments["seg"])
    widest = max(tables.widest_part, rows.widest_part)
    after = (
        (tables.objects_count + 1, limits.max_objects, "objects", RefusalCode.WORLD_LIMIT_OBJECTS),
        (segments, limits.max_segments, "segments", RefusalCode.WORLD_LIMIT_SEGMENTS),
        (tables.padded_nodes(segments=segments, widest=widest), limits.max_padded_nodes, "padded nodes",
         RefusalCode.WORLD_LIMIT_NODES),
        (tables.area_m2 + rows.area_m2, limits.max_surface_m2, "m² of fuel surface", RefusalCode.WORLD_LIMIT_AREA),
    )  # fmt: skip
    for value, most, what, code in after:
        if value > most:
            raise Refused(f"the world would hold {value:g} {what}, past its limit of {most:g}", code=code)


def appended(tables: Tables, rows: Rows) -> Tables:
    """``tables`` with ``rows`` appended (rows only append: ids only grow, so the tables stay sorted), the counter
    moved past the object's id."""

    def joined(old: Columns, new: Columns) -> Columns:
        return frozen_columns({n: np.concatenate([old[n], new[n]]) for n in old})

    objects = joined(tables.objects, rows.objects)
    return Tables(
        objects,
        joined(tables.segments, rows.segments),
        joined(tables.nodes, rows.nodes),
        next_object_id=int(rows.objects["object_id"][0]) + 1,
        area_m2=tables.area_m2 + rows.area_m2,
        _built=_Built(objects["geometry"], tables.solids.with_solid(_solid(rows.objects, 0))),  # one box, no rebuild
    )


class FuelDraft:
    """The store as the open window's one writer, Topology, changes it (its token, `append`). A draft becomes a store's
    tables only as `FuelStore.drafting`'s own, so one built anywhere else changes no store."""

    def __init__(self, tables: Tables, limits: WorldLimits, components: tuple[str, ...]) -> None:
        self._tables, self._limits, self._components = tables, limits, components
        self._closed = False

    def close(self) -> None:
        """Its window has closed, committed or not: an `append` after it would reach no store, so it raises (boundaries
        §4.1's "a write anywhere else raises"; 4a's round 1, A1, C2)."""
        self._closed = True

    @property
    def tables(self) -> Tables:
        """The tables as drafted so far; only `append` changes them (Topology's token)."""
        return self._tables

    @property
    def next_object_id(self) -> int:
        return self.tables.next_object_id

    def refuse_past_objects(self, count: int) -> None:
        """Refuse ``count`` more objects at once when the store could not hold them (§1.3's object limit), before any
        is built: a scene's entries are counted before its construction window opens."""
        total = self.tables.objects_count + count
        if total > self._limits.max_objects:
            message = f"the world would hold {total} objects, past its limit of {self._limits.max_objects}"
            raise Refused(message, code=RefusalCode.WORLD_LIMIT_OBJECTS)

    def admit(self, new: NewObject) -> Rows:
        """``new``'s rows under the next id, judged against the limits and the fuel already placed, with every
        earlier request in the batch counted (§1.4); nothing is appended yet, so its region can be named only once
        it is admitted. Its ``region_id`` is 0 until `append` gives it one."""
        placed = Placed(self.next_object_id, new.recipe, 0, new.placement, new.t_k, new.first_node_m)
        rows = build_rows(placed, self._components, node_base=self.tables.nodes_count)
        judge(self.tables, rows, self._limits)
        self._refuse_overlap(rows)
        return rows

    def append(self, rows: Rows, *, region_id: int, token: object) -> None:
        """Append rows `admit` returned, in the region Topology named for them, by Topology alone: ``token`` is its
        writer's token, the tables' one runtime writer in the field registry. Nothing may come between: rows admitted
        against another state of the tables are refused."""
        if not holds(token, TOPOLOGY):
            raise UndeclaredWriter(f"the fuel tables are written by Topology alone, holding its token, not {token!r}")
        if self._closed:
            raise WindowClosed("this draft's window has closed: an append now would reach no store")
        if int(rows.objects["object_id"][0]) != self.next_object_id:  # any append since has moved the id
            raise TypeError("these rows were admitted against another state of the fuel tables")
        objects = dict(rows.objects) | {"region_id": np.array([region_id], dtype="<u2")}
        self._tables = appended(self._tables, replace(rows, objects=frozen_columns(objects)))

    def _refuse_overlap(self, rows: Rows) -> None:
        """§1.3: a fuel object may not overlap another by more than ``OVERLAP_TOLERANCE_UM``, judged on geometry."""
        new = placement_of(int(rows.objects["kind"][0]), rows.objects["geometry"][0])
        hit = self.tables.solids.first_overlap(solid_of(new), tol_um=OVERLAP_TOLERANCE_UM)
        if hit is not None:
            oid = int(self.tables.objects["object_id"][hit])
            message = f"a {new.kind} here overlaps fuel object {oid} by more than 1 mm (fire_solid §1.3)"
            raise Refused(message, code=RefusalCode.SPACE_TAKEN)


@dataclass(frozen=True)
class FuelSnapshot:
    """A store at rest, as a value: what a checkpoint carries (sim_core §2). Its tables are read-only columns, so it
    shares them with the store it was taken from; a later commit there replaces the store's tables, never these."""

    tables: Tables
    limits: WorldLimits
    components: tuple[str, ...]
    version: int


@final  # a subclass could write the store's state outside its window (4a's delta 3, Architecture N3-A1)
class FuelStore(WindowOwner[None]):
    """The fuel tables at rest and the world limits they are held to. ``version`` counts the windows that changed them,
    the key their digest members are rehashed on (sim_core §9). Its window's lifecycle is `WindowOwner`'s, the grid's
    too (4a's round 1, Architecture A3): one owner at a time, on one thread, as the grid's; nothing checks the thread,
    and the simulation steps on one. `drafting` is the one way in that hands out the draft: the inherited `writing` and
    `holding` open the same window with no draft to write, so they change nothing (4a's delta 1, Concurrency N1)."""

    def __init__(self, tables: Tables, *, limits: WorldLimits, components: tuple[str, ...], version: int = 0) -> None:
        if tables.nodes["density"].shape[1] != len(components):
            raise TypeError(f"the nodes hold {tables.nodes['density'].shape[1]} densities, not {len(components)}")
        WindowOwner.__init__(self)
        self._tables, self._limits, self._components, self._version = tables, limits, components, version
        self._draft: FuelDraft | None = None

    @classmethod
    def of(cls, catalogue: FuelCatalogue) -> FuelStore:
        """A world's empty store, held to its catalogue's world limits, its nodes one density per chemistry component:
        the catalogue is the one holder of both (review A7)."""
        components = component_order(catalogue.chemistry)
        return cls(Tables.empty(len(components)), limits=catalogue.limits, components=components)

    @classmethod
    def restored(cls, snapshot: FuelSnapshot) -> FuelStore:
        """The store ``snapshot`` was taken from, at its version (`Simulation.restore`)."""
        s = snapshot
        return cls(s.tables, limits=s.limits, components=s.components, version=s.version)

    def snapshot(self) -> FuelSnapshot:
        return FuelSnapshot(self._tables, self._limits, self._components, self._version)

    @property
    def tables(self) -> Tables:
        return self._tables

    @property
    def version(self) -> int:
        return self._version

    @property
    def components(self) -> tuple[str, ...]:
        """The nodes' density columns' component names, in chemistry id order."""
        return self._components

    @contextmanager
    def drafting(self) -> Iterator[FuelDraft]:
        """The store's window (fire_solid §1.1): a draft of the tables, which become the store's, the version counting
        one more, only if the body returns and the draft changed; a body that raises changes nothing, and its draft,
        closed with the window, takes no append after it (review Tx1; 4a's round 1, Architecture A1). The world's window
        holds it around the grid's, so it commits only after the cells have (`World.writing`), and construction holds it
        around its own (`world_of_inputs.constructed`)."""
        with self.writing(writer=None):
            yield self._open_draft()

    # -- the window (its lifecycle is WindowOwner's) -------------------------------------------------------------

    def _open_draft(self) -> FuelDraft:
        """The open window's draft: `_open_window` makes one for every window before its body runs."""
        return cast(FuelDraft, self._draft)

    def _open_window(self, writer: object) -> None:
        self._draft = FuelDraft(self._tables, self._limits, self._components)

    def _prepare_commit(self) -> Callable[[], None]:
        tables = self._open_draft().tables
        if tables is self._tables:
            return lambda: None
        version = self._version + 1

        def install() -> None:
            self._tables, self._version = tables, version

        return install

    def _roll_back(self, saved: None) -> None:
        """Nothing to restore: the tables change only at the commit."""

    def _close_window(self) -> None:
        self._open_draft().close()
        self._draft = None
