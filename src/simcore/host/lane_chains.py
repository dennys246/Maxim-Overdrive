"""The intent log's lane chains (`docs/design/sim_core.md` §14, its one owner; lanes `sem_stimuli.md` §5,
`npc_lanes.md`).

Each standing lane has a chain: 32 zero bytes at the segment's start or the lane's entry, then SHA-256 of the last
chain and the lane's `TickReport` digest, advanced on published ticks only (an unpublished tick has no report). The
standing lanes are the header's row lanes and each joined body's two per-NPC lanes, from its `join`'s tick through its
`leave`'s. A published line's ``lanes`` is SHA-256 over every standing chain by name. ``lane_chains`` lists each
standing lane's chain by name on the segment's first published line, the first after a `join` or `leave` line, and
the first ``INTERVAL`` or more ticks after the last that carried them; both are null on every other line, and on every
line while no lane stands.

`Chains` is the rule the writer, the reader and replay share, so a writer can't log chains its reader refuses. The
writer and replay advance it with a tick's digests (`advance`), which name exactly the lanes standing, since they
step the world, and with each per-NPC lane's body's ``actor_id``: a lane is its name and that id, so a body that
rejoins under a freed ``body_key`` restarts its chain, even on the tick after the leave (`npc_lanes.md` §5). The
reader doesn't: a join stage 2 refuses opens no lane (`npc_lanes.md` §2), so it holds each line to where its members
may be and to their form (`placed`): every row lane, any per-NPC lane, in name order.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.intents import Record
from simcore.core.lines import Join, Leave
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.stimuli.lane_names import per_npc

__all__ = ["INTERVAL", "NO_LANES", "Chains", "LaneLine", "moved"]

INTERVAL = 100  # ticks between per-lane checkpoints: O191 item 2
_START = bytes(32)


@dataclass(frozen=True)
class LaneLine:
    """A tick line's lane members: the combined hash, and each lane's chain by name where the line carries them."""

    lanes: bytes | None = None
    lane_chains: tuple[tuple[str, bytes], ...] | None = None


NO_LANES = LaneLine()  # an unpublished line's, or any line's when the header lists no lane


def _chain(last: bytes, digest: bytes) -> bytes:
    return hashlib.sha256(last + digest).digest()


def _combined(chains: Sequence[bytes]) -> bytes:
    return hashlib.sha256(b"".join(chains)).digest()


def moved(records: Sequence[Record]) -> dict[str, bool]:
    """Whether a tick's batch holds a ``join`` line and a ``leave`` line: what `Chains.saw` takes."""
    return {"joins": any(isinstance(r, Join) for r in records), "leaves": any(isinstance(r, Leave) for r in records)}


class Chains:
    """One segment's lane chains: the header's row lanes, which stand throughout, and the per-NPC lanes that enter and
    retire with their bodies, the ``standing`` ones (a restored segment's, its header's) from its first tick."""

    def __init__(
        self,
        rows: Sequence[str],
        standing: Sequence[str] = (),
        *,
        joins_carry_lanes: bool,
        owners: Mapping[str, int] = MappingProxyType({}),
    ) -> None:
        self.rows = tuple(rows)
        self._lines_move = joins_carry_lanes  # before v3 a join opened no lane, so no line moved the chains (S-2)
        self._chains = dict.fromkeys((*self.rows, *standing), _START)
        # a restored segment's standing lanes belong to the bodies standing in its world (delta Architecture DA-1);
        # the reader, which steps no world, gives none and never advances
        self._owners: dict[str, int | None] = {name: owners.get(name) for name in self._chains}
        self._last: int | None = None  # the last tick whose line carried lane_chains
        self._moved = False  # a join or leave line since the last line that carried them
        self._may_stand = bool(self._chains)  # a lane may stand: a row, a standing body's, or a join line seen

    @property
    def names(self) -> tuple[str, ...]:
        """The lanes standing now, by name."""
        return tuple(sorted(self._chains))

    def saw(self, records: Sequence[Record]) -> None:
        """A tick's batch, published or not: a ``join`` or ``leave`` line in it puts chains on the next published
        line. The writer, the reader and replay each call this alone (code review, Architecture A-6)."""
        if not self._lines_move:
            return
        lines = moved(records)
        self._moved = self._moved or lines["joins"] or lines["leaves"]
        self._may_stand = self._may_stand or lines["joins"]

    def _due(self, tick: int) -> bool:
        return self._last is None or self._moved or tick - self._last >= INTERVAL

    def advance(self, tick: int, digests: Sequence[tuple[str, bytes]], owners: Mapping[str, int]) -> LaneLine:
        """The lane members of published tick ``tick``, whose report gave ``digests`` (name, digest) in name order,
        ``owners`` each per-NPC lane's body's ``actor_id``: a lane new to them, or whose body is another, enters at 32
        zero bytes, and one they no longer name has retired."""
        names = tuple(name for name, _ in digests)
        if names != tuple(sorted(set(names))) or not set(self.rows) <= set(names):
            # The writer and replay build Chains from the simulation whose reports they pass: a mismatch is their bug.
            raise RuntimeError(f"tick {tick} digested lanes {list(names)}; the header's rows are {list(self.rows)}")
        # a body that left this tick still has its lanes in the digests, and no longer in ``owners``: its lanes are
        # still its own, extended this tick, never restarted (delta Determinism N-1)
        now = {name: owners.get(name, self._owners.get(name)) for name, _ in digests}
        self._chains = {name: _chain(self._last_of(name, now[name]), digest) for name, digest in digests}
        self._owners = now
        if not self._chains:
            self._moved = False
            return NO_LANES
        return self._line(tick)

    def _last_of(self, name: str, owner: int | None) -> bytes:
        """``name``'s chain to extend: its last, unless it is new or its body is another (a rejoin, §5)."""
        if name not in self._chains or self._owners[name] not in (None, owner):
            return _START
        return self._chains[name]

    def _line(self, tick: int) -> LaneLine:
        joint = _combined([self._chains[n] for n in self.names])
        if not self._due(tick):
            return LaneLine(joint)
        self._last, self._moved = tick, False
        return LaneLine(joint, tuple((n, self._chains[n]) for n in self.names))

    def placed(self, tick: int, status: str, line: LaneLine) -> None:
        """Refuse ``line``'s lane members (``bad_shape``) unless they are where the rule puts them: null off a published
        line and while no lane may stand; on a published line, a combined hash, or null only when no row lane stands
        and a join was seen (its stage 2 may have refused it); and per-lane chains on the lines due them only, naming
        every row lane and per-NPC lanes alone, in name order, combining to the line's ``lanes``."""
        if status != "published" or not self._may_stand:
            if line != NO_LANES:
                raise Refused(f"a {status} tick line with these lanes carries none", code=RefusalCode.BAD_SHAPE)
            return
        if line.lanes is None:
            if self.rows or line != NO_LANES:
                raise Refused("a published tick line carries its lanes", code=RefusalCode.BAD_SHAPE, field="lanes")
            self._moved = False
            return
        if (line.lane_chains is not None) != self._due(tick):
            message = "lane_chains ride a segment's first published line, the first after a join or leave, and 100 on"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="lane_chains")
        if line.lane_chains is None:
            return
        names = tuple(name for name, _ in line.lane_chains)
        others = [n for n in names if n not in self.rows]
        if names != tuple(sorted(set(names))) or not set(self.rows) <= set(names) or not all(map(per_npc, others)):
            message = "lane_chains name every row lane and per-NPC lanes, once each, in name order"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="lane_chains")
        if _combined([value for _, value in line.lane_chains]) != line.lanes:
            raise Refused("lane_chains don't combine to the line's lanes", code=RefusalCode.BAD_SHAPE, field="lanes")
        self._last, self._moved = tick, False
