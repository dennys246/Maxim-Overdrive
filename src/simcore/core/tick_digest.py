"""The per-tick digest (`docs/design/sim_core.md` §9, its one owner): scheme ``sha256/raw-4``, two-level.

Each member has its own SHA-256 over its bytes; the tick digest is a SHA-256 over the scheme tag, the tick, the topology
version and, per member in order, its name, dtype string, ndim, shape and 32-byte digest. Integers are 64-bit
little-endian, two's complement, a string is its u64 length and its UTF-8 bytes, a real is f64 little-endian, and a
list is its u64 length then its items, a tuple item component by component. An array member's bytes are its C-order
little-endian bytes; a record member (dtype ``"rec"``, shape its row count) writes each row in order, then its trailing
counters.

`MemberDigests` holds the last digest of each member with the key it was taken at, and rehashes a member only when its
key moves, so a run and its replay from a checkpoint hash the same bytes (§9, §10's "digest bytes hashed"). It is
bookkeeping, not a law: it reads the state a tick left and writes nothing.
"""

from __future__ import annotations

import hashlib
import struct
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from functools import partial

import numpy as np
import numpy.typing as npt

from simcore.core import fields as registry
from simcore.core.applier import Outcome
from simcore.core.digest import digest as content_digest
from simcore.core.exposure import SourceExposure
from simcore.core.fuel import FuelSnapshot
from simcore.core.grid import MaterialGrid
from simcore.core.refusals import RefusalCode
from simcore.core.regions import Footprint

SCHEME = "sha256/raw-4"
RECORD = "rec"  # a record member's dtype string

Row = tuple[object, ...]


def _u64(n: int) -> bytes:
    return struct.pack("<Q", n)  # a negative or oversized int raises struct.error: a programming error


def _text(s: str) -> bytes:
    data = s.encode("utf-8")
    return _u64(len(data)) + data


def _int(n: int) -> bytes:
    """64 bits, two's complement: a non-negative integer's bytes are its u64's (struct.error past either end)."""
    return struct.pack("<q", n) if n < 0 else _u64(n)


def _value(v: object) -> bytes:
    """One value of a record row. Exact types only, as in c14n-1: a bool is not an int here, and a numpy scalar is
    neither, so a row's bytes never depend on which library computed a value."""
    if type(v) is int:
        return _int(v)
    if type(v) is float:
        return struct.pack("<d", v)
    if type(v) is str:
        return _text(v)
    if type(v) is list:
        return _u64(len(v)) + b"".join(row_bytes(item) if type(item) is tuple else _value(item) for item in v)
    raise TypeError(f"{SCHEME} has no form for a {type(v).__name__} in a record row")


def row_bytes(row: Row) -> bytes:
    return b"".join(_value(v) for v in row)


@dataclass(frozen=True)
class Member:
    """One member's identity and digest, as the tick digest combines it."""

    name: str
    dtype: str  # numpy's ``dtype.str`` of the little-endian array, or "rec"
    shape: tuple[int, ...]
    digest: bytes  # 32 bytes


@dataclass(frozen=True)
class Hashed:
    """A member and the number of bytes its digest read (§10's counter)."""

    member: Member
    nbytes: int


def array_member(name: str, values: npt.NDArray[np.generic]) -> Hashed:
    """An array member: its C-order little-endian bytes."""
    le = values.dtype.newbyteorder("<")
    data = np.ascontiguousarray(values, dtype=le)  # hashed through its buffer: no copy when it is already in order
    digest = hashlib.sha256(data).digest()
    return Hashed(Member(name, le.str, tuple(int(n) for n in values.shape), digest), int(data.nbytes))


def record_member(name: str, rows: Sequence[Row], trailer: Row = ()) -> Hashed:
    """A record member: each row in order, then its trailing counters."""
    data = b"".join(row_bytes(r) for r in rows) + row_bytes(trailer)
    return Hashed(Member(name, RECORD, (len(rows),), hashlib.sha256(data).digest()), len(data))


def combine(tick: int, topology_version: int, members: Iterable[Member]) -> Hashed:
    """The tick digest over ``members`` in order. Its ``member`` is named for the scheme, a record of no rows."""
    parts = [_text(SCHEME), _u64(tick), _u64(topology_version)]
    for m in members:
        parts += [_text(m.name), _text(m.dtype), _u64(len(m.shape)), *(_u64(n) for n in m.shape), m.digest]
    data = b"".join(parts)
    return Hashed(Member(SCHEME, RECORD, (0,), hashlib.sha256(data).digest()), len(data))


class MemberDigests:
    """Each member's last digest and the key it was taken at, in member order (§9). `refresh` rehashes a member only
    when its key moved; `seed` hashes every member, at construction and on load, counted in no tick."""

    def __init__(self) -> None:
        self._held: dict[str, tuple[object, Member]] = {}

    def refresh(self, name: str, key: object, make: Callable[[], Hashed]) -> int:
        """Rehash ``name`` with ``make`` if ``key`` differs from the key its digest was taken at; returns the bytes
        hashed (0 when the digest was reused)."""
        held = self._held.get(name)
        if held is not None and held[0] == key:
            return 0
        hashed = make()
        if hashed.member.name != name:
            raise ValueError(f"member {name} was hashed as {hashed.member.name}")
        self._held[name] = (key, hashed.member)
        return hashed.nbytes

    def members(self) -> tuple[Member, ...]:
        return tuple(member for _, member in self._held.values())


# -- the members of a simulation's state (§9's list) -------------------------------------------------------------------

# A refusal code's number in a record row: its place in the append-only enum, from 1; 0 is no refusal (§9 member 5).
REFUSAL_NUMBER = {code: n for n, code in enumerate(RefusalCode, start=1)}
PER_TICK = ("records",)  # the member that doesn't outlive its tick; a checkpoint carries the others (§9)
# A body member (5b; members 6 to 9): its name, its key and how to hash it (a record member, or member 8's `<f8` array,
# O275), which only layer 6 builds (`simcore.core.body.digest_rows`), so this module never imports the body.
BodyMember = tuple[str, object, Callable[[], Hashed]]


def source_row(key: str, point_m: Sequence[float], radius_m: float, power_w: float, ticks: int) -> Row:
    """A source value as a row: its key, point, radius and power, and a tick count (when it took effect, for member
    2; the ticks it stood, for member 3)."""
    return (key, *(float(v) for v in point_m), float(radius_m), float(power_w), ticks)


def footprint_digest(footprint: Footprint) -> str:
    """A region footprint's scene digest (§9 member 4): its authored bounds and centroid in metres, in c14n-1."""
    lo, hi = footprint.bounds_m
    shape = {"bounds_m": [[float(v) for v in lo], [float(v) for v in hi]]}
    return content_digest({**shape, "centroid_m": [float(v) for v in footprint.centroid_m]})


def outcome_row(index: int, outcome: Outcome, lifecycle: tuple[int, int] | None = None) -> Row:
    """A tick's record as a row (§9 member 5): its index in the batch, its refusal's number (0 for none), how many
    load effects it has, each effect's destroyed cells, destroyed volume and absorbed energy, then a lifecycle line's
    ``actor_id`` and reason number (O221)."""
    values = (
        v for e in outcome.effects for v in (int(e.destroyed_cells), float(e.destroyed_volume_m3), float(e.absorbed_j))
    )
    code = 0 if outcome.code is None else REFUSAL_NUMBER[outcome.code]
    return (index, code, len(outcome.effects), *values, *(lifecycle or ()))


class StateDigest:
    """The members of one simulation's state and its tick digest (§9). Seeded at construction and on load; after
    each tick, `update` rehashes the members whose key moved."""

    def __init__(self) -> None:
        self._held = MemberDigests()

    def update(
        self,
        grid: MaterialGrid,
        exposure: SourceExposure,
        body: Sequence[BodyMember],
        *,
        fuel: FuelSnapshot,
        tick: int,
        records: Sequence[Row],
        ran: bool,
    ) -> int:
        """Bring every member to the state ``tick`` left, its records' rows (`outcome_row`) included, then whether it
        ran (sim_core §4's causes, O282) as their trailer; returns the bytes hashed."""
        rows, trailer = tuple(records), (int(ran),)
        n = self._cells(grid, exposure)
        n += self._held.refresh("records", tick, lambda: record_member("records", rows, trailer))  # always new
        return n + self._bodies(body) + self._fuel(fuel)

    def rest(
        self, grid: MaterialGrid, exposure: SourceExposure, body: Sequence[BodyMember], *, fuel: FuelSnapshot
    ) -> int:
        """Bring the state's members to ``grid``, ``exposure``, ``body`` and ``fuel`` at rest; returns the bytes
        hashed. After a rolled-back tick the simulation calls it at rest, as it rewarms the caches, so a retry hashes
        what an uninterrupted run hashes (§10)."""
        return self._cells(grid, exposure) + self._bodies(body) + self._fuel(fuel)

    def _cells(self, grid: MaterialGrid, exposure: SourceExposure) -> int:
        """Members 1 to 4. A cell field's key is its ``field_version``, the regions' is theirs (the topology version),
        and the source members' are their rows."""
        held, n = self._held, 0
        for name in (f.name for f in registry.cell_fields() if f.digested):  # member 1, in registry order
            n += held.refresh(name, grid.field_version(name), partial(_cell_member, grid, name))
        live = exposure.live()
        sources = tuple(source_row(k, v.point_m, v.radius_m, v.power_w, since) for k, v, since in live)
        n += held.refresh("sources", sources, lambda: record_member("sources", sources))
        closed = tuple(
            source_row(s.key, s.source.point_m, s.source.radius_m, s.source.power_w, s.ticks) for s in exposure.closed
        )
        n += held.refresh("source_exposure", closed, lambda: record_member("source_exposure", closed))
        n += held.refresh("regions", grid.field_version("regions"), partial(_regions, grid))
        n += held.refresh("debris_pool", grid.field_version("debris_pool"), partial(_debris_pool, grid))
        return n + held.refresh("air_fill", grid.field_version("air_fill"), partial(_air_fill, grid))

    def _bodies(self, body: Sequence[BodyMember]) -> int:
        """Members 6 to 9, each rehashed when its table's or its field's version moves."""
        return sum(self._held.refresh(name, key, hashed) for name, key, hashed in body)

    def _fuel(self, fuel: FuelSnapshot) -> int:
        """Member 10, each rehashed when the store's version moves: a window that changes the tables bumps it."""
        return sum(self._held.refresh(name, fuel.version, hashed) for name, hashed in fuel_members(fuel))

    def members(self) -> tuple[Member, ...]:
        return self._held.members()

    def tick_digest(self, tick: int, topology_version: int) -> Hashed:
        return combine(tick, topology_version, self.members())


def _cell_member(grid: MaterialGrid, name: str) -> Hashed:
    return array_member(name, grid.field(name))


def _debris_pool(grid: MaterialGrid) -> Hashed:
    """§9 member 4's `debris_pool`: each material id's destroyed kg and J, in id order (air's row, always zero, too)."""
    pool, _ = grid.debris
    return record_member("debris_pool", [(i, kg, j) for i, (kg, j) in enumerate(zip(pool.kg, pool.j, strict=True))])


def _air_fill(grid: MaterialGrid) -> Hashed:
    """§9 member 4's `air_fill`: the air that filled destroyed cells, its kg then its J."""
    _, fill = grid.debris
    return record_member("air_fill", [(fill.kg, fill.j)])


def _regions(grid: MaterialGrid) -> Hashed:
    table = grid.regions
    rows = [(n, table[n].id, int(table[n].solid), footprint_digest(table[n].footprint)) for n in sorted(table)]
    return record_member("regions", rows)


# -- member 10: the fuel store (sim_core §9) ---------------------------------------------------------------------------

FUEL_TABLES = ("fuel_objects", "fuel_segments", "fuel_nodes")  # the registry's names; `fuel_contact` is derived
FUEL_STORE = "fuel_store"


def fuel_members(fuel: FuelSnapshot) -> tuple[tuple[str, Callable[[], Hashed]], ...]:
    """Member 10's parts in order, each with how to hash it: every column of the objects, segments and nodes tables,
    in their declared order, an array member named ``<table>.<column>``, then ``fuel_store``, a record of the object
    counter, the fuel surface and the store's version. An empty store has them all, so every world digests them."""
    t = fuel.tables
    columns = [
        (f"{table}.{name}", values)
        for table, cols in zip(FUEL_TABLES, (t.objects, t.segments, t.nodes), strict=True)
        for name, values in cols.items()
    ]
    parts: list[tuple[str, Callable[[], Hashed]]] = [(name, partial(array_member, name, v)) for name, v in columns]
    store = [(t.next_object_id, t.area_m2, fuel.version)]  # each as held: a forged type is refused (review Tr2)
    return (*parts, (FUEL_STORE, partial(record_member, FUEL_STORE, store)))
