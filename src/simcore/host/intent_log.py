"""The intent log (`docs/design/sim_core.md` §14; record and header `boundaries.md` §6.2 and §6.3): its format, the
reader that turns a log's text into a header and validated tick batches, and the one way a logged tick is stepped
(`step_tick`), which the writer (`recorder.Recorder`) and replay share, so the two classify a tick's ending alike.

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

A tick that raised names the exception's class (``raised``, a wire name, `raised_name`). A log may also end
mid-tick, its last tick's records with no tick line, when its process stopped during a step (an interrupt, a
crash): the reader keeps those records as the log's ``tail``, which replay reports and doesn't step, rather than
refusing the log a bug report most needs.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import partial
from types import MappingProxyType

from simcore.core.config import SimConfig
from simcore.core.converters import Digest, Flag, Opaque, WireName
from simcore.core.digest import canonical
from simcore.core.intents import LogRecord, read_record, record_document
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, ListOf, Nested, Real, Schema, Whole
from simcore.core.simulation import Simulation, TickReport
from simcore.core.tick_digest import SCHEME as TICK_SCHEME
from simcore.host.intent_log_v0 import TICK_V0, from_v0, to_v0
from simcore.host.lane_chains import NO_LANES, Chains, LaneLine
from simcore.protocol.messages import PROTOCOL
from simcore.protocol.strict_json import decode

__all__ = [
    "INTENT_LOG",
    "STATUSES",
    "TICK_MAX",
    "Ending",
    "Header",
    "Log",
    "TickBatch",
    "TickRaised",
    "TickRule",
    "encode_line",
    "raised_name",
    "read_log",
    "step_tick",
    "world_of",
]

VOCABULARY = 0  # the record kinds log v0 carries: action vocabulary v0 (ignite, strike, douse) and imagine
MAX_LINE_BYTES = 2**20  # one line's budget: an imagined object's spec is its largest record
_INT = 2**31 - 1
TICK_MAX = 2**53 - 1
STATUSES = ("published", "unpublished", "rolled_back")

# -- the header (boundaries.md §6.3, as O123 rules it for v0) ------------------------------------------------------

ENTRY = Schema((Field("name", WireName()), Field("version", Whole(0, _INT)), Field("digest", Digest())))
_CONFIG = Schema(
    (
        Field("tick_us", Whole(1, TICK_MAX)),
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
        Field("os", WireName()),  # the OS and its maths libraries' release: Accelerate's on macOS, glibc's on Linux
        Field("cpu_features", Digest()),  # the sorted CPU features numpy dispatches on, as one digest
        Field("blas", WireName()),
        Field("blas_threads", Whole(1, 4096), nullable=True),
        Field("hash_seed", WireName(), nullable=True),
        Field("engine_sha", WireName(), nullable=True),
        Field("dirty", Flag(), nullable=True),
    )
)
# boundaries.md §6.3's SEM stimulus slots. They are their own part, carried and reported, never in the world part:
# sem_stimuli.md §5 compares them lane by lane, so adding a row isn't a mismatch (step 6c review BF1; owner,
# 2026-12-07). v1 fills `lanes` from the world's rows, null without any (O191); the rest stay null until the agent line.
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
MAX_LANES = 1024  # a header's lane entries: each well under 1 KiB, so the header stays within a line's budget
_PRODUCER = Schema((Field("law", WireName()), Field("version", Whole(0, _INT))))
LANE = Schema(
    (
        Field("name", WireName()),
        Field("derivation_version", Whole(0, _INT)),
        Field("producers", ListOf(Nested(_PRODUCER), 64)),  # sorted (law, version) pairs: the closure upstream
    )
)
SEM_SLOTS = Schema(
    (
        Field("stimulus_schema_version", Whole(0, _INT), nullable=True),
        Field("bound_frame_version", Whole(0, _INT), nullable=True),
        Field("receipt_version", Whole(0, _INT), nullable=True),
        Field("binding_vocabulary", Digest(), nullable=True),
        Field("rows", Digest(), nullable=True),  # rows by sorted name, with unit, site set and version
        Field("lanes", ListOf(Nested(LANE), MAX_LANES), nullable=True),  # each row lane's key, in name order
        Field("id_maps", Digest(), nullable=True),
        Field("constants", Nested(_SEM_CONSTANTS), nullable=True),
    )
)
EMPTY_SEM: Mapping[str, None] = MappingProxyType({f.name: None for f in SEM_SLOTS.fields})

# The header's world part: what a replay must be given exactly, or it is refused (a content mismatch). The rest,
# the SEM slots, the session part and the environment, a replay reports. The engine's build is the environment's
# engine_sha, not a world entry (step 6c review A4; owner, 2026-12-07).
WORLD_KEYS = (
    "scene", "dx_um", "config", "laws", "tick_digest", "registry", "content", "budget", "vocabulary", "protocol",
)  # fmt: skip
# The environment entries that change a run's bits: a replay promises equal digests only where all of them match.
BIT_ENTRIES = ("machine", "os", "numpy", "scipy", "blas", "cpu_features")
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
        Field("sem", Nested(SEM_SLOTS)),
        Field("root_id", Opaque(64)),  # the log's root id: every segment of one session shares it
        Field("segment", Whole(0, _INT)),  # 0 from construction; each restore opens the next
        Field("first_tick", Whole(1, TICK_MAX)),
        Field("environment", Nested(ENVIRONMENT)),
    )
)
# Held by others (a bug report carries a log); it records the simulation's ticks, so it isn't content (O123).
INTENT_LOG = Format("intent log", 1, HEADER, held_by_others=True, content=False, migrations={0: from_v0})


@dataclass(frozen=True)
class Header:
    """A log's header, as ``INTENT_LOG`` reads it: build one with `Header.read` from a document."""

    doc: Mapping[str, object]

    @classmethod
    def read(cls, raw: object, what: str = "the intent log's header") -> Header:
        """``raw`` held to ``INTENT_LOG``, with the versions this reader knows checked by name: an unknown digest
        scheme, record vocabulary or protocol is ``bad_version``, as an unknown format version is."""
        doc = INTENT_LOG.read(raw, what)
        for name, known in (("tick_digest", TICK_SCHEME), ("vocabulary", VOCABULARY), ("protocol", PROTOCOL)):
            if doc[name] != known:
                message = f"{what}: {name} {doc[name]}; this reader knows {known}"
                raise Refused(message, code=RefusalCode.BAD_VERSION, field=name)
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
    def sem(self) -> Mapping[str, object]:
        return self.doc["sem"]  # type: ignore[return-value]  # the schema's Nested

    @property
    def lanes(self) -> tuple[str, ...]:
        """The names of the row lanes the header lists, in its order: none when its ``lanes`` slot is null."""
        entries: tuple[Mapping[str, object], ...] = self.sem["lanes"] or ()  # type: ignore[assignment]  # a ListOf
        return tuple(str(e["name"]) for e in entries)

    @property
    def first_tick(self) -> int:
        return self.doc["first_tick"]  # type: ignore[return-value]  # a Whole

    @property
    def config(self) -> SimConfig:
        values: Mapping[str, int] = self.doc["config"]  # type: ignore[assignment]  # the schema's Nested of Wholes
        return SimConfig(**values)


def sem_of(simulation: Simulation) -> dict[str, object]:
    """The SEM slots of a log of ``simulation``: its row lanes' keys, null without any; the rest null (O191)."""
    lanes = [key.document() for key in simulation.lanes]
    return {**EMPTY_SEM, "lanes": lanes or None}


def world_of(simulation: Simulation) -> dict[str, object]:
    """The world part (``WORLD_KEYS``) of a log of ``simulation``: its identity (`Simulation.identity`, which only a
    simulation built from its documents has) and the vocabulary and protocol this log is written in."""
    return {**simulation.identity, "vocabulary": VOCABULARY, "protocol": PROTOCOL}


# -- lines ------------------------------------------------------------------------------------------------------------


def encode_line(doc: Mapping[str, object]) -> str:
    """One log line: ``doc`` in c14n-1 and a newline."""
    return canonical(doc) + "\n"


def tick_line(
    tick: int, status: str, digest: bytes | None, raised: str | None = None, lanes: LaneLine = NO_LANES
) -> dict[str, object]:
    """A tick line's document (§14): hashes in lowercase hex, ``lane_chains`` as ``{name, chain}`` in header order."""
    chains = None if lanes.lane_chains is None else [{"name": n, "chain": c.hex()} for n, c in lanes.lane_chains]
    return {
        "kind": "tick_digest",
        "tick": tick,
        "status": status,
        "digest": None if digest is None else digest.hex(),
        "raised": raised,
        "lanes": None if lanes.lanes is None else lanes.lanes.hex(),
        "lane_chains": chains,
    }


_CHAIN = Schema((Field("name", WireName()), Field("chain", WireName())))
_TICK = Schema(
    (
        *TICK_V0.fields,
        Field("lanes", WireName(), nullable=True),  # the combined hash, in hex
        Field("lane_chains", ListOf(Nested(_CHAIN), MAX_LANES), nullable=True),
    )
)


def _decoded(line: str) -> object:
    """A line's document, refused unless the line is its own c14n-1 text: one form per document, so two logs that
    say the same thing are the same bytes and a hand-edited line can't pass as written."""
    doc = decode(line, max_bytes=MAX_LINE_BYTES)  # every value decode takes, c14n-1 has a form for
    if canonical(doc) != line:
        raise Refused("not in c14n-1 form", code=RefusalCode.BAD_SHAPE)
    return doc


def _hex32(raw: object, what: str) -> bytes:
    text = raw if isinstance(raw, str) else ""
    if len(text) != 64 or text.strip("0123456789abcdef"):
        raise Refused(f"{what} is 64 lowercase hex characters", code=RefusalCode.BAD_SHAPE)
    return bytes.fromhex(text)


def _lane_line(tick: Mapping[str, object]) -> LaneLine:
    """A tick line's lane members as bytes, each hash 64 lowercase hex characters; where they may be is `Chains`'."""
    lanes = None if tick["lanes"] is None else _hex32(tick["lanes"], "a tick line's lanes")
    raw: tuple[Mapping[str, object], ...] | None = tick["lane_chains"]  # type: ignore[assignment]  # a ListOf
    if raw is None:
        return LaneLine(lanes)
    chains = tuple((str(c["name"]), _hex32(c["chain"], f"lane {c['name']}'s chain")) for c in raw)
    return LaneLine(lanes, chains)


def _digest(raw: object, status: str, raised: object) -> bytes | None:
    """A tick line's digest: 64 hex characters exactly when the tick published, and null otherwise; and the class of
    what it raised, exactly when it didn't publish."""
    if (raised is None) != (status == "published"):
        raise Refused("a tick names what it raised exactly when it didn't publish", code=_ORDER)
    if status != "published":
        if raw is not None:
            raise Refused(f"a {status} tick has no digest", code=RefusalCode.BAD_SHAPE, field="digest")
        return None
    return _hex32(raw, "a published tick's digest")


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
    lanes: LaneLine = NO_LANES


@dataclass(frozen=True)
class Log:
    """A log as read: its header, its ticks, and ``tail``, the records of a tick it ends in the middle of."""

    header: Header
    batches: tuple[TickBatch, ...]
    tail: tuple[LogRecord, ...] = ()


class TickRule:
    """The one rule for a log's ticks, which the reader and the writer share, so a writer can't log a batch its
    reader refuses: consecutive ticks from the header's first, each batch in key order within its tick, one
    (actor_id, seq) per log, and nothing after a rolled-back tick."""

    def __init__(self, header: Header) -> None:
        self.header = header
        self._tick, self._tick_us = header.first_tick, header.config.tick_us
        self._intents: set[tuple[int, int]] = set()
        self._chains = Chains(header.lanes)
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

    def close(
        self, records: Sequence[LogRecord], ending: Ending, lanes: LaneLine = NO_LANES
    ) -> int:  # fmt: skip
        """End the next tick with ``records`` (already checked), as ``ending`` and with ``lanes`` where the chain rule
        puts them (`Chains.placed`), and return the tick it was."""
        tick = self._tick
        self._chains.placed(tick, ending.status, lanes)
        self._intents.update(r.intent for r in records)
        self.batches.append(TickBatch(tick, tuple(records), ending.status, ending.digest, ending.raised, lanes))
        self._tick += 1
        return tick

    @property
    def tick(self) -> int:
        return self._tick


_ORDER = RefusalCode.BAD_SHAPE  # a log whose lines are out of order is malformed


def _lines(text: str) -> Iterator[str]:
    """``text``'s lines, each without its newline, one at a time: nothing is split ahead of the line being read, so a
    log refused at line 1 costs line 1 (step 6c review, Trust S2)."""
    start = 0
    while start < len(text):
        end = text.index("\n", start)  # the text ends in a newline, so every line has one
        yield text[start:end]
        start = end + 1


def _at[T](here: str, read: Callable[[], T]) -> T:
    """``read()``, with any refusal it raises named by ``here`` (its line), keeping its code and field."""
    try:
        return read()
    except Refused as refused:
        if str(refused).startswith(here):
            raise
        raise Refused(f"{here}: {refused}", code=refused.code, field=refused.field) from None


def _record(doc: object, line: str, here: str) -> LogRecord:
    """A record line read, refused unless it is the one line its record writes: a value of another type that its
    reader converts (``20000`` for ``20000.0``) is a second form of one record (step 6c review, Trust N1)."""
    record = read_record(doc, here)
    if encode_line(record_document(record)) != line + "\n":
        raise Refused(f"{here}: not the line its record writes", code=RefusalCode.BAD_SHAPE)
    return record


def read_log(text: str, what: str = "intent log") -> Log:
    """A log's text as its header and tick batches, or a Refused naming the first line at fault. Every line is
    decoded strictly, must be in c14n-1 form and be the one line its value writes, and is held to its kind's reader
    and to the log's tick rule."""
    if not text.endswith("\n"):
        last = f"{what} line {text.count(chr(10)) + 1}"
        raise Refused(f"{last}: every line ends in a newline, the last one too", code=RefusalCode.BAD_SHAPE)
    lines = _lines(text)
    first = next(lines)
    raw = _at(f"{what} line 1", partial(_decoded, first))
    header = _at(f"{what} line 1", lambda: Header.read(raw, "the header"))
    v0 = isinstance(raw, dict) and raw.get("version") == 0  # each line in its own version's one form
    if encode_line(to_v0(header.document()) if v0 else header.document()) != first + "\n":
        raise Refused(f"{what} line 1: not the line its header writes", code=RefusalCode.BAD_SHAPE)
    ticks, records, where = TickRule(header), list[LogRecord](), list[str]()
    tick_schema = TICK_V0 if v0 else _TICK
    for n, line in enumerate(lines, start=2):
        here = f"{what} line {n}"
        doc = _at(here, partial(_decoded, line))
        if not (isinstance(doc, dict) and doc.get("kind") == "tick_digest"):
            records.append(_at(here, partial(_record, doc, line, here)))
            where.append(here)
            continue
        _at(here, partial(_close, ticks, tick_schema, doc, records, [*where, here]))
        records, where = [], []
    if records:  # a tail is still held to the tick rule
        ticks.check(records, where)
    return Log(header, tuple(ticks.batches), tuple(records))


def _close(ticks: TickRule, schema: Schema, doc: object, records: list[LogRecord], where: list[str]) -> None:
    """End the due tick with ``records`` from its tick line ``doc``, read by its log version's ``schema``: a v0 line
    has no lane members, and gains null ones."""
    tick = {"lanes": None, "lane_chains": None, **schema.read(doc, "its tick line")}
    if tick["tick"] != ticks.tick:
        raise Refused(f"tick {tick['tick']} where tick {ticks.tick} was due", code=_ORDER)
    ticks.check(records, where)
    status: str = tick["status"]  # type: ignore[assignment]  # a Choice
    raised: str | None = tick["raised"]  # type: ignore[assignment]  # a nullable WireName
    ending = Ending(status, _digest(tick["digest"], status, raised), raised)
    ticks.close(records, ending, _lane_line(tick))


# -- stepping a logged tick -------------------------------------------------------------------------------------------


def raised_name(exc: BaseException) -> str:
    """An exception's class as a tick line names it: its ``__name__``, as a wire name (printable ASCII, no ``:``, at
    most 64 characters) with no character c14n escapes (``"``, ``\\``), so the log a crash leaves is one its own reader
    takes, within the writer's bound on a tick line (step 6c review, Wire S2; delta round, Wire D1)."""
    name = "".join(c if 0x21 <= ord(c) <= 0x7E and c not in ':"\\' else "_" for c in type(exc).__name__)
    return name[:64] or "_"


@dataclass(frozen=True)
class Ending:
    """How a tick ended, as its tick line says: its status, its digest when it published, and the class of what it
    raised when it didn't."""

    status: str
    digest: bytes | None
    raised: str | None = None


class TickRaised(Exception):
    """A logged tick's step raised: ``ending`` says how the tick ended, and ``error`` is what it raised, which the
    recorder logs and raises again and replay compares with the log."""

    def __init__(self, ending: Ending, error: Exception) -> None:
        super().__init__(f"tick ended {ending.status}: {ending.raised}")
        self.ending, self.error = ending, error


def step_tick(simulation: Simulation, records: tuple[LogRecord, ...]) -> tuple[Ending, TickReport]:
    """Step one logged tick: ``published`` with its report, or `TickRaised` saying how it ended if the step raised,
    ``unpublished`` when the clock had moved (the tick committed and its publication raised) or ``rolled_back`` when
    it hadn't (the window rolled back). An interrupt isn't an Exception: it leaves the tick unended."""
    tick = simulation.tick
    try:
        report = simulation.step(records)
    except Exception as exc:
        status = "unpublished" if simulation.tick != tick else "rolled_back"
        raise TickRaised(Ending(status, None, raised_name(exc)), exc) from exc
    return Ending("published", report.digest), report
