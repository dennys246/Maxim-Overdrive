"""The intent log (`docs/design/sim_core.md` §14; record and header `boundaries.md` §6.2 and §6.3): its format, the
reader that turns a log's text into a header and validated tick batches, and the writer that logs a running
simulation.

A log is UTF-8 text, one c14n-1 document per line, each ending in a newline: the header first, then for each tick
from the header's ``first_tick`` its records in key order and one ``tick_digest`` line carrying that tick's digest
(§9). The simulation writes no log (§2): the host does, logging each batch before `Simulation.step` and the tick's
line after it. A tick line's ``status`` says how the tick ended:

- ``published``: the tick committed and reported; ``digest`` is its per-tick digest, in hex;
- ``unpublished``: the tick committed, but its publication raised, so no report and no digest came back (the
  simulation's rule, `Simulation.step`). Replay steps it and checks nothing for it; the next tick's digest covers
  the state it left, since every state member is in every tick's digest;
- ``rolled_back``: the step raised before its window committed, so the tick changed nothing. It is the log's last
  line: a host whose simulation raised stops logging, and replay steps the batch and expects the same raise.

A tick that raised names the exception's class (``raised``). A log may also end mid-tick, its last tick's records
with no tick line, when its process stopped during a step (an interrupt, a crash): the reader keeps those records
as the log's ``tail``, which replay reports and doesn't step, rather than refusing the log a bug report most needs.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.config import SimConfig
from simcore.core.converters import Choice, Digest, Flag, Opaque, WireName
from simcore.core.digest import canonical
from simcore.core.intents import LogRecord, read_record, record_document
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, ListOf, Nested, Real, Schema, Whole
from simcore.core.simulation import Simulation, TickReport
from simcore.core.tick_digest import SCHEME as TICK_SCHEME
from simcore.protocol.strict_json import decode

__all__ = [
    "INTENT_LOG",
    "STATUSES",
    "Header",
    "Log",
    "Recorder",
    "TickBatch",
    "encode_line",
    "read_log",
]

VOCABULARY = 0  # the record kinds log v0 carries: action vocabulary v0 (ignite, strike, douse) and imagine
MAX_LINE_BYTES = 2**20  # one line's budget: an imagined object's spec is its largest record
_INT = 2**31 - 1
_TICK_MAX = 2**53 - 1
STATUSES = ("published", "unpublished", "rolled_back")

# -- the header (boundaries.md §6.3, as O123 rules it for v0) ------------------------------------------------------

ENTRY = Schema((Field("name", WireName()), Field("version", Whole(0, _INT)), Field("digest", Digest())))
_CONFIG = Schema(
    (
        Field("tick_us", Whole(1, _TICK_MAX)),
        Field("physics_every", Whole(1, _INT)),
        Field("substep_refine", Whole(1, _INT)),
    )
)
_LAW = Schema(
    (
        Field("name", WireName()),
        Field("version", Whole(0, _INT)),
        Field("cadence", WireName()),  # compared with the simulation's identity, which names only real cadences
    )
)
# What the replay's machine is: a mismatch downgrades the replay and says so, never refuses (§6.3). None is unknown.
ENVIRONMENT = Schema(
    (
        Field("python", WireName()),
        Field("numpy", WireName()),
        Field("scipy", WireName()),
        Field("machine", WireName()),
        Field("cpu_features", Digest()),  # the sorted CPU features numpy dispatches on, as one digest
        Field("blas", WireName()),
        Field("blas_threads", Whole(1, 4096), nullable=True),
        Field("hash_seed", WireName(), nullable=True),
        Field("engine_sha", WireName(), nullable=True),
        Field("dirty", Flag(), nullable=True),
    )
)
# sem_stimuli.md §5's slots, reserved: typed now, null until the SEM half (step 5a) fills them (O123).
_SEM_CONSTANTS = Schema(
    (
        Field("k_tolerance", Real(lo=0.0)),
        Field("k_omega_error", Real(lo=0.0)),
        Field("event_byte_budget", Whole(1, _INT)),
        Field("max_cognition_divisor", Whole(1, _INT)),
        Field("max_emitters", Whole(1, _INT)),
        Field("refresh_and_clustering", Digest()),
        Field("cutoff_floors", Digest()),
    )
)
SEM_SLOTS = Schema(
    (
        Field("stimulus_schema_version", Whole(0, _INT), nullable=True),
        Field("bound_frame_version", Whole(0, _INT), nullable=True),
        Field("receipt_version", Whole(0, _INT), nullable=True),
        Field("vocabulary", Digest(), nullable=True),
        Field("rows", Digest(), nullable=True),  # rows by sorted name, with unit, site set and version
        Field("lanes", Digest(), nullable=True),
        Field("id_maps", Digest(), nullable=True),
        Field("constants", Nested(_SEM_CONSTANTS), nullable=True),
    )
)
EMPTY_SEM: Mapping[str, None] = MappingProxyType({f.name: None for f in SEM_SLOTS.fields})

# The header's world part: what a replay must be given exactly, or it is refused (a content mismatch). The rest,
# the session part and the environment, a replay reports.
WORLD_KEYS = (
    "scene", "dx_um", "config", "laws", "tick_digest", "registry", "content", "budget", "vocabulary", "protocol",
    "engine", "sem",
)  # fmt: skip
HEADER = Schema(
    (
        Field("scene", Nested(ENTRY)),
        Field("dx_um", Whole(1, _INT)),  # the grid spacing in whole micrometres
        Field("config", Nested(_CONFIG)),
        Field("laws", ListOf(Nested(_LAW), 64)),  # the law tuple, in order
        Field("tick_digest", WireName()),  # the per-tick digest's scheme
        Field("registry", Digest()),  # the field registry
        Field("content", ListOf(Nested(ENTRY), 64)),  # each data file by logical name, and the recipe set as one
        Field("budget", Digest()),  # the imagination budget
        Field("vocabulary", Whole(0, _INT)),
        Field("protocol", Whole(0, _INT)),
        Field("engine", WireName()),  # the engine build
        Field("sem", Nested(SEM_SLOTS)),
        Field("root_id", Opaque(64)),  # the log's root id: every segment of one session shares it
        Field("segment", Whole(0, _INT)),  # 0 from construction; each restore opens the next
        Field("first_tick", Whole(1, _TICK_MAX)),
        Field("environment", Nested(ENVIRONMENT)),
    )
)
# Held by others (a bug report carries a log); it records the simulation's ticks, so it isn't content (O123).
INTENT_LOG = Format("intent log", 0, HEADER, held_by_others=True, content=False)


@dataclass(frozen=True)
class Header:
    """A log's header, as ``INTENT_LOG`` reads it: build one with `Header.read` from a document."""

    doc: Mapping[str, object]

    @classmethod
    def read(cls, raw: object, what: str = "the intent log's header") -> Header:
        """``raw`` held to ``INTENT_LOG``, with the versions this reader knows checked by name: an unknown digest
        scheme or record vocabulary is ``bad_version``, as an unknown format version is."""
        doc = INTENT_LOG.read(raw, what)
        if doc["tick_digest"] != TICK_SCHEME:
            message = f"{what}: tick digests in {doc['tick_digest']}; this reader knows {TICK_SCHEME}"
            raise Refused(message, code=RefusalCode.BAD_VERSION, field="tick_digest")
        if doc["vocabulary"] != VOCABULARY:
            message = f"{what}: record vocabulary {doc['vocabulary']}; this reader knows {VOCABULARY}"
            raise Refused(message, code=RefusalCode.BAD_VERSION, field="vocabulary")
        return cls(doc)

    def document(self) -> dict[str, object]:
        """The header line's document, its version included."""
        return {**self.doc, "version": INTENT_LOG.version}

    @property
    def world(self) -> Mapping[str, object]:
        """The part a replay's inputs must match exactly (``WORLD_KEYS``)."""
        return MappingProxyType({k: self.doc[k] for k in WORLD_KEYS})

    @property
    def environment(self) -> Mapping[str, object]:
        return self.doc["environment"]  # type: ignore[return-value]  # the schema's Nested

    @property
    def first_tick(self) -> int:
        return self.doc["first_tick"]  # type: ignore[return-value]  # a Whole

    @property
    def config(self) -> SimConfig:
        values: Mapping[str, int] = self.doc["config"]  # type: ignore[assignment]  # the schema's Nested of Wholes
        return SimConfig(**values)


# -- lines ------------------------------------------------------------------------------------------------------------


def encode_line(doc: Mapping[str, object]) -> str:
    """One log line: ``doc`` in c14n-1 and a newline."""
    return canonical(doc) + "\n"


def tick_line(tick: int, status: str, digest: bytes | None, raised: str | None = None) -> dict[str, object]:
    hexed = None if digest is None else digest.hex()
    return {"kind": "tick_digest", "tick": tick, "status": status, "digest": hexed, "raised": raised}


_TICK = Schema(
    (
        Field("kind", Choice(("tick_digest",))),
        Field("tick", Whole(1, _TICK_MAX)),
        Field("status", Choice(STATUSES)),
        Field("digest", WireName(), nullable=True),
        Field("raised", WireName(), nullable=True),  # the exception's class, when the tick raised
    )
)


def _decoded(line: str, n: int) -> object:
    """A line's document, refused unless the line is its own c14n-1 text: one form per document, so two logs that
    say the same thing are the same bytes and a hand-edited line can't pass as written."""
    doc = decode(line, max_bytes=MAX_LINE_BYTES)
    try:
        same = canonical(doc) == line
    except TypeError:  # a value c14n-1 has no form for: not a line this format writes
        same = False
    if not same:
        raise Refused(f"line {n} is not in c14n-1 form", code=RefusalCode.BAD_SHAPE)
    return doc


def _digest(raw: object, status: str, raised: object, n: int) -> bytes | None:
    """A tick line's digest: 64 hex characters exactly when the tick published, and null otherwise; and the class of
    what it raised, exactly when it didn't publish."""
    if (raised is None) != (status == "published"):
        raise Refused(f"line {n}: a tick names what it raised exactly when it didn't publish", code=_ORDER)
    if status != "published":
        if raw is not None:
            raise Refused(f"line {n}: a {status} tick has no digest", code=RefusalCode.BAD_SHAPE, field="digest")
        return None
    text = raw if isinstance(raw, str) else ""
    if len(text) != 64 or text.strip("0123456789abcdef"):
        raise Refused(f"line {n}: a published tick's digest is 64 hex characters", code=RefusalCode.BAD_SHAPE)
    return bytes.fromhex(text)


# -- tick batches -----------------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class TickBatch:
    """One tick of a log: its records in key order, how the tick ended and, if it published, its digest. Built by the
    log reader, which holds each batch to the rules `Simulation.step` checks and to one (actor_id, seq) per log."""

    tick: int
    records: tuple[LogRecord, ...]
    status: str
    digest: bytes | None
    raised: str | None = None


@dataclass(frozen=True)
class Log:
    """A log as read: its header, its ticks, and ``tail``, the records of a tick it ends in the middle of."""

    header: Header
    batches: tuple[TickBatch, ...]
    tail: tuple[LogRecord, ...] = ()


class _Ticks:
    """The one rule for a log's ticks, which the reader and the writer share, so a writer can't log a batch its
    reader refuses: consecutive ticks from the header's first, each batch in key order within its tick, one
    (actor_id, seq) per log, and nothing after a rolled-back tick."""

    def __init__(self, header: Header) -> None:
        self._tick, self._tick_us = header.first_tick, header.config.tick_us
        self._intents: set[tuple[int, int]] = set()
        self.batches: list[TickBatch] = []

    def check(self, records: Sequence[LogRecord], where: Sequence[str]) -> None:
        """Refuse ``records`` as the next tick's batch, naming ``where[i]`` for record i, or change nothing."""
        if self.batches and self.batches[-1].status == "rolled_back":
            raise Refused(f"{where[0]}: the log ended with a rolled-back tick", code=_ORDER)
        intents: set[tuple[int, int]] = set()
        for i, record in enumerate(records):
            if not isinstance(record, LogRecord):
                raise TypeError(f"{where[i]}: a batch holds LogRecords, got {type(record).__name__}")
            if record.apply_tick != self._tick:
                raise Refused(f"{where[i]}: a record for tick {record.apply_tick} in tick {self._tick}", code=_ORDER)
            if record.apply_us >= self._tick_us:
                raise Refused(f"{where[i]}: apply_us {record.apply_us} is past its tick", code=RefusalCode.OUT_OF_RANGE)
            if i and record.key <= records[i - 1].key:
                raise Refused(f"{where[i]}: records out of key order (boundaries.md §6.2)", code=_ORDER)
            if record.intent in self._intents or record.intent in intents:
                raise Refused(f"{where[i]}: intent {record.intent} logged twice", code=RefusalCode.DUPLICATE_KEY)
            intents.add(record.intent)

    def close(self, records: Sequence[LogRecord], status: str, digest: bytes | None, raised: str | None) -> int:
        """End the next tick with ``records`` (already checked) and return the tick it was."""
        tick = self._tick
        self._intents.update(r.intent for r in records)
        self.batches.append(TickBatch(tick, tuple(records), status, digest, raised))
        self._tick += 1
        return tick

    @property
    def tick(self) -> int:
        return self._tick


_ORDER = RefusalCode.BAD_SHAPE  # a log whose lines are out of order is malformed


def read_log(text: str, what: str = "intent log") -> Log:
    """A log's text as its header and tick batches, or a Refused naming the first line at fault. Every line is
    decoded strictly, must be in c14n-1 form, and is held to its kind's reader and to the log's tick rule."""
    if not text.endswith("\n"):
        raise Refused(f"{what}: every line ends in a newline, the last one too", code=RefusalCode.BAD_SHAPE)
    lines = text[:-1].split("\n")
    header = Header.read(_decoded(lines[0], 1), f"{what} line 1 (the header)")
    ticks, records, where = _Ticks(header), [], []
    for n, line in enumerate(lines[1:], start=2):
        doc, here = _decoded(line, n), f"{what} line {n}"
        if not (isinstance(doc, dict) and doc.get("kind") == "tick_digest"):
            records.append(read_record(doc, here))
            where.append(here)
            continue
        tick = _TICK.read(doc, here)
        if tick["tick"] != ticks.tick:
            raise Refused(f"{here}: tick {tick['tick']} where tick {ticks.tick} was due", code=_ORDER)
        ticks.check(records, [*where, here])
        status: str = tick["status"]  # type: ignore[assignment]  # a Choice
        raised: str | None = tick["raised"]  # type: ignore[assignment]  # a nullable WireName
        ticks.close(records, status, _digest(tick["digest"], status, raised, n), raised)
        records, where = [], []
    if records:  # a tail is still held to the tick rule
        ticks.check(records, where)
    return Log(header, tuple(ticks.batches), tuple(records))


# -- the writer -------------------------------------------------------------------------------------------------------


class Recorder:
    """Steps one simulation and logs it: the header once, then each tick's records before its step and its tick line
    after (sim_core.md §14). ``sink`` takes each line's text; the host owns the file. Stepping goes through here only:
    a tick stepped around the recorder is a tick its log can't replay."""

    def __init__(self, simulation: Simulation, header: Header, *, sink: Callable[[str], None]) -> None:
        if header.first_tick != simulation.tick:
            raise Refused(
                f"a header for tick {header.first_tick} on a simulation at tick {simulation.tick}",
                code=RefusalCode.OUT_OF_RANGE,
            )
        if header.config != simulation.config:
            raise Refused("the header's truth constants are not the simulation's", code=RefusalCode.CONTENT_MISMATCH)
        self._sim, self._sink, self._ticks = simulation, sink, _Ticks(header)
        sink(encode_line(header.document()))

    def step(self, records: Iterable[LogRecord]) -> TickReport:
        """One tick, logged. A batch the log's reader would refuse is refused here, before anything is logged or
        stepped. A step that raises logs how its tick ended and the exception's class, then raises; after a
        rolled-back tick the log is closed."""
        batch = tuple(records)
        self._ticks.check(batch, [f"record {i}" for i in range(len(batch))] or ["the batch"])
        for record in batch:
            self._sink(encode_line(record_document(record)))
        tick = self._sim.tick
        try:
            report = self._sim.step(batch)
        except Exception as exc:  # logged, then raised; an interrupt isn't an Exception, so its tick ends the log
            status, raised = ("unpublished" if self._sim.tick != tick else "rolled_back"), type(exc).__name__
            self._sink(encode_line(tick_line(self._ticks.close(batch, status, None, raised), status, None, raised)))
            raise
        done = self._ticks.close(batch, "published", report.digest, None)
        self._sink(encode_line(tick_line(done, "published", report.digest)))
        return report
