"""Row lanes (`docs/design/sem_stimuli.md` §5, its one owner): each row the world is built with is a lane, keyed by
``(name, derivation_version, producers)``, and digested at the tick's step 4 (§4.1).

``producers`` is the sorted ``(law, version)`` set of every law upstream of the row's ``reads``: the closure over the
laws' declared reads and writes, at any cadence. A law bumped anywhere upstream changes the key, so a replay can say
which lanes a law change reaches (D13), while the world part refuses the change first.

A lane's digest is SHA-256 over its rows in site-key order, each row its site key (a u64 length and its UTF-8 bytes),
its site index (a u64) and its value as an int64 count of the row's quantum (little-endian; `sim_core.md` §9's
conventions, with a signed value). A value is rounded to the nearest quantum, ties to even, so a row's bits never
depend on which library computed it below its quantum. The chain over ticks is the log's (`sim_core.md` §14).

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

__all__ = ["LaneKey", "Row", "Site", "check_rows", "lane_digest", "lane_key"]


@dataclass(frozen=True)
class Site:
    """One site of a row: its key, stable across runs, and where it is, in metres."""

    key: str
    point_m: tuple[float, float, float]


class Row(Protocol):
    """A row the world is built with: what it reads, at which sites, and its value at each, rounded to its quantum."""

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


def lane_key(row: Row, laws: Sequence[Law]) -> LaneKey:
    """``row``'s key under ``laws``: every law that writes what the row reads, or what such a law reads, and so on."""
    wanted, found = set(row.reads), dict[str, int]()
    grew = True
    while grew:
        grew = False
        for law in laws:
            if law.name not in found and wanted & set(law.writes):
                found[law.name] = law.version
                wanted |= set(law.reads or ())
                grew = True
    return LaneKey(row.name, row.derivation_version, tuple(sorted(found.items())))


def check_rows(rows: Sequence[Row]) -> None:
    """Refuse rows a world can't be built with: a repeated name or one a log can't hold, a version below 0, a
    quantum that isn't a positive finite number, a read the field registry doesn't know, or a repeated site key."""
    names = [row.name for row in rows]
    if len(set(names)) != len(names):
        raise ValueError(f"a world's rows name each row once, got {names}")
    known = {spec.name for spec in registry.FIELDS}
    for row in rows:
        WireName().convert(row.name, "a row's name")  # a log's header names it
        if row.derivation_version < 0 or not (math.isfinite(row.quantum) and row.quantum > 0):
            raise ValueError(f"row {row.name}: a version of 0 or more and a positive, finite quantum")
        if not set(row.reads) <= known:
            raise ValueError(f"row {row.name} reads {sorted(set(row.reads) - known)}, which no field is")
        keys = [site.key for site in row.sites]
        if len(set(keys)) != len(keys):
            raise ValueError(f"row {row.name} repeats a site key")


def _quanta(value: float, quantum: float, where: str) -> int:
    if not math.isfinite(value):
        raise ValueError(f"{where} is {value}: a lane digests finite values only")
    return round(value / quantum)  # ties to even; struct refuses a count past int64


def lane_digest(row: Row, values: Sequence[float]) -> bytes:
    """The lane's digest of ``values`` (one per site, in site order): its rows in site-key order."""
    if len(values) != len(row.sites):
        raise ValueError(f"row {row.name} gave {len(values)} values for {len(row.sites)} sites")
    order = sorted(range(len(row.sites)), key=lambda i: row.sites[i].key)
    data = bytearray()
    for i in order:
        key = row.sites[i].key.encode("utf-8")
        count = _quanta(float(values[i]), row.quantum, f"row {row.name} at {row.sites[i].key}")
        data += struct.pack("<Q", len(key)) + key + struct.pack("<Qq", i, count)
    return hashlib.sha256(data).digest()
