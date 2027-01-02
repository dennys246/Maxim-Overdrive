"""Row lanes (`docs/design/sem_stimuli.md` §5, its one owner): each row the world is built with is a lane, keyed by
``(name, derivation_version, producers)``, and digested at the tick's step 4 (§4.1).

``producers`` is the sorted ``(law, version)`` set of every law upstream of the row's ``reads``: the closure over the
laws' declared reads, store reads (O269) and writes, at any cadence, a law that may request world edits writing what
Topology writes (O195). A law bumped anywhere upstream changes the key, so a replay can say which lanes a law change
reaches (D13), while the world part refuses the change first.

A lane's digest is SHA-256 over its rows in site-key order, each row its site key (a u64 length and its UTF-8 bytes),
its site index (a u64) and its value as an int64 count of the row's quantum (little-endian; `sim_core.md` §9's
conventions, with a signed value). A value is counted as ``value / quantum`` in float64, rounded to the nearest
whole count, ties to even, so a row's bits rarely depend on which library computed it below its quantum: only a value
within a rounding of a half-quantum boundary can count differently. The chain over ticks is the log's (`sim_core.md`
§14).

Shipped worlds build no rows: 5a's only row is a test's, over probe points in metres (O191).
"""

from __future__ import annotations

import hashlib
import math
import struct
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from simcore.core import fields as registry
from simcore.core.converters import WireName
from simcore.core.grid import MaterialGrid
from simcore.core.law import Law

__all__ = ["LaneKey", "Row", "Site", "check_rows", "count_quanta", "lane_digest", "lane_key", "producers_of"]


@dataclass(frozen=True)
class Site:
    """One site of a row: its key, stable across runs, and where it is, in metres."""

    key: str
    point_m: tuple[float, float, float]


class Row(Protocol):
    """A row the world is built with: what it reads, at which sites, and its value at each, rounded to its quantum.

    Provisional until the agent line builds the first row a sense reads: 5a's only row is a test's probe, which reads
    the cell under each point, a lab instrument (ANALOG), not a sense. A sense's row reads a reduction over a volume in
    metres, never "a cell" (AGENTS.md; `sem_stimuli.md` §3)."""

    @property
    def name(self) -> str: ...
    @property
    def derivation_version(self) -> int: ...
    @property
    def quantum(self) -> float: ...
    @property
    def reads(self) -> tuple[str, ...]: ...
    @property
    def sites(self) -> tuple[Site, ...]: ...

    def values(self, grid: MaterialGrid) -> Sequence[float]:
        """One value per site, in site order, read from ``grid`` inside a reading of ``reads``."""
        ...


@dataclass(frozen=True)
class LaneKey:
    """A lane's key: its name, its row's derivation version and its producers, sorted ``(law, version)`` pairs."""

    name: str
    derivation_version: int
    producers: tuple[tuple[str, int], ...]

    def document(self) -> dict[str, object]:
        """The key as an intent log's header holds it (`boundaries.md` §6.3)."""
        producers = [{"law": law, "version": version} for law, version in self.producers]
        return {"name": self.name, "derivation_version": self.derivation_version, "producers": producers}


_TOPOLOGY_FIELDS = frozenset(f.name for f in registry.FIELDS if registry.TOPOLOGY in f.writers)


def _writes(law: Law) -> set[str]:
    """What ``law`` writes, itself or through Topology: a law that may request world edits is upstream of every field
    Topology writes on its behalf (`fields.REQUESTS`, O195)."""
    return set(law.writes) | (set(_TOPOLOGY_FIELDS) if registry.requests_of(law.name) else set())


def lane_key(row: Row, laws: Sequence[Law]) -> LaneKey:
    """``row``'s key under ``laws``: every law that writes what the row reads, or what such a law reads, and so on."""
    return LaneKey(row.name, row.derivation_version, producers_of(row.reads, laws))


def producers_of(reads: Sequence[str], laws: Sequence[Law]) -> tuple[tuple[str, int], ...]:
    """The sorted ``(law, version)`` closure upstream of ``reads`` under ``laws``: every law that writes what is read,
    or what such a law reads, and so on (O195, O269). A row's lane key holds it, and so does each per-NPC lane's key
    for the rows its table binds (`npc_lanes.md` §2)."""
    wanted, found = set(reads), dict[str, int]()
    grew = True
    while grew:
        grew = False
        for law in laws:
            if law.name not in found and wanted & _writes(law):
                found[law.name] = law.version
                wanted |= set(law.reads or ()) | set(law.store_reads)  # a store law's reads are its store_reads (O269)
                grew = True
    return tuple(sorted(found.items()))


def check_rows(rows: Sequence[Row]) -> None:
    """Refuse rows a world can't be built with: a repeated name or one a log can't hold, a version that isn't a whole
    number of 0 or more, a quantum that isn't a positive finite number, a read the field registry doesn't know, or a
    repeated site key."""
    names = [row.name for row in rows]
    if len(set(names)) != len(names):
        raise ValueError(f"a world's rows name each row once, got {names}")
    known = {spec.name for spec in registry.FIELDS}
    for row in rows:
        WireName().convert(row.name, "a row's name")  # a log's header names it
        version = row.derivation_version
        if type(version) is not int or version < 0 or not (math.isfinite(row.quantum) and row.quantum > 0):
            raise ValueError(f"row {row.name}: a whole version of 0 or more and a positive, finite quantum")
        if not set(row.reads) <= known:
            raise ValueError(f"row {row.name} reads {sorted(set(row.reads) - known)}, which no field is")
        keys = [site.key for site in row.sites]
        if len(set(keys)) != len(keys):
            raise ValueError(f"row {row.name} repeats a site key")


def count_quanta(value: float, quantum: float, where: str) -> int:
    """``value`` as a whole count of ``quantum``, ties to even: how every lane digests a value (§5)."""
    if not math.isfinite(value):
        raise ValueError(f"{where} is {value}: a lane digests finite values only")
    count = value / quantum
    if not math.isfinite(count) or not -(2**63) <= round(count) < 2**63:
        raise ValueError(f"{where} is {value}: past an int64 count of its quantum {quantum}")
    return round(count)  # ties to even


def lane_digest(row: Row, values: Sequence[float]) -> bytes:
    """The lane's digest of ``values`` (one per site, in site order): its rows in site-key order."""
    if len(values) != len(row.sites):
        raise ValueError(f"row {row.name} gave {len(values)} values for {len(row.sites)} sites")
    order = sorted(range(len(row.sites)), key=lambda i: row.sites[i].key)
    data = bytearray()
    for i in order:
        key = row.sites[i].key.encode("utf-8")
        count = count_quanta(float(values[i]), row.quantum, f"row {row.name} at {row.sites[i].key}")
        data += struct.pack("<Q", len(key)) + key + struct.pack("<Qq", i, count)
    return hashlib.sha256(data).digest()
