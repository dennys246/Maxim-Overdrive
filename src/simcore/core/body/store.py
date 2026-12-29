"""The bodies (`sim_core.md` §2's `Bodies`; `tile_and_client.md` §2.2; `bodies.md` §2): one row per actor with a
body, its motion state, and ``last_actor_id``.

A row holds the actor table's columns but ``held``, which the item table decides (`bodies.md` §5.2), and everything
that decides a later tick: a held direction, a path's waypoints and target, and the ``cause`` of the intent driving it
(the efference copy, tile §3.1). Rows run in ascending ``actor_id``. The table changes only through a draft that
`Simulation` commits after the tick's window has, as `simcore.core.items` does; its writers are the applier's join,
leave and body acts and the motion step (`boundaries.md` §6.4).

`Points` holds the ``body_points`` fields (`sem_stimuli.md` §3.1): each registered need's stores, effectors and plant
inputs, one array per actor over its site set's points, behind the store's own window (`PointsDraft`).
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass, replace
from types import MappingProxyType

import numpy as np
import numpy.typing as npt

from simcore.core.fields import APPLIER, LOADER, STORE, FieldSpec
from simcore.core.writers import UndeclaredRead, UndeclaredWriter, holds

IDLE, HELD, PATH = 0, 1, 2  # `motion` (tile §2.2)
NO_PATH, WALKING, ARRIVED, BLOCKED = 0, 1, 2, 3  # `path_state`
FACING_SCALE = 1000  # facing is a unit vector times 1000 (tile §2.2)
U16 = 2**16

Point2 = tuple[int, int]


@dataclass(frozen=True)
class Body:
    """One actor's body. ``archetype`` and ``posture`` are 1-based, into the world's archetype list (by name) and
    that archetype's postures; ``facing`` is set from movement and kept when stopped; ``gaze`` is yaw and pitch from
    ``facing`` in milliradians; ``path_version`` wraps at 2¹⁶, as ``appearance_version`` does, which starts at 1."""

    actor_id: int
    archetype: int
    body_key: str
    pos_mm: tuple[int, int, int]
    facing: Point2
    gaze: Point2
    posture: int
    motion: int
    path_state: int
    path_version: int
    appearance_version: int
    skin_lab: tuple[int, int, int]
    clothing_lab: tuple[int, int, int]
    held_dir: Point2 | None = None  # the canonical direction a `move` holds (tile §2.3)
    waypoints: tuple[Point2, ...] = ()  # a path's remaining waypoints, the last its target or the node nearest it
    cause: tuple[int, int] | None = None  # the (actor_id, seq) of the intent driving the motion (tile §3.1)
    replanned: bool = False  # the motion step replanned this path once; a second block leaves it blocked (tile §2.3)
    failed: bool = False  # its agent failed and hasn't readied since: halted, its acts refused (O224 R2)


class BodiesDraft:
    """The bodies as the open window's writers change them. Only `Bodies.draft` makes one."""

    def __init__(self, rows: Mapping[int, Body], last_actor_id: int) -> None:
        self.rows = dict(rows)
        self.last_actor_id = last_actor_id

    def set(self, body: Body, **changes: object) -> Body:
        new = replace(body, **changes)  # type: ignore[arg-type]  # the fields are Body's
        self.rows[body.actor_id] = new
        return new


class Bodies:
    """The bodies at rest: read-only rows by ``actor_id`` and ``last_actor_id``, which a join raises to its id, applied
    or refused, and which seeds the host's id counter at construction and restore (boundaries.md §6.2). ``version``
    counts the windows that changed either, the key their digest member is rehashed on (sim_core §9)."""

    def __init__(self, rows: Mapping[int, Body] | None = None, *, last_actor_id: int = 0) -> None:
        self._rows: Mapping[int, Body] = MappingProxyType(dict(sorted((rows or {}).items())))
        self._last, self._version = last_actor_id, 0

    @property
    def rows(self) -> Mapping[int, Body]:
        return self._rows

    @property
    def last_actor_id(self) -> int:
        return self._last

    @property
    def version(self) -> int:
        return self._version

    def draft(self) -> BodiesDraft:
        return BodiesDraft(self._rows, self._last)

    def commit(self, draft: BodiesDraft) -> None:
        rows = dict(sorted(draft.rows.items()))
        if (rows, draft.last_actor_id) != (dict(self._rows), self._last):
            self._rows, self._last = MappingProxyType(rows), draft.last_actor_id
            self._version += 1


# -- the body_points fields (sem_stimuli.md §3.1; sim_core.md §2, §6) -------------------------------------------------


@dataclass(frozen=True)
class BodyField:
    """A body law's ``body_points`` field (`bodies.md` §8.2) and the site set its rows run over: what a need's exchange
    may target, and the registry's entry for it."""

    spec: FieldSpec
    site_set: str

    @property
    def law(self) -> str:
        """The body law that writes it, the first of its writers: the one that lands an exchange into it."""
        return self.spec.writers[0]


class StoreBoundExceeded(RuntimeError):
    """A law left a body store outside its physical bounds: an engine error (bodies.md §8.2), which rolls the tick
    back. A file the gates accept can still reach it: on the skin until the evaporative cap lands (O288), and on a
    need's store until registration refuses effector ranges beyond cited physiological capacity and couplings below it
    (O289; Known gaps an-accepted-warmth-file-can-heat-the-core-past-its-bound and
    an-accepted-warmth-file-can-cut-the-core-off-from-the-skin). A body past survivable limits is the viability law's
    outcome, never this bound (bodies.md §8.1)."""


class SkinBoundExceeded(StoreBoundExceeded):
    """Tissue's skin left its valid range (`tissue_temperature`'s, sem_stimuli.md §2.2; ``tissue.SKIN_TOP_K``): its
    own type, so a red gate on the skin is never held by a need store's breach (delta 2 Physics D2-6)."""


# The body laws' fields (sem_stimuli.md §7.1: the store owns tissue's state), in their laws' tuple order. Tissue's
# skin node: K per `skin` point, saved and digested, perceivable as `tissue_temperature` (sem_stimuli.md §2.2; one node
# per point under-reads the surface, Known gap tissue-temperature-reads-a-slow-skin-node). Its writers are its law and
# the save's loader; a join writes none of it (boundaries.md §6.4), so the law makes a joiner's row
# (`PointsDraft.create`).
# The `bodies` ledger's terms (bodies.md §8.2, O277 C5; sem_stimuli.md §3.1's line), J, signed, per body: each is
# booked by the law that moves the heat, as it moves it, and a tick's report carries what was booked in it (derived,
# never saved). Heat inside a body (perfusion, an exchange in flight) is held, not booked. ``join`` is the skin's heat
# above 0 °C, the world's reference (`heat.heat_energy_j`), when its steady solve makes it; ``irradiance`` is unfunded
# until 6.1b (O274).
LEDGER_TERMS = ("evaporation", "irradiance", "join", "metabolic", "reservoir")
TISSUE_LAW = "tissue"
SKIN = "tissue.skin"


BODY_FIELDS = (
    BodyField(
        FieldSpec(SKIN, "float64", "K", "body_points", True, True, (TISSUE_LAW, LOADER), perceivable=True), "skin"
    ),
)


def _frozen(values: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    out = np.array(values, dtype=np.float64)
    out.flags.writeable = False
    return out


class Points:
    """The ``body_points`` fields at rest: per field, per ``actor_id``, a read-only float64 array over its site set's
    points (one for a whole-body store), in registry order and ascending ``actor_id``. ``versions`` counts, per
    field, the windows that changed it: the key digest member 8 is rehashed on (sim_core.md §9). Readers get these
    arrays themselves, never a copy (A3-S4)."""

    def __init__(self, values: Mapping[str, Mapping[int, npt.NDArray[np.float64]]] | None = None) -> None:
        given = values or {}
        self._values: Mapping[str, Mapping[int, npt.NDArray[np.float64]]] = MappingProxyType(
            {f: MappingProxyType({a: _frozen(v) for a, v in sorted(rows.items())}) for f, rows in given.items()}
        )
        self._versions: dict[str, int] = dict.fromkeys(self._values, 0)

    @property
    def values(self) -> Mapping[str, Mapping[int, npt.NDArray[np.float64]]]:
        return self._values

    def version(self, field: str) -> int:
        return self._versions[field]

    def actors(self) -> tuple[int, ...]:
        return tuple(sorted({a for rows in self._values.values() for a in rows}))

    def read(self, field: str, actor_id: int) -> npt.NDArray[np.float64]:
        return self._values[field][actor_id]

    def draft(self, writers: Mapping[str, tuple[str, ...]], *, bodies: BodiesDraft) -> PointsDraft:
        """A draft the window's writers change. ``writers`` is each field's declared writers in the assembled
        registry (sim_core.md §6), the only registry the draft's gate consults; ``bodies`` the tick's body rows."""
        return PointsDraft(self._values, writers, bodies=bodies)

    def commit(self, draft: PointsDraft) -> None:
        """Make the draft the state, bumping the version of each field it changed; the window checked it first
        (`PointsDraft.check`), so a refused draft never reaches here."""
        given = draft.found().rows
        changed = {f for f, rows in given.items() if not _same(rows, self._values.get(f, {}))}
        if not changed:
            return
        self._values = MappingProxyType(
            {f: MappingProxyType({a: _frozen(v) for a, v in sorted(rows.items())}) for f, rows in given.items()}
        )
        for f in changed:
            self._versions[f] = self._versions.get(f, 0) + 1


def _same(a: Mapping[int, npt.NDArray[np.float64]], b: Mapping[int, npt.NDArray[np.float64]]) -> bool:
    """Equal bytes, as the digest reads them: ``-0.0`` is not ``0.0`` there, nor one NaN another."""
    return a.keys() == b.keys() and all(a[k].shape == b[k].shape and a[k].tobytes() == b[k].tobytes() for k in a)


@dataclass(frozen=True)
class Found:
    """`PointsDraft.found`'s view: each field's rows as they stood when it was taken, read-only."""

    rows: Mapping[str, Mapping[int, npt.NDArray[np.float64]]]
    archetypes: Mapping[int, int]

    def actors(self) -> tuple[int, ...]:
        return tuple(sorted({a for rows in self.rows.values() for a in rows}))

    def read(self, field: str, actor_id: int) -> npt.NDArray[np.float64]:
        return self.rows[field][actor_id]

    def has(self, field: str, actor_id: int) -> bool:
        return actor_id in self.rows[field]

    def archetype(self, actor_id: int) -> int:
        return self.archetypes[actor_id]


class PointsDraft:
    """The ``body_points`` fields as one tick's window changes them (the store's own window, sem_stimuli.md §7.1). A
    join adds an actor's rows and a leave removes them (the applier's stage 2, boundaries.md §6.4); a law writes only
    inside `narrow`, which the holder of the store token opens for one law at a time, and only the fields the
    registry declares that law a writer of. Every other array it hands out is read-only. A field the applier doesn't
    write (a body law's, such as tissue's skin) gets a joiner's row from its law, at step 3 of the join tick
    (`create`); `check`, the window's last step, refuses one that leaves the fields over different actors.
    ``bodies`` is the tick's body rows, live, so a law reads a joiner's archetype as its join set it."""

    def __init__(
        self,
        values: Mapping[str, Mapping[int, npt.NDArray[np.float64]]],
        writers: Mapping[str, tuple[str, ...]],
        *,
        bodies: BodiesDraft,
    ) -> None:
        self._rows: dict[str, dict[int, npt.NDArray[np.float64]]] = {f: dict(r) for f, r in values.items()}
        for f in writers:
            self._rows.setdefault(f, {})
        self._writers = MappingProxyType(dict(writers))
        self._bodies = bodies
        self._narrowed: str | None = None
        self._reads: frozenset[str] = frozenset()  # the narrowed law's store_reads (O269)
        self._handed: dict[tuple[str, int], npt.NDArray[np.float64]] = {}
        self.booked: dict[int, dict[str, float]] = {}  # the tick's `bodies` ledger terms, by actor then term

    def add(self, actor_id: int, values: Mapping[str, npt.NDArray[np.float64]], *, joined_j: float) -> None:
        """A joined actor's rows, one per field the applier writes: a join's stage 2 (boundaries.md §6.4); and the
        heat they bring, ``joined_j``, booked as the `bodies` ledger's `join` (bodies.md §8.2, O277 amendment 7)."""
        joined = {f for f in self._rows if APPLIER in self._writers.get(f, ())}
        if set(values) != joined:
            missing, extra = sorted(joined - set(values)), sorted(set(values) - joined)
            raise ValueError(f"a join sets every field the applier writes once: missing {missing}, unknown {extra}")
        for f, v in values.items():
            self._rows[f][actor_id] = _frozen(v)
        terms = self.booked.setdefault(actor_id, {})
        terms["join"] = terms.get("join", 0.0) + joined_j

    def remove(self, actor_id: int) -> None:
        """A leaver's rows go with its body (boundaries.md §6.4)."""
        for rows in self._rows.values():
            rows.pop(actor_id, None)

    def actors(self) -> tuple[int, ...]:
        return tuple(sorted({a for rows in self._rows.values() for a in rows}))

    def read(self, field: str, actor_id: int) -> npt.NDArray[np.float64]:
        """``field``'s row for ``actor_id``, read-only: while narrowed, only a field the law's ``store_reads``
        declare (O269)."""
        self._check_read(field)
        return self._rows[field][actor_id]

    def has(self, field: str, actor_id: int) -> bool:
        return actor_id in self._rows[field]

    def archetype(self, actor_id: int) -> int:
        return self._bodies.rows[actor_id].archetype

    def check(self) -> None:
        """Refuse a window that leaves the fields over different actors: run inside the window, before anything
        commits, so the refusal rolls the whole tick back rather than tearing it (code round AD-2)."""
        actors = {f: set(rows) for f, rows in self._rows.items()}
        if len({frozenset(a) for a in actors.values()}) > 1:
            raise ValueError(f"a window left body_points fields over different actors: {actors}")

    def found(self) -> Found:
        """The store as the tick's per-tick laws find it (sem_stimuli.md §4.1, O263 R1): taken after step 1's joins and
        leaves, before any law writes, so a body that was there reads its rows as the tick began and a joiner its
        rows as its join set them, whatever order the laws then run in. Every row is read-only and `writable` hands
        out a copy, so the view is the rows themselves, not a copy of them."""
        if self._narrowed is not None:  # a law reads only through `read`, held to its store_reads (delta EX-6)
            raise UndeclaredRead(f"{self._narrowed} takes the store's rows through read(), which its store_reads gate")
        archetypes = MappingProxyType({a: b.archetype for a, b in sorted(self._bodies.rows.items())})
        return Found({f: MappingProxyType(dict(rows)) for f, rows in self._rows.items()}, archetypes)

    @contextmanager
    def narrow(self, token: object, writer: str, *, reads: Iterable[str]) -> Iterator[None]:
        """Narrow the store to ``writer`` for the block, reading only ``reads``, its ``store_reads``: only the store
        token's holder may (O195, O269)."""
        if not holds(token, STORE):
            raise UndeclaredWriter("the body store is narrowed by the store token's holder only (O195)")
        if self._narrowed is not None:
            raise UndeclaredWriter("the store is narrowed already: one writer at a time")
        self._narrowed, self._reads = writer, frozenset(reads)
        try:
            yield
        finally:
            self._narrowed, self._reads = None, frozenset()
            for array in self._handed.values():  # a law keeps no writable array past its step (sim_core.md §5)
                array.flags.writeable = False
            self._handed.clear()

    def writable(self, field: str, actor_id: int) -> npt.NDArray[np.float64]:
        """``field``'s row for ``actor_id``, writable, for the narrowed writer if the registry declares it one: one
        array per row and narrowing, so a second ask is handed the first array and no write is lost. It hands out the
        row as it stands, so it is a read too, of a field the writer's ``store_reads`` must declare (O269)."""
        self._check_writer(field)
        self._check_read(field)
        if (field, actor_id) not in self._handed:
            array = np.array(self._rows[field][actor_id], dtype=np.float64)
            self._rows[field][actor_id] = self._handed[field, actor_id] = array
        return self._handed[field, actor_id]

    def create(self, field: str, actor_id: int, points: int) -> npt.NDArray[np.float64]:
        """A joiner's row of ``field``, made by the field's narrowed writer, writable and zero until it writes: only
        for an actor whose body the tick holds and who has no row of it yet."""
        self._check_writer(field)
        if actor_id not in self._bodies.rows or actor_id in self._rows[field]:
            raise ValueError(f"{self._narrowed} makes a row of {field!r} only for a joiner, not actor {actor_id}")
        self._rows[field][actor_id] = self._handed[field, actor_id] = np.zeros(points, dtype=np.float64)
        return self._handed[field, actor_id]

    def book(self, term: str, actor_id: int, joules: float) -> None:
        """A signed term of the `bodies` ledger for ``actor_id``, booked by the narrowed law as it moves the heat."""
        if self._narrowed is None:
            raise UndeclaredWriter("only a narrowed store law books the bodies ledger (bodies.md §8.2)")
        if term not in LEDGER_TERMS:
            raise ValueError(f"{self._narrowed} books {term!r}, which is no term of the bodies ledger {LEDGER_TERMS}")
        terms = self.booked.setdefault(actor_id, {})
        terms[term] = terms.get(term, 0.0) + joules

    def _check_read(self, field: str) -> None:
        if self._narrowed is not None and field not in self._reads:
            raise UndeclaredRead(f"{self._narrowed} read {field!r}, which its store_reads don't declare (O269)")

    def _check_writer(self, field: str) -> None:
        if self._narrowed is None or self._narrowed not in self._writers.get(field, ()):
            raise UndeclaredWriter(f"{self._narrowed!r} is not a declared writer of {field!r} (sim_core.md §6)")
