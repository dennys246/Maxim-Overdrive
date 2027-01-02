"""The intent log's writer (`docs/design/sim_core.md` §14): steps one simulation and logs it.

The header is the simulation's own (`header_of`): its world part is the simulation's identity, which only a world
built from its documents has, so a log can't name documents its world wasn't built from. Every line the writer writes
is one its reader takes: each record round-trips through the record reader and fits a line's budget, and a tick is
refused before anything is logged or stepped if its lines could take the log past its budget (step 6c review, Wire
S1 and S4; owner, 2026-12-07). A log that reaches its budget ends there; the host opens the next segment from a
checkpoint (step 9's saves).
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence

from simcore.adapters.loaders import MAX_LOG_BYTES
from simcore.core.intents import Record, read_record, record_document
from simcore.core.lines import Join
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation, TickReport
from simcore.host.intent_log import MAX_LINE_BYTES, TickRule, encode_line, tick_line
from simcore.host.lane_chains import NO_LANES, Chains, LaneLine
from simcore.host.log_header import INTENT_LOG, MAX_LANES, TICK_MAX, Header, sem_of, world_of
from simcore.host.log_step import Ending, TickRaised, step_tick
from simcore.protocol.strict_json import decode

__all__ = ["Recorder", "header_of"]


def tick_line_bytes(lanes: tuple[str, ...]) -> int:
    """The longest tick line a log whose header lists ``lanes`` can write: the largest tick, with a digest and every
    lane's chain, or with the longest class name a line holds (`sim_core.md` §14)."""
    chains = LaneLine(bytes(32), tuple((name, bytes(32)) for name in lanes)) if lanes else NO_LANES
    return max(
        len(encode_line(tick_line(TICK_MAX, "published", bytes(32), lanes=chains)).encode()),
        len(encode_line(tick_line(TICK_MAX, "rolled_back", None, "x" * 64)).encode()),
    )


def header_of(
    simulation: Simulation, *, root_id: str, segment: int, run_seed: int, environment: Mapping[str, object]
) -> Header:  # fmt: skip
    """The header of a log of ``simulation`` from its next tick: its world part (`log_header.world_of`), the SEM slots
    (`log_header.sem_of`), the session, the run seed every NPC stream is keyed from (refused ``out_of_range`` past
    2**53 - 1; O272) and the environment, read back through ``INTENT_LOG``, and refused (``over_budget``) past a line's
    budget."""
    session = {"root_id": root_id, "segment": segment, "run_seed": run_seed, "first_tick": simulation.tick}
    doc = {**world_of(simulation), "sem": sem_of(simulation), **session, "environment": dict(environment)}
    header = Header.read({**doc, "version": INTENT_LOG.version}, "a new log's header")
    if len(encode_line(header.document()).encode()) > MAX_LINE_BYTES:  # its reader would refuse the line
        raise Refused(f"a new log's header passes {MAX_LINE_BYTES} bytes", code=RefusalCode.OVER_BUDGET)
    return header


def _line(record: Record, where: str, header: Header) -> str:
    """``record``'s line, refused unless its reader reads it back as ``record``, in ``header``'s vocabulary, within a
    line's budget, and the record it reads writes this line again: the reader's own rule (one line per record), which
    equality alone misses, since a mapping's order and ``37 == 37.0`` don't change it."""
    line = encode_line(record_document(record))
    if len(line.encode()) > MAX_LINE_BYTES:
        raise Refused(f"{where}: its line passes {MAX_LINE_BYTES} bytes", code=RefusalCode.OVER_BUDGET)
    doc = decode(line[:-1], max_bytes=MAX_LINE_BYTES)
    back = read_record(
        doc,
        where,
        vocabulary=header.vocabulary,
        body_instance_version=header.body_instance,
        join_lanes=header.forms.joins_carry_lanes,
    )
    if back != record or encode_line(record_document(back)) != line:
        raise Refused(f"{where}: its reader reads it as another record", code=RefusalCode.BAD_SHAPE)
    return line


class Recorder:
    """Steps one simulation and logs it: the header once, then each tick's records before its step and its tick line
    after. ``sink`` takes each line's text; the host owns the file. Stepping goes through here only: a simulation
    stepped around its recorder, or a step an interrupt cut short, closes the log, and the next `step` raises."""

    def __init__(
        self,
        simulation: Simulation,
        *,
        root_id: str,
        segment: int,
        run_seed: int,
        environment: Mapping[str, object],
        sink: Callable[[str], None],
    ) -> None:
        header = header_of(simulation, root_id=root_id, segment=segment, run_seed=run_seed, environment=environment)
        self._sim, self._sink, self._ticks, self._closed = simulation, sink, TickRule(header), False
        self._chains = Chains(header.lanes, header.standing, joins_carry_lanes=True, owners=simulation.lanes.owners)
        first = encode_line(header.document())
        self._bytes = len(first.encode())
        sink(first)

    @property
    def header(self) -> Header:
        return self._ticks.header

    def step(self, records: Iterable[Record]) -> TickReport:
        """One tick, logged. A batch the log's reader would refuse, or one that could take the log past its budget,
        is refused here, before anything is logged or stepped. A step that raises logs how its tick ended and the
        exception's class, then raises it; after a rolled-back tick the log is closed."""
        self._check_open()
        batch = tuple(self._stamped(r) for r in records)
        where = [f"record {i}" for i in range(len(batch))]
        self._ticks.check(batch, where or ["the batch"])
        lines = [_line(r, w, self.header) for r, w in zip(batch, where, strict=True)]
        self._check_budget(batch, lines)
        self._closed = True  # until the tick's line is written: an interrupt mid-tick leaves the log ending there
        for line in lines:
            self._write(line)
        self._chains.saw(batch)  # every tick's, as its reader's rule sees them, published or not
        try:
            ending, report = step_tick(self._sim, batch)
        except TickRaised as raised:
            self._end(batch, raised.ending, NO_LANES)
            raise raised.error from None
        self._end(batch, ending, self._chains.advance(report.tick, report.lanes, self._sim.lanes.owners))
        return report

    def _check_budget(self, batch: tuple[Record, ...], lines: Sequence[str]) -> None:
        """Refuse (``over_budget``) a batch whose tick could list more lanes than a tick line may (``MAX_LANES``, code
        review, Wire S-4) or take the log past its bytes, with its lines and its tick line at their largest."""
        lanes = self._lanes_after(batch)
        if len(lanes) > MAX_LANES:
            message = f"this tick could stand {len(lanes)} lanes; a tick line lists at most {MAX_LANES}"
            raise Refused(message, code=RefusalCode.OVER_BUDGET, field="lanes")
        size = sum(len(line.encode()) for line in lines) + tick_line_bytes(lanes)
        if self._bytes + size > MAX_LOG_BYTES:
            message = f"this tick could take the log past {MAX_LOG_BYTES} bytes: open the next segment"
            raise Refused(message, code=RefusalCode.OVER_BUDGET)

    def _lanes_after(self, batch: tuple[Record, ...]) -> tuple[str, ...]:
        """The lanes the tick line of ``batch`` can carry, by name: those the chains hold, those standing in the world
        (a join on an unpublished tick opened lanes no chain has met yet, code review, Executor S2) and its joins'
        (a leave's lane stands through its tick, `npc_lanes.md` §2)."""
        opened = (name for r in batch if isinstance(r, Join) for name, _ in r.lanes or ())
        return tuple(sorted({*self._chains.names, *self._sim.lanes.owners, *opened}))

    def _stamped(self, record: Record) -> Record:
        """``record``, a join stamped with the two lanes it opens in this world (`npc_lanes.md` §2), as the host
        stamps its ``actor_id``: a join that names other lanes is refused (``content_mismatch``), and one whose
        ``body_key`` a lane can't name (``bad_identity_key``)."""
        if not isinstance(record, Join):
            return record
        keys = self._sim.lanes.joining(record.body_key, record.bindings)
        if record.lanes is None:
            return record.stamped(keys)
        if record.lanes != keys:
            message = f"join {record.body_key}'s lanes are not the ones it opens in this world"
            raise Refused(message, code=RefusalCode.CONTENT_MISMATCH, field="lanes")
        return record

    def _check_open(self) -> None:
        if self._closed:
            raise RuntimeError("the log is closed: it ended with a rolled-back tick or a step cut short")
        if self._sim.tick != self._ticks.tick:
            self._closed = True
            raise RuntimeError(f"the simulation is at tick {self._sim.tick}, its log at {self._ticks.tick}")

    def _end(self, batch: tuple[Record, ...], ending: Ending, lanes: LaneLine) -> None:
        tick = self._ticks.close(batch, ending, lanes)
        self._write(encode_line(tick_line(tick, ending.status, ending.digest, ending.raised, lanes)))
        self._closed = ending.status == "rolled_back"

    def _write(self, line: str) -> None:
        self._bytes += len(line.encode())
        self._sink(line)
