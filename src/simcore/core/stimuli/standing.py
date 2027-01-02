"""A world's standing lanes (`sem_stimuli.md` §5, `npc_lanes.md`): its row lanes and each joined body's per-NPC lanes,
and every one's digest at a tick's step 4, which the `TickReport` carries by name, in name order.

`Simulation` owns one; this module keeps the lanes' rules out of the tick's orchestration. Which bodies are joined
changes inside a tick's window, so a tick works on a `Standing.draft` of them and `Standing.commit` takes it once the
window has committed: a tick that rolls back leaves the standing set as it was.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.grid import MaterialGrid
from simcore.core.law import Law
from simcore.core.stimuli.lane_names import lane_names
from simcore.core.stimuli.lanes import LaneKey, Row, check_rows, lane_digest, lane_key
from simcore.core.stimuli.npc_lanes import Joined, NpcLanes, Producer, Store, lane_keys, producer_document
from simcore.core.stimuli.wire import BindingTable, Receipt

__all__ = ["LaneKeys", "Standing"]

Digests = tuple[tuple[str, bytes], ...]


class Standing:
    """The rows a world is built with, its producer, and the bodies joined now, by ``actor_id``."""

    def __init__(
        self,
        rows: Sequence[Row],
        producer: Producer | None,
        *,
        joined: Mapping[int, Joined] = MappingProxyType({}),
    ) -> None:
        check_rows(rows)
        producer_document(producer)  # refuses a producer whose identity a log can't name
        self._rows = tuple(sorted(rows, key=lambda row: row.name))  # a lane's place is its name's (§5)
        self._npc = NpcLanes(producer, dict(joined))

    @property
    def producer(self) -> Producer | None:
        return self._npc.producer

    @property
    def joined(self) -> Mapping[int, Joined]:
        return MappingProxyType(self._npc.joined)

    def row_keys(self, laws: Sequence[Law]) -> tuple[LaneKey, ...]:
        """Each row lane's key, in name order (``sem_stimuli.md`` §5): none in a world built with no rows."""
        return tuple(lane_key(row, laws) for row in self._rows)

    def npc_keys(
        self, body_key: str, table: BindingTable | None, laws: Sequence[Law]
    ) -> tuple[tuple[str, str], tuple[str, str]]:  # fmt: skip
        """The two lanes a body joining with ``table`` opens in this world, as its ``join`` carries them (§2)."""
        return lane_keys(body_key, table, self._npc.producer, laws)

    def standing_keys(self, laws: Sequence[Law]) -> tuple[tuple[str, str], ...]:
        """Every joined body's two lanes with their keys, by name (§2)."""
        joined = self._npc.joined.values()
        return tuple(sorted(lane for j in joined for lane in self.npc_keys(j.body_key, j.table, laws)))

    def draft(self) -> dict[int, Joined]:
        """The joined bodies as a tick's window changes them: a copy, so a rolled-back tick changes nothing."""
        return dict(self._npc.joined)

    def digests(
        self,
        grid: MaterialGrid,
        store: Store,
        *,
        joined: Mapping[int, Joined],
        present: frozenset[int],
        receipts: Mapping[int, Sequence[Receipt]] = MappingProxyType({}),
    ) -> Digests:
        """Every standing lane's digest of the state now, in name order: each row lane reading only what it declares,
        and each per-NPC lane of ``joined``, whose bodies in ``present`` still have values (§3)."""
        found = []
        for row in self._rows:
            with grid.reading(reads=row.reads):
                found.append((row.name, lane_digest(row, row.values(grid))))
        npc = NpcLanes(self._npc.producer, dict(joined))
        with grid.reading(reads=()):  # a producer reads body points, never a cell (sem_stimuli.md §3)
            found.extend(npc.digests(store, receipts, present))
        return tuple(sorted(found))

    def commit(self, joined: Mapping[int, Joined], left: frozenset[int]) -> None:
        """Take the window's joined bodies, less those that left this tick, whose lanes stood through it (§2)."""
        self._npc.joined = {a: j for a, j in sorted(joined.items()) if a not in left}


@dataclass(frozen=True)
class LaneKeys:
    """A world's lane keys as a log names them, read from its `Standing` under its laws: what a header lists, what a
    joining body's `join` carries, and what a restored segment's header lists of the bodies standing in it."""

    _standing: Standing  # held, never handed out: the view's readers can't change the standing set (Architecture A-1)
    _laws: tuple[Law, ...]

    @property
    def rows(self) -> tuple[LaneKey, ...]:
        """Each row lane's key, in name order (``sem_stimuli.md`` §5): none in a world built with no rows."""
        return self._standing.row_keys(self._laws)

    def joining(self, body_key: str, table: BindingTable | None) -> tuple[tuple[str, str], tuple[str, str]]:
        """The two lanes a body joining with ``table`` opens here (`npc_lanes.md` §2): a writer stamps them, and
        replay compares a join it applies with them."""
        return self._standing.npc_keys(body_key, table, self._laws)

    @property
    def standing_npcs(self) -> tuple[tuple[str, str], ...]:
        """Each joined body's two lanes and their keys, by name; none at construction (`npc_lanes.md` §2)."""
        return self._standing.standing_keys(self._laws)

    @property
    def owners(self) -> Mapping[str, int]:
        """Each standing per-NPC lane's body's ``actor_id``, by lane name: a lane is its name and that id (§5)."""
        joined = self._standing.joined.items()
        return MappingProxyType({name: actor for actor, j in joined for name in lane_names(j.body_key)})
