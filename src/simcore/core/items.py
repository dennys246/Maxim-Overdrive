"""The item table (`bodies.md` §5.1, §5.2; `sim_core.md` §2's `Items`): every item instance, the one record of who
holds what, and ``next_item_id``.

It sits outside ``core/body`` and ``body-protected`` so K1's law and fire's may read resting items (`bodies.md` §2).
An item is not a cell: it occupies none, blocks no body and burns nothing (§5.1, ANALOG, a Known gap).

The table changes only inside the tick's window, through a draft (`Items.draft`) that becomes the table once the
window has committed, as the world's sources do: its writers are construction, the applier (a join's held item, grab,
drop and an act's charge) and the motion step (where an item rests) (`boundaries.md` §6.4). Rows run in ascending
``item_id``. ``rested_version`` is the topology version the resting items were last rested at: the motion step
re-rests every resting item when the world's moves past it (§5.2), and it is digested with the table (sim_core §9).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

NONE = 0  # no item, and no holder (bodies.md §2: item_id 0 means none)
UNRESTED = -1  # a rested_version below every topology version: the scene's items rest on the first tick


@dataclass(frozen=True)
class Item:
    """One item instance (bodies.md §5.1): its id, its type's number, its holder's ``actor_id`` (0 when resting), its
    rest point in integer mm (while held, where it was last let go; the frame reports its holder's position), and the
    remainder of its consumable in the type's unit (0 with none)."""

    item_id: int
    type_number: int
    holder: int
    pos_mm: tuple[int, int, int]
    charge: int


class ItemsDraft:
    """The table as the open window's writers change it. Only `Items.draft` makes one."""

    def __init__(self, rows: Mapping[int, Item], next_item_id: int, rested_version: int) -> None:
        self.rows = dict(rows)
        self.next_item_id = next_item_id
        self.rested_version = rested_version

    def add(self, type_number: int, *, holder: int, pos_mm: tuple[int, int, int], charge: int) -> Item:
        """A new item with the next id (never reused, bodies.md §2)."""
        item = Item(self.next_item_id, type_number, holder, pos_mm, charge)
        self.rows[item.item_id] = item
        self.next_item_id += 1
        return item

    def set(self, item: Item, **changes: object) -> Item:
        new = replace(item, **changes)  # type: ignore[arg-type]  # the fields are Item's
        self.rows[item.item_id] = new
        return new

    def held_by(self, actor_id: int) -> Item | None:
        """The item ``actor_id`` holds, or None: the table's ``holder`` is the one record of a hold (§5.2)."""
        return next((i for i in self.rows.values() if i.holder == actor_id), None)


class Items:
    """The item table at rest: read-only rows in ``item_id`` order, ``next_item_id`` and ``rested_version``. A
    ``version`` counts the windows that changed it, the key its digest member is rehashed on (sim_core §9)."""

    def __init__(
        self, rows: Mapping[int, Item] | None = None, *, next_item_id: int = 1, rested_version: int = UNRESTED
    ) -> None:
        self._rows: Mapping[int, Item] = MappingProxyType(dict(sorted((rows or {}).items())))
        self._next, self._rested, self._version = next_item_id, rested_version, 0

    @property
    def rows(self) -> Mapping[int, Item]:
        return self._rows

    @property
    def next_item_id(self) -> int:
        return self._next

    @property
    def rested_version(self) -> int:
        return self._rested

    @property
    def version(self) -> int:
        return self._version

    def held_by(self, actor_id: int) -> Item | None:
        return next((i for i in self._rows.values() if i.holder == actor_id), None)

    def draft(self) -> ItemsDraft:
        """A draft of the table for the open window's writers. It becomes the table only through `commit`, which
        `Simulation` calls after the world's window has committed, so a tick that raises anywhere changes nothing here
        (`World.writing`'s rule for sources)."""
        return ItemsDraft(self._rows, self._next, self._rested)

    def commit(self, draft: ItemsDraft) -> None:
        state = (dict(sorted(draft.rows.items())), draft.next_item_id, draft.rested_version)
        if state != (dict(self._rows), self._next, self._rested):
            self._rows = MappingProxyType(state[0])
            self._next, self._rested = state[1], state[2]
            self._version += 1
