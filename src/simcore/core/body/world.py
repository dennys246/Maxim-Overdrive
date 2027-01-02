"""A world's bodies, held things and pilots as `Simulation` holds them (`bodies.md` §2; `sim_core.md` §2): the content
they are made from, the state at rest, and one tick's drafts of it.

`BodyContent` is what joins and items are made from: the archetypes (numbered 1 to n in name order, the actor table's
``archetype``), the item types, the scene's spawns by name and its items. `BodyState` is the state at rest, the
three tables `Bodies`, `Items` and `Pilots`, and the walk grids' cache. `BodyTick` is one tick's drafts of the three,
which the applier's stage 2 and the motion step change inside the tick's window, and which `BodyState.commit` makes the
state once the world's window has committed (`World.writing`'s rule for sources), so a tick that raises changes nothing.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

import numpy as np
import numpy.typing as npt

from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.reservoir import Reservoir
from simcore.core.body.spec import Archetype, Posture
from simcore.core.body.store import Bodies, BodiesDraft, Body, Points, PointsDraft
from simcore.core.checks import shown
from simcore.core.grid import MaterialGrid
from simcore.core.item_types import ItemType, ItemTypes
from simcore.core.items import Item, Items, ItemsDraft
from simcore.core.kindle import Pilot, Pilots, PilotsDraft
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import SceneItem, Spawn
from simcore.core.walk import Cylinder, Solids, WalkGrid, WalkTally

MM = 1000  # micrometres per millimetre


@dataclass(frozen=True)
class BodyContent:
    """What bodies and items are made from: every archetype by name (numbered in name order), every item type, the
    scene's spawns by name and its items, each checked against the others here, so a join can't name content the
    world lacks; and the tissue reservoir every skin point exchanges with, which a world with an archetype needs
    (bodies.md §8.2)."""

    archetypes: Mapping[str, Archetype] = field(default_factory=lambda: MappingProxyType({}))
    item_types: ItemTypes = field(default_factory=lambda: ItemTypes(MappingProxyType({}), MappingProxyType({})))
    spawns: Mapping[str, Spawn] = field(default_factory=lambda: MappingProxyType({}))
    items: tuple[SceneItem, ...] = ()
    reservoir: Reservoir | None = None

    def __post_init__(self) -> None:
        if self.archetypes and self.reservoir is None:
            message = "a world with a body archetype needs the tissue reservoir (data/world/tissue.yaml)"
            raise Refused(message, code=RefusalCode.MISSING_FIELD, field="tissue")
        object.__setattr__(self, "archetypes", MappingProxyType(dict(sorted(self.archetypes.items()))))
        object.__setattr__(self, "spawns", MappingProxyType(dict(self.spawns)))
        object.__setattr__(self, "items", tuple(self.items))
        for spawn in self.spawns.values():
            if spawn.holding is not None:
                self.item_type(spawn.holding, f"spawn {spawn.name}'s holding")
        for item in self.items:
            self.item_type(item.type, "a scene item's type")

    def number_of(self, archetype: str) -> int | None:
        """The archetype's 1-based number in name order, or None when the world has no such archetype."""
        names = list(self.archetypes)
        return names.index(archetype) + 1 if archetype in self.archetypes else None

    def archetype(self, number: int) -> Archetype:
        return list(self.archetypes.values())[number - 1]

    def item_type(self, name: str, what: str) -> ItemType:
        number = self.item_types.numbers.get(name)
        if number is None or number not in self.item_types.types:
            raise Refused(f"{what} {shown(name)} is not an item type of this world", code=RefusalCode.UNKNOWN_KIND)
        return self.item_types.types[number]

    def posture(self, body: Body) -> Posture:
        return list(self.archetype(body.archetype).postures.values())[body.posture - 1]


def solids_of(grid: MaterialGrid) -> Solids:
    """The solid truth cells now, in whole millimetres. Read under a narrowed reader, so it reads the material alone."""
    with grid.reading(reads=("material",)):
        solid: npt.NDArray[np.bool_] = np.array(grid.solid, dtype=np.bool_)
    return Solids.of(solid, round(grid.dx * 1_000_000))


class Navigation:
    """The solid cells and the walk grids at one material version, rebuilt when it moves (bodies.md §2: one walk grid
    per posture height, rebuilt when topology changes it). Caches only: nothing here is state a tick decides."""

    def __init__(self) -> None:
        self._key: object = None
        self._solids: Solids | None = None
        self._grids: dict[tuple[int, Cylinder, int], WalkGrid] = {}
        self.tally = WalkTally()  # planning's work, a meter (walk.WalkTally), never state

    def solids(self, grid: MaterialGrid) -> Solids:
        key = (grid.field_version("material"), grid.topology_version)
        if self._solids is None or key != self._key:
            self._key, self._solids, self._grids = key, solids_of(grid), {}
        return self._solids

    def walk_grid(self, grid: MaterialGrid, *, z: int, cylinder: Cylinder, stride: int) -> WalkGrid:
        """The walk grid at floor height ``z`` for ``cylinder`` walking at ``stride`` (its legs' footfalls)."""
        solids = self.solids(grid)
        key = (z, cylinder, stride)
        found = self._grids.get(key)
        if found is None:
            found = self._grids[key] = WalkGrid.build(solids, z, cylinder, stride=stride, tally=self.tally)
        return found


@dataclass(frozen=True)
class Event:
    """A bodies-part event (tile §4): ``arrived``, ``path_blocked`` or ``pilot_ended``, its actor and the intent that
    caused it (the efference copy, tile §3.1). The new state it announces is in the tables beside it."""

    kind: str
    actor_id: int
    cause: tuple[int, int] | None


@dataclass
class BodyTick:
    """One tick's drafts: what stage 2 and the motion step change inside the window. ``solids`` is read when first
    needed, after the tick's earlier records, so an `imagine` before a move blocks it."""

    tick: int
    tick_us: int
    grid: MaterialGrid
    navigation: Navigation
    content: BodyContent
    bodies: BodiesDraft
    items: ItemsDraft
    pilots: PilotsDraft
    needs: NeedRegistry
    points: PointsDraft
    events: list[Event] = field(default_factory=list)
    binds: bool = False  # whether a join may carry a binding table: the world has a producer (npc_lanes.md §4)

    def solids(self) -> Solids:
        return self.navigation.solids(self.grid)

    def body(self, actor_id: int) -> Body | None:
        return self.bodies.rows.get(actor_id)

    def held(self, actor_id: int) -> Item | None:
        return self.items.held_by(actor_id)


@dataclass(frozen=True)
class BodySnapshot:
    """The body state at rest, as a checkpoint carries it (sim_core.md §9: members 6, 7, 8 and 9's state): frozen
    rows, the counters, the content they were made from, and the need registry its ``body_points`` are held to, so
    a restore steps the run's needs and no caller can hand it others."""

    content: BodyContent
    bodies: Mapping[int, Body]
    last_actor_id: int
    items: Mapping[int, Item]
    next_item_id: int
    rested_version: int
    pilots: Mapping[int, Pilot]
    ready: Mapping[int, int]
    points: Mapping[str, Mapping[int, npt.NDArray[np.float64]]]
    needs: NeedRegistry


class BodyState:
    """The bodies, items and pilots at rest, and the walk grids' cache. A tick changes them only through `start`'s
    drafts and `commit`."""

    def __init__(
        self,
        content: BodyContent,
        *,
        needs: NeedRegistry,
        bodies: Bodies | None = None,
        items: Items | None = None,
        pilots: Pilots | None = None,
        points: Points | None = None,
    ) -> None:
        self.content, self.needs = content, needs
        self.bodies = bodies if bodies is not None else Bodies()
        self.items = items if items is not None else _scene_items(content)
        self.pilots = pilots if pilots is not None else Pilots()
        self.points = points if points is not None else Points({f.name: {} for f in needs.fields})
        self.navigation = Navigation()
        self._writers = {f.name: f.writers for f in needs.fields}

    def start(self, tick: int, *, tick_us: int, grid: MaterialGrid, binds: bool) -> BodyTick:
        drafts = self.bodies.draft(), self.items.draft(), self.pilots.draft()
        points = self.points.draft(self._writers, bodies=drafts[0])
        return BodyTick(tick, tick_us, grid, self.navigation, self.content, *drafts, self.needs, points, binds=binds)

    def commit(self, t: BodyTick) -> None:
        self.bodies.commit(t.bodies)
        self.items.commit(t.items)
        self.pilots.commit(t.pilots)
        self.points.commit(t.points)

    def busy(self, tick: int, topology_version: int) -> bool:
        """Whether ``tick`` must run for the bodies even with no record: a body moves, a pilot ends, or an item or a
        body must rest (bodies.md §5.2; O224 R10; tile §4's publication rule)."""
        moving = any(b.motion for b in self.bodies.rows.values())
        resting = bool(self.bodies.rows) or any(i.holder == 0 for i in self.items.rows.values())
        return moving or self.pilots.due(tick) or (resting and self.items.rested_version != topology_version)

    def snapshot(self) -> BodySnapshot:
        b, i, p = self.bodies, self.items, self.pilots
        return BodySnapshot(
            self.content, b.rows, b.last_actor_id, i.rows, i.next_item_id, i.rested_version, p.live, p.ready,
            self.points.values, self.needs,
        )  # fmt: skip

    @classmethod
    def restored(cls, snap: BodySnapshot) -> BodyState:
        """The state a checkpoint carries, its ``body_points`` held to its need registry's fields (sim_core.md §6)."""
        if list(snap.points) != [f.name for f in snap.needs.fields]:
            raise ValueError("the checkpoint's body_points fields are not its need registry's (sim_core.md §6)")
        return cls(
            snap.content,
            needs=snap.needs,
            bodies=Bodies(snap.bodies, last_actor_id=snap.last_actor_id),
            items=Items(snap.items, next_item_id=snap.next_item_id, rested_version=snap.rested_version),
            pilots=Pilots(snap.pilots, snap.ready),
            points=Points(snap.points),
        )


def _scene_items(content: BodyContent) -> Items:
    """The scene's items, numbered from 1 in the scene's order, resting from the first tick (bodies.md §2)."""
    draft = Items().draft()
    for item in content.items:
        kind = content.item_type(item.type, "a scene item's type")
        charge = kind.consumable.capacity if kind.consumable is not None else 0
        draft.add(kind.number, holder=0, pos_mm=item.at_mm, charge=charge)
    items = Items()
    items.commit(draft)
    return Items(items.rows, next_item_id=items.next_item_id)
