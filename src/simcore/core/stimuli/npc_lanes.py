"""Per-NPC lanes (`docs/design/npc_lanes.md`, their one owner): each joined body's bound and events lanes, their names
and keys, what each digests at the tick's step 4, and the producer seam their values come from (§4).

A **bound lane** digests the body's reduced value per binding, each as a whole count of its row's quantum, ties to even
(§3; it certifies a value to half a quantum, §1), then the receipts of the tick's logged records for its actor, in
``seq`` order. An **events lane** digests the tick's events as coalesced: v1 has no event producer, so a count of 0.

The **producer** is handed a `BodyReading` open for exactly its bound rows' reads and returns the body's per-site
values of each bound row and their pooling per binding (§4). This module checks what it returns, never how it pools:
that is the stimulus-laws step's (`reduce.py`), whose test holds each bound value to its binding's pooling. Shipped
worlds build no producer until then (O191's rule, carried to bodies; O271).
"""

from __future__ import annotations

import hashlib
import math
import struct
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np
import numpy.typing as npt

from simcore.core.converters import WireName
from simcore.core.digest import digest
from simcore.core.law import Law
from simcore.core.stimuli.lane_names import BOUND, EVENTS, lane_names
from simcore.core.stimuli.lanes import LaneKey, count_quanta, producers_of
from simcore.core.stimuli.schema import ROW_NAMES, StimulusRow, row
from simcore.core.stimuli.wire import BOUND_FRAME_VERSION, RECEIPT_VERSION, BindingTable, Receipt, bindings_digest
from simcore.core.writers import UndeclaredRead

__all__ = [
    "BodyReading",
    "Joined",
    "NpcLanes",
    "Produced",
    "Producer",
    "bound_digest",
    "bound_rows",
    "events_digest",
    "lane_keys",
    "producer_document",
]


class Store(Protocol):
    """What a producer's reading reads: a ``body_points`` store at rest or the window's draft (`body.store`)."""

    def read(self, field: str, actor_id: int) -> npt.NDArray[np.float64]: ...


class BodyReading:
    """One body's ``body_points`` rows, open for ``reads`` alone: a producer reads a bound row's fields and nothing
    else, as a law reads only what it declares (`sim_core.md` §5); any other read raises `UndeclaredRead`."""

    def __init__(self, store: Store, actor_id: int, reads: frozenset[str]) -> None:
        self._store, self.actor_id, self.reads = store, actor_id, reads

    def read(self, field_name: str) -> npt.NDArray[np.float64]:
        if field_name not in self.reads:
            message = f"a producer read {field_name!r}, which actor {self.actor_id}'s bound rows don't read"
            raise UndeclaredRead(message)
        return self._store.read(field_name, self.actor_id)


@dataclass(frozen=True)
class Produced:
    """What a producer returns for one body and tick (§4): ``sites``, each bound row's per-site values in its site
    set's order, by row name; ``bound``, one value per binding in binding order, each its receptor class's pooling of
    those values over the binding's sites; and ``events``, the tick's events as coalesced (none in v1)."""

    sites: Mapping[str, tuple[float, ...]]
    bound: tuple[float, ...]
    events: tuple[object, ...] = ()


class Producer(Protocol):
    """The stimulus producer a `Simulation` is built with (`npc_lanes.md` §4): its identity, and one body's values."""

    @property
    def name(self) -> str: ...
    @property
    def reduce_version(self) -> int: ...
    @property
    def events_version(self) -> int: ...

    def produce(self, reading: BodyReading, table: BindingTable) -> Produced:
        """One body's per-site row values and per-binding values this tick, read through ``reading`` only."""
        ...


def producer_document(producer: Producer | None) -> dict[str, object] | None:
    """The producer's identity as the header's world part records it (`boundaries.md` §6.3): null without one."""
    if producer is None:
        return None
    name = WireName().convert(producer.name, "a producer's name")
    versions = (producer.reduce_version, producer.events_version)
    if not all(type(v) is int and 0 <= v < 2**31 for v in versions):
        raise ValueError(f"producer {name}: its reduce and events versions are whole numbers from 0, got {versions}")
    return {"name": name, "reduce_version": versions[0], "events_version": versions[1]}


def bound_rows(table: BindingTable | None) -> tuple[StimulusRow, ...]:
    """Each distinct row ``table`` binds that the world has, by name; none without a table. A row it lacks leaves the
    table invalid, which stage 2 refuses before a lane opens (§2), while the writer stamps the join's keys first: its
    ``bindings_digest`` still names that row (code review, Wire B-1)."""
    names = sorted({b.row for b in table.bindings} & ROW_NAMES) if table is not None else []
    return tuple(row(name) for name in names)


def _bound_key(body_key: str, table: BindingTable | None, producer: Producer | None, laws: Sequence[Law]) -> object:
    who = producer_document(producer)
    rows = [LaneKey(r.name, r.derivation_version, producers_of(r.reads, laws)).document() for r in bound_rows(table)]
    return {
        "lane": BOUND,
        "npc_key": body_key,
        "bound_frame_version": BOUND_FRAME_VERSION,
        "receipt_version": RECEIPT_VERSION,
        "bindings_digest": None if table is None else bindings_digest(table),
        "producer": None if who is None else who["name"],
        "reduce_version": None if who is None else who["reduce_version"],
        "rows": rows,
    }


def _events_key(body_key: str, producer: Producer | None) -> object:
    who = producer_document(producer)
    return {
        "lane": EVENTS,
        "npc_key": body_key,
        "bound_frame_version": BOUND_FRAME_VERSION,
        "producer": None if who is None else who["name"],
        "events_version": None if who is None else who["events_version"],
        "producers": [],  # the closure upstream of the events' reads: none in v1, which has no event
    }


def lane_keys(
    body_key: str, table: BindingTable | None, producer: Producer | None, laws: Sequence[Law]
) -> tuple[tuple[str, str], tuple[str, str]]:
    """A joined body's two lanes as ``(name, key)`` in name order, each key the ``sha256/c14n-1`` digest of its key
    document (§2), as its ``join`` line carries them."""
    bound, events = lane_names(body_key)
    bound_key = digest(_bound_key(body_key, table, producer, laws))
    return (bound, bound_key), (events, digest(_events_key(body_key, producer)))


def _string(text: str) -> bytes:
    data = text.encode("ascii")
    return struct.pack("<Q", len(data)) + data


def bound_digest(
    table: BindingTable | None, values: Sequence[float], receipts: Sequence[Receipt]
) -> bytes:  # fmt: skip
    """A bound lane's digest of one tick (§3): the binding count, each value as an int64 count of its row's quantum
    (ties to even), the receipt count, then each receipt's ``seq``, ``pid`` (a zero length for null) and kind."""
    bindings = table.bindings if table is not None else ()
    if len(values) != len(bindings):
        raise ValueError(f"a bound lane digests one value per binding: {len(values)} for {len(bindings)}")
    data = bytearray(struct.pack("<Q", len(bindings)))
    for binding, value in zip(bindings, values, strict=True):
        count = count_quanta(float(value), row(binding.row).quantum, f"binding {binding.sensor}")
        data += struct.pack("<q", count)
    data += struct.pack("<Q", len(receipts))
    for receipt in sorted(receipts, key=lambda r: r.seq):
        data += struct.pack("<Q", receipt.seq) + _string(receipt.pid or "") + _string(receipt.kind.value)
    return hashlib.sha256(bytes(data)).digest()


def events_digest(events: Sequence[object]) -> bytes:
    """An events lane's digest of one tick (§3): the event count, then each event; v1 has no event, so the count."""
    if events:
        raise ValueError("v1 has no stimulus event (sem_stimuli.md §4.2): an events lane digests a count of 0")
    return hashlib.sha256(struct.pack("<Q", 0)).digest()


@dataclass(frozen=True)
class Joined:
    """A joined body as its lanes need it: its key and its binding table, null without one."""

    body_key: str
    table: BindingTable | None


@dataclass
class NpcLanes:
    """The per-NPC lanes of one world: the producer it is built with, and each joined body's table by ``actor_id``.
    `digests` computes every standing lane's digest of one tick (§3), in name order."""

    producer: Producer | None
    joined: dict[int, Joined] = field(default_factory=dict)

    def digests(
        self, store: Store, receipts: Mapping[int, Sequence[Receipt]], present: frozenset[int]
    ) -> tuple[tuple[str, bytes], ...]:  # fmt: skip
        """Each joined body's two lane digests this tick, in name order. ``present`` are the actors with a body
        now: a body that left this tick has no values (its lane digests its receipts alone)."""
        found: list[tuple[str, bytes]] = []
        for actor_id, body in self.joined.items():
            values, events = self._values(store, actor_id, body) if actor_id in present else ((), ())
            table = body.table if actor_id in present else None
            bound_name, events_name = lane_names(body.body_key)
            found.append((bound_name, bound_digest(table, values, receipts.get(actor_id, ()))))
            found.append((events_name, events_digest(events)))
        return tuple(sorted(found))

    def _values(self, store: Store, actor_id: int, body: Joined) -> tuple[tuple[float, ...], tuple[object, ...]]:
        if body.table is None:
            return (), ()
        if self.producer is None:
            raise ValueError(f"actor {actor_id} has a binding table and the world no producer (npc_lanes.md §4)")
        reads = frozenset(f for r in bound_rows(body.table) for f in r.reads)
        produced = self.producer.produce(BodyReading(store, actor_id, reads), body.table)
        _check_produced(produced, body.table)
        return produced.bound, produced.events


def _check_produced(produced: Produced, table: BindingTable) -> None:
    """Refuse what a producer returned unless it is one finite value per binding and a per-site row for each bound
    row and no other (§4): a producer can't feed an NPC a value its lane can't count."""
    if type(produced) is not Produced:
        raise TypeError(f"a producer returns Produced, got {type(produced).__name__}")
    if len(produced.bound) != len(table.bindings) or not all(math.isfinite(float(v)) for v in produced.bound):
        raise ValueError(f"a producer returns one finite value per binding: {len(produced.bound)} values")
    if set(produced.sites) != {r.name for r in bound_rows(table)}:
        raise ValueError(f"a producer returns each bound row's sites: got {sorted(produced.sites)}")
    if not all(math.isfinite(float(v)) for values in produced.sites.values() for v in values):
        # no lane digests these yet (known gap per-npc-site-values-are-not-digested), so a NaN would reach the
        # pooling unseen (code review, Bio-faithful BF-2)
        raise ValueError("a producer returns finite per-site values")
