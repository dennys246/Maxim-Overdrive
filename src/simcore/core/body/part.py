"""The `Frame`'s bodies part (`tile_and_client.md` §2.2, §4; `bodies.md` §7.1): the actor, pilots, items and appearance
tables of one tick, column-major with integer keys and no strings, and that tick's events.

Each table is a mapping from column name to a read-only array, rows in ascending key. ``held`` is derived here from
the item table, its one record (§5.2); a held item's ``pos_mm`` is its holder's. The needs table has a row per body
and sent store (one with a wire scale), by ``actor_id`` then store: the store's 1-based place in the registry's store
list (`NeedRegistry.stores`, which `welcome` lists) and its value at its wire scale, rounded half to even. The
wire's `bodies` message (5b PR 4) encodes these tables; nothing here knows the wire.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType

import numpy as np
import numpy.typing as npt

from simcore.core.body.needs.registry import NeedRegistry, field_name
from simcore.core.body.store import Points
from simcore.core.body.world import BodyState, Event

Table = Mapping[str, npt.NDArray[np.generic]]

# Each table's columns: dtype and components (tile §2.2; bodies.md §7.1), in its declared order.
ACTORS = (
    ("actor_id", "u4", 1), ("archetype", "u1", 1), ("pos_mm", "i4", 3), ("facing", "i2", 2), ("gaze", "i2", 2),
    ("posture", "u1", 1), ("motion", "u1", 1), ("path_state", "u1", 1), ("path_version", "u2", 1),
    ("held", "u4", 1), ("appearance_version", "u2", 1),
)  # fmt: skip
PILOTS = (
    ("actor_id", "u4", 1), ("seq", "u4", 1), ("region_id", "u2", 1), ("object_id", "u4", 1), ("centre_mm", "i4", 3),
    ("end_tick", "u4", 1),
)  # fmt: skip
ITEMS = (("item_id", "u4", 1), ("item", "u1", 1), ("pos_mm", "i4", 3), ("holder", "u4", 1), ("charge", "i4", 1))
APPEARANCE = (("actor_id", "u4", 1), ("skin_lab", "i2", 3), ("clothing_lab", "i2", 3))
NEEDS = (("actor_id", "u4", 1), ("store", "u2", 1), ("value", "i4", 1))


def table(columns: Sequence[tuple[str, str, int]], rows: Sequence[tuple[object, ...]]) -> Table:
    """A column-major table of ``rows``: one read-only array per column, ``(n,)`` or ``(n, components)``."""
    out: dict[str, npt.NDArray[np.generic]] = {}
    for index, (name, dtype, width) in enumerate(columns):
        shape = (len(rows),) if width == 1 else (len(rows), width)
        array = np.array([r[index] for r in rows], dtype=np.dtype(dtype).newbyteorder("<")).reshape(shape)
        array.flags.writeable = False
        out[name] = array
    return MappingProxyType(out)


def _empty() -> Table:
    return table(NEEDS, ())


@dataclass(frozen=True)
class BodiesPart:
    """One tick's bodies part. A world with no bodies, items or pilots has empty tables."""

    actors: Table = field(default_factory=lambda: table(ACTORS, ()))
    pilots: Table = field(default_factory=lambda: table(PILOTS, ()))
    items: Table = field(default_factory=lambda: table(ITEMS, ()))
    appearance: Table = field(default_factory=lambda: table(APPEARANCE, ()))
    needs: Table = field(default_factory=_empty)
    events: tuple[Event, ...] = ()

    @classmethod
    def of(cls, state: BodyState, events: Sequence[Event]) -> BodiesPart:
        bodies, items, pilots = state.bodies, state.items, state.pilots
        held = {i.holder: i.item_id for i in items.rows.values() if i.holder}
        where = {b.actor_id: b.pos_mm for b in bodies.rows.values()}
        actors = [
            (b.actor_id, b.archetype, b.pos_mm, b.facing, b.gaze, b.posture, b.motion, b.path_state, b.path_version,
             held.get(b.actor_id, 0), b.appearance_version)
            for b in bodies.rows.values()
        ]  # fmt: skip
        live = [
            (p.actor_id, p.seq, p.region_id, p.object_id, p.centre_mm, p.end_tick) for p in pilots.live.values()
        ]  # fmt: skip
        things = [
            (i.item_id, i.type_number, where[i.holder] if i.holder else i.pos_mm, i.holder, i.charge)
            for i in items.rows.values()
        ]
        looks = [(b.actor_id, b.skin_lab, b.clothing_lab) for b in bodies.rows.values()]
        return cls(
            table(ACTORS, actors), table(PILOTS, live), table(ITEMS, things), table(APPEARANCE, looks),
            table(NEEDS, _needs(state.needs, state.points)),
            tuple(events),
        )  # fmt: skip


def _needs(registry: NeedRegistry, points: Points) -> list[tuple[object, ...]]:
    """Each body's sent stores, by ``actor_id`` then store (bodies.md §7.1). A sent store holds one value
    (`simcore.core.body.needs.registry` refuses a wire scale on a store over a site set)."""
    sent = [
        (place, field_name(n, s), registry.store(n, s).wire_scale)
        for place, (n, s) in enumerate(registry.stores(), start=1)
    ]
    return [
        (actor_id, place, int(np.rint(points.read(name, actor_id)[0] * scale[0] / scale[1])))
        for actor_id in points.actors()
        for place, name, scale in sent
        if scale is not None
    ]
