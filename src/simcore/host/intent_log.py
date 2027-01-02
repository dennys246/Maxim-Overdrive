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

from simcore.core.converters import Choice, WireName
from simcore.core.digest import canonical
from simcore.core.intents import VOCABULARIES, LogRecord, Record, read_record, record_document
from simcore.core.lines import LINES
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, ListOf, Nested, Schema, Whole
from simcore.core.stimuli.lane_names import LaneName
from simcore.host.intent_log_v0 import TICK_V0, to_v0
from simcore.host.intent_log_v1 import to_v1
from simcore.host.intent_log_v2 import to_v2
from simcore.host.lane_chains import NO_LANES, Chains, LaneLine
from simcore.host.log_header import INTENT_LOG, MAX_LANES, TICK_MAX, Header
from simcore.host.log_step import Ending
from simcore.protocol.strict_json import decode

__all__ = ["STATUSES", "Log", "TickBatch", "TickRule", "encode_line", "read_log"]

MAX_LINE_BYTES = 2**20  # one line's budget: an imagined object's spec is its largest record
STATUSES = ("published", "unpublished", "rolled_back")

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


_CHAIN = Schema((Field("name", LaneName()), Field("chain", WireName())))
_TICK = Schema(  # v1's own: v0's (`intent_log_v0.TICK_V0`) stays frozen as v0 wrote it
    (
        Field("kind", Choice(("tick_digest",))),
        Field("tick", Whole(1, TICK_MAX)),
        Field("status", Choice(STATUSES)),
        Field("digest", WireName(), nullable=True),
        Field("raised", WireName(), nullable=True),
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
    records: tuple[Record, ...]
    status: str
    digest: bytes | None
    raised: str | None = None
    lanes: LaneLine = NO_LANES


@dataclass(frozen=True)
class Log:
    """A log as read: its header, its ticks, and ``tail``, the records of a tick it ends in the middle of."""

    header: Header
    batches: tuple[TickBatch, ...]
    tail: tuple[Record, ...] = ()


class TickRule:
    """The one rule for a log's ticks, which the reader and the writer share, so a writer can't log a batch its
    reader refuses: consecutive ticks from the header's first, each batch in key order within its tick, every kind in
    the header's vocabulary and every intent at its record version, one (actor_id, seq) per log, and nothing after a
    rolled-back tick. A line (`join`, `leave`, a lifecycle record) is no intent: it is outside the (actor_id, seq) set
    (delta1_determinism DD-S1), and its key, with no ``apply_us`` or ``seq``, makes a second line of one kind for one
    actor in one tick out of order."""

    def __init__(self, header: Header) -> None:
        self.header = header
        self._tick, self._tick_us = header.first_tick, header.config.tick_us
        self._intents: set[tuple[int, int]] = set()
        self._chains = Chains(header.lanes, header.standing, joins_carry_lanes=header.forms.joins_carry_lanes)
        self._kinds = VOCABULARIES[header.vocabulary]
        self._version = header.forms.record_version  # each log's intents are at its own record version (§14)
        self.batches: list[TickBatch] = []

    def check(self, records: Sequence[Record], where: Sequence[str]) -> None:
        """Refuse ``records`` as the next tick's batch, naming ``where[i]`` for record i, or change nothing."""
        if self.batches and self.batches[-1].status == "rolled_back":
            raise Refused(f"{where[0]}: the log ended with a rolled-back tick", code=_ORDER)
        intents: set[tuple[int, int]] = set()
        for i, record in enumerate(records):
            self._check_one(record, where[i])
            if i and record.key <= records[i - 1].key:
                raise Refused(f"{where[i]}: records out of key order (boundaries.md §6.2)", code=_ORDER)
            if isinstance(record, LogRecord):
                if record.intent in self._intents or record.intent in intents:
                    raise Refused(f"{where[i]}: intent {record.intent} logged twice", code=RefusalCode.DUPLICATE_KEY)
                intents.add(record.intent)

    def _check_one(self, record: Record, where: str) -> None:
        """One record's own rules in this log: its type, its tick, its kind in the header's vocabulary, and an intent's
        record version and ``apply_us``."""
        if not isinstance(record, (LogRecord, *LINES.values())):
            raise TypeError(f"{where}: a batch holds records, got {type(record).__name__}")
        if record.apply_tick != self._tick:
            raise Refused(f"{where}: a record for tick {record.apply_tick} in tick {self._tick}", code=_ORDER)
        if record.kind not in self._kinds:
            message = f"{where}: kind {record.kind} is not in the log's vocabulary {self.header.vocabulary}"
            raise Refused(message, code=RefusalCode.UNKNOWN_KIND, field="kind")
        if not isinstance(record, LogRecord):
            return
        if record.schema_version != self._version:
            message = f"{where}: a v{self.header.written} log's records are at version {self._version}"
            raise Refused(message, code=RefusalCode.BAD_VERSION, field="schema_version")
        if record.apply_us >= self._tick_us:
            raise Refused(f"{where}: apply_us {record.apply_us} is past its tick", code=RefusalCode.OUT_OF_RANGE)

    def close(
        self, records: Sequence[Record], ending: Ending, lanes: LaneLine = NO_LANES
    ) -> int:  # fmt: skip
        """End the next tick with ``records`` (already checked), as ``ending`` and with ``lanes`` where the chain rule
        puts them (`Chains.placed`), and return the tick it was."""
        tick = self._tick
        self._chains.saw(records)
        self._chains.placed(tick, ending.status, lanes)
        self._intents.update(r.intent for r in records if isinstance(r, LogRecord))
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


def _record(doc: object, line: str, here: str, header: Header) -> Record:
    """A record line read in ``header``'s vocabulary, refused unless it is the one line its record writes: a value of
    another type that its reader converts (``20000`` for ``20000.0``) is a second form of one record (step 6c review,
    Trust N1)."""
    record = read_record(
        doc,
        here,
        vocabulary=header.vocabulary,
        body_instance_version=header.body_instance,
        join_lanes=header.forms.joins_carry_lanes,
    )
    if encode_line(record_document(record)) != line + "\n":
        raise Refused(f"{here}: not the line its record writes", code=RefusalCode.BAD_SHAPE)
    return record


Written = Mapping[str, object]  # a header line's document as written, before its migration


def _as_written(doc: dict[str, object], written: Written) -> dict[str, object]:
    """A v3 header in its one form: its writer always records ``run_seed`` and ``environment.unidata_version``, which
    are null only in a header migrated from before v3 (code review, Executor S5)."""
    environment: Mapping[str, object] = doc["environment"]  # type: ignore[assignment]  # the header's Nested
    for field, value in (
        ("run_seed", doc["run_seed"]),
        ("environment.unidata_version", environment["unidata_version"]),
    ):
        if value is None:
            raise Refused(f"a v3 header records its {field}", code=RefusalCode.BAD_SHAPE, field=field)
    return doc


def _to_v1(doc: dict[str, object], written: Written) -> dict[str, object]:
    return to_v1(to_v2(doc, written))  # each version's migration undone in turn


def _to_v0(doc: dict[str, object], written: Written) -> dict[str, object]:
    return to_v0(_to_v1(doc, written))


# Each version INTENT_LOG reads, with how its header line is written and its tick lines' schema (sim_core §14): an
# older log's lines are held to their own version's one form, from what its line holds that a migration drops (v2's
# `hash_seed`). A new version adds its row (a test holds the keys).
FORMS: Mapping[int, tuple[Callable[[dict[str, object], Written], dict[str, object]], Schema]] = MappingProxyType(
    {0: (_to_v0, TICK_V0), 1: (_to_v1, _TICK), 2: (to_v2, _TICK), INTENT_LOG.version: (_as_written, _TICK)}
)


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
    as_written: Written = raw  # type: ignore[assignment]  # a header INTENT_LOG read is a mapping
    written, tick_schema = FORMS[header.written]
    form = _at(f"{what} line 1", lambda: written(header.document(), as_written))  # delta Wire W-N2: named
    if encode_line(form) != first + "\n":  # each line in its own version's one form
        raise Refused(f"{what} line 1: not the line its header writes", code=RefusalCode.BAD_SHAPE)
    ticks, records, where = TickRule(header), list[Record](), list[str]()
    for n, line in enumerate(lines, start=2):
        here = f"{what} line {n}"
        doc = _at(here, partial(_decoded, line))
        if not (isinstance(doc, dict) and doc.get("kind") == "tick_digest"):
            records.append(_at(here, partial(_record, doc, line, here, header)))
            where.append(here)
            continue
        _at(here, partial(_close, ticks, tick_schema, doc, records, [*where, here]))
        records, where = [], []
    if records:  # a tail is still held to the tick rule
        ticks.check(records, where)
    return Log(header, tuple(ticks.batches), tuple(records))


def _close(ticks: TickRule, schema: Schema, doc: object, records: list[Record], where: list[str]) -> None:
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
