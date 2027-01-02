"""Agent line part 4, the intent log's SEM side (`docs/plans/next_steps/agents_4_log.md`): per-NPC lanes
(`npc_lanes.md`, their one owner), their keys and digests, the producer seam, the refusals replay makes when a bound
lane can't be vouched for, each with its plant, the binding table's stage-2 refusal (O184 W1), record v2's pid and
log v3's header (O272).

A stub producer stands in for the stimulus-laws step's reducer (O271): it reads warmth's core store, which the
fixture table's one binding (`core_temperature` at `body`) declares, so the shipped needs are loaded.
"""

from __future__ import annotations

import dataclasses
import json
import math
import struct
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass, field
from hashlib import sha256
from pathlib import Path
from types import MappingProxyType
from typing import Any

import numpy as np
import pytest

from maxim_overdrive import data
from simcore.core.body.needs.registry import field_name
from simcore.core.body.needs.warmth import CORE, Warmth
from simcore.core.body.spec import MAX_ENTRIES, BodyInstance
from simcore.core.config import T3
from simcore.core.digest import SCHEME, canonical
from simcore.core.intents import LogRecord, check_pid, read_record, record_document
from simcore.core.lines import TICKS, U32, Join, Leave, read_line
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.core.stimuli import npc_lanes
from simcore.core.stimuli.lane_names import LaneName, NpcLaneName, lane_names, per_npc
from simcore.core.stimuli.npc_lanes import (
    BodyReading,
    Joined,
    NpcLanes,
    Produced,
    bound_digest,
    events_digest,
    lane_keys,
    producer_document,
)
from simcore.core.stimuli.receipts import logged_receipt
from simcore.core.stimuli.schema import read_binding_table, row
from simcore.core.stimuli.wire import MAX_SITES, MAX_TABLE_BYTES, Receipt, ReceiptKind
from simcore.core.writers import UndeclaredRead
from simcore.host import recorder as recorder_module
from simcore.host.environment import capture
from simcore.host.intent_log import MAX_LINE_BYTES, encode_line, read_log, tick_line
from simcore.host.intent_log_v2 import to_v2
from simcore.host.lane_chains import INTERVAL, Chains, LaneLine, _combined, moved
from simcore.host.log_header import Header
from simcore.host.recorder import Recorder, header_of, tick_line_bytes
from simcore.host.replay import replay
from tests._log import (
    ANY_KEY,
    ENVIRONMENT,
    ROOT,
    ROOT_ID,
    RUN_SEED,
    Tape,
    documents,
    join,
    laned,
    recorder,
    run,
    session,
    start,
)
from tests._rows import ProbeRow

NEEDS = data.needs(T3.tick_us)  # warmth: the core store the fixture table's row reads
CORE_FIELD = field_name(Warmth.name, CORE)
FORMATS = Path(__file__).resolve().parent / "fixtures" / "formats"
TABLE = read_binding_table(json.loads((FORMATS / "v1" / "binding_table.json").read_text()))
QUANTUM = row("core_temperature").quantum


@dataclass
class Stub:
    """A producer: the body's core temperature, read through its reading, bound as is; one quantum more from its
    ``nudge_from``-th call on (one call a tick while its body stands), or a read of ``also_reads`` (an undeclared
    field, A-S3)."""

    name: str = "stub"
    reduce_version: int = 0
    events_version: int = 0
    nudge_from: int | None = None
    also_reads: str | None = None
    calls: list[int] = field(default_factory=lambda: [0])

    def produce(self, reading: BodyReading, table: Any) -> Produced:
        self.calls[0] += 1
        if self.also_reads is not None:
            reading.read(self.also_reads)
        shift = QUANTUM if self.nudge_from is not None and self.calls[0] >= self.nudge_from else 0.0
        value = float(reading.read(CORE_FIELD)[0]) + shift
        return Produced(sites={"core_temperature": (value,)}, bound=(value,))


def _bound_join(table: Any = TABLE) -> Join:
    return dataclasses.replace(join(1, tick=1, key="runner_a"), bindings=table)


def _sim(producer: Any = None, rows: Sequence[Any] = ()) -> Simulation:
    return start(needs=NEEDS, producer=producer, rows=rows)


def _recorded(producer: Any, ticks: int, *, rows: Sequence[Any] = (), schedule: Any = None) -> str:
    tape = Tape()
    run(recorder(_sim(producer, rows), tape), ticks, {1: [_bound_join()]} if schedule is None else schedule)
    return tape.text


def _replayed(text: str, producer: Any, rows: Sequence[Any] = ()) -> Any:
    return replay(read_log(text), _sim(producer, rows), environment=ENVIRONMENT)


def _lines(text: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in text.splitlines()]


# -- names, keys and the join that carries them (§2) -------------------------------------------------------------------


def test_a_bound_join_opens_both_lanes_and_carries_their_keys():
    sim = _sim(Stub())
    tape = Tape()
    (report,) = run(recorder(sim, tape), 1, {1: [_bound_join()]})
    assert report.outcomes[0].success
    docs = _lines(tape.text)
    keys = sim.lanes.joining("runner_a", TABLE)
    assert [(e["name"], e["key"]) for e in docs[1]["lanes"]] == list(keys)
    assert [n for n, _ in keys] == ["runner_a:bound", "runner_a:events"]
    assert [n for n, _ in report.lanes] == ["runner_a:bound", "runner_a:events"]
    assert [c["name"] for c in docs[2]["lane_chains"]] == ["runner_a:bound", "runner_a:events"]


def test_a_join_whose_lanes_are_not_this_worlds_is_refused_by_the_writer():
    other = "sha256/c14n-1:" + "1" * 64  # a well-formed key, not this world's
    line = _bound_join().stamped((("runner_a:bound", other), ("runner_a:events", other)))
    with pytest.raises(Refused) as caught:
        recorder(_sim(Stub()), Tape()).step([line])
    assert (caught.value.code, caught.value.field) == (RefusalCode.CONTENT_MISMATCH, "lanes")


def test_the_lane_name_rule_keeps_row_and_per_npc_names_apart():
    """§2: only a per-NPC lane's name holds a ``:``, after a body key that is a wire name."""
    assert lane_names("runner_a") == ("runner_a:bound", "runner_a:events")
    assert (LaneName().convert("probe", "a lane"), per_npc("probe")) == ("probe", False)
    assert (NpcLaneName().convert("runner_a:events", "a lane"), per_npc("runner_a:events")) == ("runner_a:events", True)
    for converter in (LaneName(), NpcLaneName()):
        for bad, code in converter.bad:
            with pytest.raises(Refused) as caught:
                converter.convert(bad, "a lane")
            assert caught.value.code is code, bad
    with pytest.raises(Refused):
        lane_names("a:b")


@pytest.mark.parametrize(
    ("code", "hand_empty", "kind"),
    [
        (None, None, ReceiptKind.ACCEPTED),
        (RefusalCode.NO_IGNITER, True, ReceiptKind.EMPTY_HANDED),
        (RefusalCode.NO_IGNITER, False, ReceiptKind.ACT_NOT_OFFERED),
        (RefusalCode.AGENT_DOWN, True, ReceiptKind.AGENT_DOWN),  # what the hand held matters to no_igniter alone
    ],
)
def test_a_logged_intents_receipt_is_its_stage_2_outcome(code, hand_empty, kind):
    """§3: a logged record's receipt is decided at its stage 2, the hand read then (for ``no_igniter``)."""
    assert logged_receipt(4, None, code, hand_empty=hand_empty) == Receipt(seq=4, pid=None, kind=kind)


def test_a_join_only_code_has_no_receipt():
    with pytest.raises(TypeError, match="no agent's intent"):
        logged_receipt(1, None, RefusalCode.BINDINGS_INVALID, hand_empty=None)


@pytest.mark.parametrize("field", ["run_seed", "environment.unidata_version"])
def test_a_v3_header_records_its_run_seed_and_unicode_data_version(field):
    """Executor S5: null is a migrated header's form, never a v3 writer's. Plant: let v3's form take null (red)."""
    tape = Tape()
    run(recorder(_sim(), tape), 1, {})
    lines = tape.text.splitlines(keepends=True)
    head = json.loads(lines[0])
    head = {**head, "run_seed": None} if field == "run_seed" else {
        **head, "environment": {**head["environment"], "unidata_version": None}}  # fmt: skip
    with pytest.raises(Refused, match=f"^intent log line 1: a v3 header records its {field}") as caught:
        read_log(encode_line(head) + "".join(lines[1:]))
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_SHAPE, field)


def test_a_join_whose_body_key_no_lane_can_name_is_refused_at_stage_1():
    """O297 (Architecture A-5, Wire S-3, Determinism D-4, Executor S4): a join before its writer stamps it is refused
    ``bad_identity_key``, never let into a tick it would roll back. Plant: hold body_key to identity_key alone (red)."""
    with pytest.raises(Refused, match="printable ASCII") as caught:
        dataclasses.replace(join(1, tick=1, key="runner_a"), body_key="caf\u00e9")
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_IDENTITY_KEY, None)


def test_a_bound_body_that_leaves_stands_through_its_leave_tick_and_retires():
    """Executor M9, M10: a bound body's lanes stand through its leave's tick, digesting its receipts alone, and are gone
    the tick after. Plants: keep a left body in the standing set; give an absent body its table (each red)."""
    schedule: dict[int, list[Any]] = {1: [_bound_join()], 2: [Leave(apply_tick=2, actor_id=1)]}
    reports = run(recorder(_sim(Stub()), Tape()), 3, schedule)
    names = [[name for name, _ in r.lanes] for r in reports]
    assert names == [["runner_a:bound", "runner_a:events"]] * 2 + [[]]


def test_a_row_lane_a_logged_npc_binds_is_bound():
    """Executor M16 (S5 delta D-2): the world has a row lane its NPC's table binds; a change to its key refuses the
    replay, never merely reports it. Plant: bind only the per-NPC lanes (red: inexact)."""
    rows = (ProbeRow(name="core_temperature"),)
    text = _recorded(Stub(), 3, rows=rows)
    with pytest.raises(Refused, match="bound lanes differ: core_temperature"):
        _replayed(text, Stub(), rows=(ProbeRow(name="core_temperature", derivation_version=1),))


def test_a_restore_refuses_tables_for_actors_with_no_body():
    """Executor M20. Plant: drop the check (red)."""
    sim = _sim(Stub())
    run(recorder(sim, Tape()), 1, {})
    with pytest.raises(ValueError, match="no body in the checkpoint: \\[7\\]"):
        Simulation.restore(sim.checkpoint(), documents=documents(), producer=Stub(), tables={7: TABLE})


def test_a_v2_header_with_its_hash_seed_reads_in_its_own_form():
    """Executor M12: a v2 writer recorded PYTHONHASHSEED when set; its line keeps it, and v3 drops it. Plant: restore
    a null seed in v2's form (red: the line no longer matches)."""
    head = json.loads((FORMATS / "v2" / "intent_log_header.json").read_text())
    seeded = {**head, "environment": {**head["environment"], "hash_seed": "7"}}
    log = read_log(encode_line(seeded))
    assert log.header.written == 2
    assert "hash_seed" not in log.header.environment


@pytest.mark.parametrize(
    ("change", "error", "match"),
    [
        ({"lanes": (("runner_a:events", ANY_KEY), ("runner_a:bound", ANY_KEY))}, Refused, "in that order"),
        ({"bindings": {"version": 1, "bindings": []}}, TypeError, "BindingTable or None"),
    ],
)
def test_a_join_holds_its_lanes_and_table_to_their_types(change, error, match):
    """Executor S8: a join's lanes are the body's two in name order, and its table is a BindingTable or null."""
    with pytest.raises(error, match=match):
        dataclasses.replace(join(1, tick=1, key="runner_a"), **change)


def test_a_join_line_whose_lanes_are_no_list_is_refused():
    doc = {**laned(join(1, tick=1, key="runner_a")).document(), "lanes": "runner_a:bound"}
    with pytest.raises(Refused, match="lanes are a list") as caught:
        read_line(doc, "line", body_instance_version=1, lanes=True)
    assert caught.value.code is RefusalCode.BAD_SHAPE


def test_a_join_already_stamped_with_its_worlds_lanes_is_logged_as_it_is():
    sim, tape = _sim(Stub()), Tape()
    stamped = _bound_join().stamped(sim.lanes.joining("runner_a", TABLE))
    (report,) = run(recorder(sim, tape), 1, {1: [stamped]})
    assert report.outcomes[0].success
    assert _lines(tape.text)[1]["lanes"] == [{"name": n, "key": k} for n, k in stamped.lanes or ()]


def test_a_v2_log_with_row_lanes_and_a_join_is_held_to_its_own_chain_rule():
    """Wire S-2: a v2 writer put lane_chains on a segment's first published line and every 100 ticks only, since a
    join opened no lane; its log reads and replays exactly. Plant: hold every version to v3's rule (red)."""
    sim = _sim(None, rows=(ProbeRow(),))
    tape = Tape()
    reports = run(recorder(sim, tape), 4, {3: [join(1, tick=3, key="runner_a")]})
    lines = _lines(tape.text)
    out = [encode_line(to_v2(dict(lines[0]), {"environment": {"hash_seed": None}}))]
    chain = bytes(32)
    for report in reports:
        if report.tick == 3:
            out.append(encode_line({k: v for k, v in _lines(tape.text)[3].items() if k != "lanes"}))
        chain = sha256(chain + dict(report.lanes)["probe"]).digest()
        lanes = LaneLine(sha256(chain).digest(), (("probe", chain),) if report.tick == 1 else None)
        out.append(encode_line(tick_line(report.tick, "published", report.digest, lanes=lanes)))
    log = read_log("".join(out))
    assert log.header.written == 2
    assert replay(log, _sim(None, rows=(ProbeRow(),)), environment=ENVIRONMENT).exact


def test_a_join_or_leave_line_makes_the_next_published_line_carry_chains():
    """sim_core.md §14: the reader can't know whether a join applied, so the rule reads lines (`moved`, `saw`)."""
    assert moved([_bound_join()]) == {"joins": True, "leaves": False}
    assert moved([Leave(apply_tick=1, actor_id=1)]) == {"joins": False, "leaves": True}
    chains, digest = Chains(("probe",), joins_carry_lanes=True), (("probe", bytes(32)),)
    assert chains.advance(1, digest, {}).lane_chains is not None  # a segment's first published line
    assert chains.advance(2, digest, {}).lane_chains is None
    chains.saw([Leave(apply_tick=1, actor_id=1)])
    assert chains.advance(3, digest, {}).lane_chains is not None
    assert chains.names == ("probe",)


def test_a_lane_whose_body_is_another_restarts_its_chain():
    """npc_lanes.md §5: a lane is its name and its body's actor_id. Plant: extend by name alone (red)."""
    chains, digest = Chains((), joins_carry_lanes=True), (("a:bound", bytes(32)),)
    first = chains.advance(1, digest, {"a:bound": 1})
    again = chains.advance(2, digest, {"a:bound": 2})
    assert again.lanes == first.lanes  # restarted at 32 zero bytes, so the same digest gives the same chain


def test_a_leaving_bodys_lanes_extend_their_chains_on_its_leave_tick():
    """Delta Determinism N-1: on its leave tick a body's lanes are still digested and no longer owned; they extend
    their chains (sim_core §14, npc_lanes.md §5), never restart. Plant: decide the restart on this tick's owners
    alone (red: the leave tick's chain starts at 32 zero bytes)."""
    one, two = (("a:bound", bytes([1]) * 32),), (("a:bound", bytes([2]) * 32),)
    leaving, staying = Chains((), joins_carry_lanes=True), Chains((), joins_carry_lanes=True)
    leaving.advance(1, one, {"a:bound": 1})
    staying.advance(1, one, {"a:bound": 1})
    extended = staying.advance(2, two, {"a:bound": 1}).lanes
    assert extended != Chains((), joins_carry_lanes=True).advance(2, two, {}).lanes  # a restart would show
    assert leaving.advance(2, two, {}).lanes == extended


def test_a_recorded_leave_ticks_chains_extend_the_bodys_chains():
    """Re-check R-1: on the writer's path, runner_a leaves at tick 3 and its lanes' logged chains at tick 3 extend
    ticks 1 and 2's (sim_core §14). Plant: decide the restart on this tick's owners alone (red)."""
    tape = Tape()
    schedule: dict[int, list[Any]] = {1: [join(1, tick=1, key="runner_a")], 3: [Leave(apply_tick=3, actor_id=1)]}
    reports = run(recorder(_sim(Stub()), tape), 3, schedule)
    chains = dict.fromkeys((n for n, _ in reports[0].lanes), bytes(32))
    for report in reports:
        chains = {n: sha256(chains[n] + d).digest() for n, d in report.lanes}
    line = next(d for d in _lines(tape.text) if d.get("kind") == "tick_digest" and d["tick"] == 3)
    assert {c["name"]: c["chain"] for c in line["lane_chains"]} == {n: c.hex() for n, c in chains.items()}


def test_a_body_that_rejoins_the_tick_after_its_leave_restarts_its_lanes_and_replays_exactly():
    """Architecture A-3, Wire S-1: runner_a leaves at tick 2 and a new body takes its key at tick 3; its lanes' chains
    at tick 3 start from 32 zero bytes, in the log and in replay."""
    tape = Tape()
    schedule: dict[int, list[Any]] = {1: [join(1, tick=1, key="runner_a")], 2: [Leave(apply_tick=2, actor_id=1)],
                                      3: [join(2, tick=3, key="runner_a")]}  # fmt: skip
    reports = run(recorder(_sim(Stub()), tape), 3, schedule)
    line = next(d for d in _lines(tape.text) if d.get("kind") == "tick_digest" and d["tick"] == 3)
    fresh = {n: sha256(bytes(32) + d).hexdigest() for n, d in reports[2].lanes}
    assert {c["name"]: c["chain"] for c in line["lane_chains"]} == fresh
    assert _replayed(tape.text, Stub()).exact


@dataclass(frozen=True)
class _Law:
    name: str
    version: int
    reads: tuple[str, ...]
    writes: tuple[str, ...]
    store_reads: tuple[str, ...] = ()


_UPSTREAM: Any = _Law("warmth", 9, (), (CORE_FIELD,))  # the key reads only name, version, reads and writes
_BASE = lane_keys("runner_a", TABLE, Stub(), DEFAULT_LAWS)
_OTHER_TABLE = read_binding_table(
    {"version": 1, "bindings": [{"sensor": "core", "row": "core_temperature", "sites": [{"id": "body"}],
                                 "receptor": "thermo_core"}]}
)  # fmt: skip


@pytest.mark.parametrize(
    ("change", "bound_moves", "events_move"),
    [
        (lambda: lane_keys("runner_b", TABLE, Stub(), DEFAULT_LAWS), True, True),  # npc_key, and the names
        (lambda: lane_keys("runner_a", None, Stub(), DEFAULT_LAWS), True, False),  # bindings_digest and rows
        (lambda: lane_keys("runner_a", _OTHER_TABLE, Stub(), DEFAULT_LAWS), True, False),
        (lambda: lane_keys("runner_a", TABLE, None, DEFAULT_LAWS), True, True),  # producer
        (lambda: lane_keys("runner_a", TABLE, Stub(name="other"), DEFAULT_LAWS), True, True),
        (lambda: lane_keys("runner_a", TABLE, Stub(reduce_version=1), DEFAULT_LAWS), True, False),
        (lambda: lane_keys("runner_a", TABLE, Stub(events_version=1), DEFAULT_LAWS), False, True),
        (  # a law upstream of the bound row (its row-lane key document's producers)
            lambda: lane_keys("runner_a", TABLE, Stub(), (*DEFAULT_LAWS, _UPSTREAM)),
            True,
            False,
        ),
    ],
)
def test_each_member_of_a_lanes_key_moves_its_key(change, bound_moves, events_move):
    """§2: a key changes when any member does; the events key holds no table, row or reduce version."""
    (bound, events) = change()
    assert (bound[1] != _BASE[0][1], events[1] != _BASE[1][1]) == (bound_moves, events_move)


@pytest.mark.parametrize(("constant", "events_move"), [("BOUND_FRAME_VERSION", True), ("RECEIPT_VERSION", False)])
def test_a_format_version_is_a_member_of_the_key(monkeypatch, constant, events_move):
    monkeypatch.setattr(npc_lanes, constant, 99)
    bound, events = lane_keys("runner_a", TABLE, Stub(), DEFAULT_LAWS)
    assert (bound[1] != _BASE[0][1], events[1] != _BASE[1][1]) == (True, events_move)


# -- what each lane digests (§3) ---------------------------------------------------------------------------------------


def _counted(*counts: int, receipts: bytes = struct.pack("<Q", 0)) -> bytes:
    return sha256(struct.pack("<Q", len(counts)) + b"".join(struct.pack("<q", c) for c in counts) + receipts).digest()


@pytest.mark.parametrize(
    ("value", "count"),
    [(0.0, 0), (0.5 * QUANTUM, 0), (1.5 * QUANTUM, 2), (2.5 * QUANTUM, 2), (-1.5 * QUANTUM, -2), (310.0, 31000)],
)
def test_a_bound_value_is_its_count_of_quanta_ties_to_even(value, count):
    """§1, §3: a bound lane certifies a value to half a quantum; a whole quantum moves it."""
    assert bound_digest(TABLE, (value,), ()) == _counted(count)
    assert bound_digest(TABLE, (value + QUANTUM,), ()) == _counted(round(value / QUANTUM + 1))  # round: ties to even


def test_a_bound_lane_digests_its_receipts_in_seq_order_with_null_pids_as_empty():
    receipts = (Receipt(seq=2, pid="a:" + "0" * 32 + ":2", kind=ReceiptKind.ACCEPTED),
                Receipt(seq=1, pid=None, kind=ReceiptKind.ACCEPTED))  # fmt: skip

    def text(s: str) -> bytes:
        return struct.pack("<Q", len(s)) + s.encode()

    tail = struct.pack("<Q", 2)
    for r in sorted(receipts, key=lambda r: r.seq):
        tail += struct.pack("<Q", r.seq) + text(r.pid or "") + text(r.kind.value)
    assert bound_digest(None, (), receipts) == sha256(struct.pack("<Q", 0) + tail).digest()
    assert bound_digest(None, (), receipts[::-1]) == bound_digest(None, (), receipts)


def test_a_lane_refuses_what_it_cannot_digest():
    with pytest.raises(ValueError, match="one value per binding"):
        bound_digest(TABLE, (), ())
    with pytest.raises(ValueError, match="no stimulus event"):
        events_digest((object(),))
    assert events_digest(()) == sha256(struct.pack("<Q", 0)).digest()


# -- the producer seam (§4) --------------------------------------------------------------------------------------------


class _Store:
    def read(self, field: str, actor_id: int) -> Any:
        return np.array([310.0])


def _produce(producer: Any) -> Any:
    lanes = NpcLanes(producer, {1: Joined("runner_a", TABLE)})
    return lanes.digests(_Store(), {}, frozenset({1}))


@dataclass
class _Returns:
    produced: Any
    name: str = "bad"
    reduce_version: int = 0
    events_version: int = 0

    def produce(self, reading: BodyReading, table: Any) -> Any:
        return self.produced


@pytest.mark.parametrize(
    ("produced", "error", "match"),
    [
        (((310.0,),), TypeError, "returns Produced"),
        (Produced({"core_temperature": (1.0,)}, ()), ValueError, "one finite value per binding"),
        (Produced({"core_temperature": (1.0,)}, (math.nan,)), ValueError, "one finite value per binding"),
        (Produced({}, (1.0,)), ValueError, "each bound row's sites"),
        (Produced({"core_temperature": (1.0,), "tissue_temperature": (1.0,)}, (1.0,)), ValueError, "sites"),
        (Produced({"core_temperature": (math.inf,)}, (1.0,)), ValueError, "finite per-site values"),  # BF-2
    ],
)
def test_what_a_producer_returns_is_checked(produced, error, match):
    with pytest.raises(error, match=match):
        _produce(_Returns(produced))


def test_a_producer_reads_only_its_bound_rows_fields():
    """A-S3. Plant: a stub that also reads ``temperature`` (a field no bound row reads) goes red."""
    assert len(_produce(Stub())) == 2
    with pytest.raises(UndeclaredRead, match="'temperature'"):
        _produce(Stub(also_reads="temperature"))


def test_a_table_with_no_producer_is_a_programming_error_in_the_lanes():
    with pytest.raises(ValueError, match="no producer"):
        _produce(None)


@pytest.mark.parametrize(
    ("producer", "error"),
    [(Stub(name="a:b"), Refused), (Stub(reduce_version=-1), ValueError), (Stub(events_version=True), ValueError)],
)
def test_a_producer_a_log_cannot_name_is_refused(producer, error):
    with pytest.raises(error):
        producer_document(producer)
    with pytest.raises(error):
        _sim(producer)


def test_shipped_worlds_build_no_producer():
    """O271: until the stimulus-laws step's reducer lands, no world is built with a producer, so a join's table is
    refused (W1) and its header names none. Plant: a producer class under src/ (any ``def produce``) goes red."""
    header = header_of(start(), root_id=ROOT_ID, segment=0, run_seed=RUN_SEED, environment=ENVIRONMENT)
    assert header.doc["producer"] is None
    defined = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "src").rglob("*.py") if "def produce(" in p.read_text())
    assert defined == ["src/simcore/core/stimuli/npc_lanes.py"]  # the Protocol alone


# -- W1: a binding table stage 2 refuses (O184; sem_stimuli.md §3.2) ------------------------------------------------


_INVALID = read_binding_table(
    {"version": 1, "bindings": [{"sensor": "core", "row": "core_temperature", "sites": [{"id": "nowhere"}],
                                 "receptor": "thermo_core"}]}
)  # fmt: skip


_UNKNOWN_ROW = read_binding_table(
    {"version": 1, "bindings": [{"sensor": "core", "row": "no_such_row", "sites": [{"id": "core"}],
                                 "receptor": "thermo_core"}]}
)  # fmt: skip


@pytest.mark.parametrize(
    ("producer", "table"), [(None, TABLE), (Stub(), _INVALID), (None, _UNKNOWN_ROW), (Stub(), _UNKNOWN_ROW)]
)
def test_a_join_with_a_table_its_world_cannot_hold_is_refused_bindings_invalid_and_consumes_its_id(producer, table):
    sim = _sim(producer)
    tape = Tape()
    (report,) = run(recorder(sim, tape), 1, {1: [_bound_join(table)]})
    (outcome,) = report.outcomes
    assert (outcome.success, outcome.code, outcome.field) == (False, RefusalCode.BINDINGS_INVALID, "bindings")
    assert sim.last_actor_id == 1
    assert report.lanes == ()  # a refused join opens no lanes (§2)
    assert _lines(tape.text)[1]["kind"] == "join"  # logged, and recomputed on replay
    assert _replayed(tape.text, producer).exact


def _table_of(size: int) -> Any:
    """A table whose document is exactly ``size`` bytes in c14n-1 UTF-8: whole bindings of MAX_SITES 64-character
    sites, a last one cut to fit, and the bytes left over made up by two-byte characters in its sites' names."""

    def binding(i: int, sites: Sequence[str]) -> dict[str, Any]:
        return {"sensor": f"s{i:03}", "row": "core_temperature", "sites": [{"id": s} for s in sites],
                "receptor": "thermo_core"}  # fmt: skip

    def measure(bindings: list[dict[str, Any]]) -> int:
        return len(canonical({"version": 1, "bindings": bindings}).encode())

    names = [f"p{j:03}".ljust(64, "y") for j in range(MAX_SITES)]
    whole = measure([binding(0, names)]) - measure([]) + 1  # a whole binding and its comma
    bindings = [binding(i, names) for i in range((size - measure([])) // whole)]
    one = measure([*bindings, binding(len(bindings), names[:1])])
    step = measure([binding(0, names[:2])]) - measure([binding(0, names[:1])])  # a site and its comma
    sites = names[: 1 + (size - one) // step]
    short = size - measure([*bindings, binding(len(bindings), sites)])
    sites = [s[: 64 - min(short - 63 * k, 63)] + "\u00e9" * min(short - 63 * k, 63) if short > 63 * k else s
             for k, s in enumerate(sites)]  # fmt: skip
    last = [*bindings, binding(len(bindings), sites)]
    assert measure(last) == size
    return {"version": 1, "bindings": last}


def _longest_join(table: Any = None) -> Join:
    """A join with every member but its table at its longest text: the largest tick and actor id, four-byte characters
    in every identity key (assigned ones, so a reader takes them: delta Wire W-N1), a body key of escaped quotes (a
    wire name is ASCII), MAX_ENTRIES stores whose values have a float's longest repr, the extreme CIELAB values, and
    the writer's two lanes."""
    wide = "\U0001f600"
    stores = {(wide * 63 + chr(0x1F600 + i), wide * 64): -2.2250738585072014e-308 for i in range(MAX_ENTRIES)}
    lab = (10_000, -12_800, -12_800)
    instance = BodyInstance(lab, lab, MappingProxyType(stores))
    key = '"' * 64
    lanes = tuple((name, f"{SCHEME}:" + "f" * 64) for name in lane_names(key))
    return Join(apply_tick=TICKS - 1, actor_id=U32 - 1, body_key=key, archetype=wide * 64, spawn=wide * 64,
                instance=instance, bindings=table, lanes=lanes)  # fmt: skip


def _bytes(line: Join) -> int:
    return len(encode_line(line.document()).encode())


def test_the_table_cap_is_what_the_longest_join_line_leaves():
    """O295: the cap is MAX_LINE_BYTES less the longest join line's other bytes, so a table at the cap puts that line
    at MAX_LINE_BYTES exactly, which the writer logs."""
    assert MAX_LINE_BYTES - (_bytes(_longest_join()) - len("null")) == MAX_TABLE_BYTES
    table = read_binding_table(_table_of(MAX_TABLE_BYTES))
    longest = _longest_join(table)
    assert _bytes(longest) == MAX_LINE_BYTES
    assert read_line(longest.document(), "line", body_instance_version=1, lanes=True) == longest  # a reader takes it


def test_a_table_past_the_cap_is_refused_over_budget_by_its_reader():
    """Plant: drop the cap's check; the reader accepts the table (red)."""
    with pytest.raises(Refused, match=f"at most {MAX_TABLE_BYTES} bytes, got {MAX_TABLE_BYTES + 1}") as caught:
        read_binding_table(_table_of(MAX_TABLE_BYTES + 1))
    assert caught.value.code is RefusalCode.OVER_BUDGET


def test_the_largest_table_takes_the_logged_bindings_invalid_path():
    """O268's red gate, flipped by O295: a table at the cap is logged and refused at stage 2, never over_budget."""
    table = read_binding_table(_table_of(MAX_TABLE_BYTES))
    tape = Tape()
    (report,) = run(recorder(_sim(), tape), 1, {1: [_bound_join(table)]})
    assert report.outcomes[0].code is RefusalCode.BINDINGS_INVALID
    assert _lines(tape.text)[1]["kind"] == "join"


# -- replay: a bound lane it can't vouch for is refused (§5) -----------------------------------------------------------


def test_a_bound_session_replays_exactly():
    text = _recorded(Stub(), INTERVAL + 5)
    result = _replayed(text, Stub())
    assert (result.exact, result.first_difference, result.lane_difference) == (True, None, None)


@pytest.mark.parametrize("producer", [Stub(name="other"), None])
def test_a_replay_against_another_producer_or_none_is_refused(producer):
    """Bio-faithful BF-7 (npc_lanes.md §4): the producer is the header's world part, so a replay whose world has
    another, or none, is refused before any tick. Plant: drop producer from the world part (red)."""
    with pytest.raises(Refused, match="not the log's: producer") as caught:
        _replayed(_recorded(Stub(), 2), producer)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_join_whose_lane_key_moved_refuses_the_replay_at_its_tick(monkeypatch):
    """Plant: the replaying world's BoundFrame version moved, so its join's keys differ; comparing no join key leaves
    the replay to run on (red)."""
    text = _recorded(Stub(), 3)
    monkeypatch.setattr(npc_lanes, "BOUND_FRAME_VERSION", 99)
    with pytest.raises(Refused, match="tick 1: lanes runner_a:bound, runner_a:events") as caught:
        _replayed(text, Stub())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_bound_lane_whose_chain_differs_under_an_equal_key_is_refused_by_name():
    """BIO-1. Plant: a reduction moved one quantum from its 50th tick; tick 101's lane_chains names the lane."""
    text = _recorded(Stub(), INTERVAL + 5)
    with pytest.raises(Refused, match="bound lanes differ: runner_a:bound") as caught:
        _replayed(text, Stub(nudge_from=50))
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_difference_no_lane_chains_line_names_is_refused_once_a_lane_is_bound():
    """O191. Plant: the bound lane diverges in the log's last 99 ticks (from tick 103, past tick 101's line)."""
    text = _recorded(Stub(), INTERVAL + 5)
    with pytest.raises(Refused, match="a lane differs from tick 103, and no lane_chains line names it"):
        _replayed(text, Stub(nudge_from=103))


def test_a_bound_lane_missing_on_one_side_is_refused():
    """A lane_chains line that drops a per-NPC lane (its combined hash recomputed, so the reader takes it) leaves the
    lane on the replay's side only, a named difference."""
    docs = _lines(_recorded(Stub(), 3))
    tick = docs[2]
    kept = [c for c in tick["lane_chains"] if c["name"] != "runner_a:events"]
    docs[2] = {**tick, "lane_chains": kept, "lanes": _combined([bytes.fromhex(c["chain"]) for c in kept]).hex()}
    text = "".join(encode_line(d) for d in docs)
    with pytest.raises(Refused, match="bound lanes differ: runner_a:events"):
        _replayed(text, Stub())


def _unpublished_join(monkeypatch: pytest.MonkeyPatch) -> str:
    """A session whose join tick's publication raises (``unpublished``): the window committed and no report came."""
    publish = Simulation._publish

    def raising(self: Simulation, tick: int, work: Any) -> Any:
        if tick == 1:
            raise RuntimeError("publication raised")
        return publish(self, tick, work)

    monkeypatch.setattr(Simulation, "_publish", raising)
    tape = Tape()
    writer = recorder(_sim(Stub()), tape)
    with pytest.raises(RuntimeError, match="publication raised"):
        writer.step([_bound_join()])
    for _ in range(INTERVAL + 4):
        writer.step([])
    return tape.text  # publication stays raising at tick 1: a replay meets what the session met


def test_a_join_in_an_unpublished_tick_binds_its_lanes(monkeypatch):
    """Determinism D-1: the join committed, so its lanes are bound and its keys compared. Plant: bind only joins a
    report names (red: the nudge is merely inexact, the moved key passes)."""
    text = _unpublished_join(monkeypatch)
    assert read_log(text).batches[0].status == "unpublished"
    with pytest.raises(Refused, match="bound lanes differ: runner_a:bound"):
        _replayed(text, Stub(nudge_from=50))
    monkeypatch.setattr(npc_lanes, "BOUND_FRAME_VERSION", 99)
    with pytest.raises(Refused, match="tick 1: lanes runner_a:bound, runner_a:events"):
        _replayed(text, Stub())


def test_a_refused_join_in_an_unpublished_tick_binds_nothing(monkeypatch):
    """Delta Architecture DA-N2: actor 1 stands unbound, and a second join for it, whose table binds the world's row,
    is refused in a tick whose publication raised; replay counts a join applied only if its body stands now and did
    not before, so the re-keyed row is a changed slot, not a refusal. Plant: count every join whose actor stands now
    (red: the refused table binds the row)."""
    publish = Simulation._publish

    def raising(self: Simulation, tick: int, work: Any) -> Any:
        if tick == 2:
            raise RuntimeError("publication raised")
        return publish(self, tick, work)

    monkeypatch.setattr(Simulation, "_publish", raising)
    tape, rows = Tape(), (ProbeRow(name="core_temperature"),)
    writer = recorder(_sim(Stub(), rows), tape)
    writer.step([join(1, tick=1, key="runner_a")])
    with pytest.raises(RuntimeError, match="publication raised"):
        writer.step([dataclasses.replace(join(1, tick=2, key="runner_b"), bindings=TABLE)])
    writer.step([])
    assert read_log(tape.text).batches[1].status == "unpublished"
    result = _replayed(tape.text, Stub(), rows=(ProbeRow(name="core_temperature", derivation_version=1),))
    assert (result.sem, result.unchecked) == (("lanes.core_temperature",), (2,))  # reported, not refused


def test_a_bound_lane_is_refused_even_when_a_later_tick_differs():
    """Determinism D-3: a standing bound lane's key moved, and the last tick's digest was tampered with too; the bound
    lane is still refused. Plant: skip the bound check past a first difference (red: only reported)."""
    checkpoint, text = _segments({1: TABLE})
    docs = _lines(text)
    docs[-1] = {**docs[-1], "digest": "0" * 64}
    restored = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={1: _OTHER_TABLE})
    with pytest.raises(Refused, match="bound lanes differ: runner_a:bound"):
        replay(read_log("".join(encode_line(d) for d in docs)), restored, environment=ENVIRONMENT)


@pytest.mark.parametrize("producer", [Stub(), None])
def test_a_per_npc_lane_no_join_opened_is_refused(producer):
    """Executor S3: a lane_chains line naming a per-NPC lane no join opened (its combined hash recomputed, so the
    reader takes it) is a lane on one side only, refused, with a bound body or none. Plant: bind only joined lanes."""
    rows = (ProbeRow(),)
    text = _recorded(producer, 3, rows=rows, schedule=None if producer else {})
    docs = _lines(text)
    tick = next(d for d in docs if d.get("lane_chains"))  # the first line that lists chains
    chains = sorted([*tick["lane_chains"], {"name": "ghost:bound", "chain": "0" * 64}], key=lambda c: c["name"])
    edited = {**tick, "lane_chains": chains, "lanes": _combined([bytes.fromhex(c["chain"]) for c in chains]).hex()}
    docs[docs.index(tick)] = edited
    with pytest.raises(Refused, match="bound lanes differ: ghost:bound"):
        _replayed("".join(encode_line(d) for d in docs), producer, rows=rows)


def test_an_unchecked_tick_is_refused_once_a_lane_is_bound():
    """O195 item 1 (plant: delta D2-BF-1): a re-keyed row leaves the ticks after the last lane_chains line unchecked;
    without the bound body the same replay is only inexact (test_sem_lanes)."""
    text = _recorded(Stub(), 3, rows=(ProbeRow(),))
    with pytest.raises(Refused, match="ticks from 2 are unchecked, and a lane is bound"):
        _replayed(text, Stub(), rows=(ProbeRow(derivation_version=1),))


# -- a restored segment's standing lanes (§2; boundaries.md §6.3) ------------------------------------------------------


def _segments(tables: Any) -> tuple[Any, str]:
    sim = _sim(Stub())
    run(recorder(sim, Tape()), 3, {1: [_bound_join()]})
    checkpoint = sim.checkpoint()
    restored = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables=tables)
    tape = Tape()
    run(recorder(restored, tape, segment=1), 4, {}, first=4)
    return checkpoint, tape.text


def test_a_restored_segment_lists_its_standing_lanes_and_replays_exactly():
    checkpoint, text = _segments({1: TABLE})
    log = read_log(text)
    assert log.header.standing == ("runner_a:bound", "runner_a:events")
    assert [c["name"] for c in _lines(text)[1]["lane_chains"]] == list(log.header.standing)
    restored = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={1: TABLE})
    assert replay(log, restored, environment=ENVIRONMENT).exact


def test_a_restore_refuses_tables_its_world_would_have_refused_at_their_joins():
    """Bio-faithful BF-1, Architecture A-2, Determinism D-6: tables with no producer, or one the body can't hold, are
    refused at restore, never left to roll back every later step. Plant: drop either check (red)."""
    sim = _sim(Stub())
    run(recorder(sim, Tape()), 1, {1: [_bound_join()]})
    with pytest.raises(ValueError, match="no producer"):
        Simulation.restore(sim.checkpoint(), documents=documents(), tables={1: TABLE})
    with pytest.raises(Refused):
        Simulation.restore(sim.checkpoint(), documents=documents(), producer=Stub(), tables={1: _INVALID})


def test_a_restored_segment_whose_body_keys_share_a_prefix_reads_and_replays_exactly():
    """Wire B-2: ``npc1:events`` sorts after ``npc10:bound``, so name order splits a body's two lanes. Plant: hold
    them together per body; the writer's own header is refused (red)."""
    sim = _sim(Stub())
    run(recorder(sim, Tape()), 2, {1: [join(1, tick=1, key="npc1"), join(2, tick=1, key="npc10")]})
    checkpoint = sim.checkpoint()
    restored = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={})
    tape = Tape()
    run(recorder(restored, tape, segment=1), 2, {}, first=3)
    log = read_log(tape.text)
    assert log.header.standing == ("npc10:bound", "npc10:events", "npc1:bound", "npc1:events")
    again = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={})
    assert replay(log, again, environment=ENVIRONMENT).exact


def test_a_rejoin_over_a_restored_segments_standing_body_restarts_its_lanes_and_replays_exactly():
    """Delta Architecture DA-1, Wire W-D1: runner_a stands in the restored world and leaves at the segment's first tick;
    a new body takes its key the next tick, and its lanes start from 32 zero bytes, in the log and in replay. Plant:
    seed no owners at construction (red: the rejoin continues the old chain)."""
    sim = _sim(Stub())
    run(recorder(sim, Tape()), 3, {1: [join(1, tick=1, key="runner_a")]})
    checkpoint = sim.checkpoint()
    restored = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={})
    tape = Tape()
    schedule: dict[int, list[Any]] = {4: [Leave(apply_tick=4, actor_id=1)], 5: [join(2, tick=5, key="runner_a")]}
    reports = run(recorder(restored, tape, segment=1), 2, schedule, first=4)
    line = next(d for d in _lines(tape.text) if d.get("kind") == "tick_digest" and d["tick"] == 5)
    fresh = {n: sha256(bytes(32) + d).hexdigest() for n, d in reports[1].lanes}
    assert {c["name"]: c["chain"] for c in line["lane_chains"]} == fresh
    again = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={})
    assert replay(read_log(tape.text), again, environment=ENVIRONMENT).exact


def test_a_standing_lane_whose_key_moved_refuses_the_replay():
    """Plant: the replaying restore holds another table, so the standing bound lane's key differs (red if a changed
    standing lane were not bound)."""
    checkpoint, text = _segments({1: TABLE})
    restored = Simulation.restore(checkpoint, documents=documents(), producer=Stub(), tables={1: _OTHER_TABLE})
    with pytest.raises(Refused, match="bound lanes differ: runner_a:bound"):
        replay(read_log(text), restored, environment=ENVIRONMENT)


@pytest.mark.parametrize(
    "standing",
    [
        [{"name": "runner_a:bound", "key": "sha256/c14n-1:" + "0" * 64}],  # a body's one lane alone
        [{"name": f"runner_a:{n}", "key": "sha256/c14n-1:" + "0" * 64} for n in ("events", "bound")],  # out of order
        [],
    ],
)
def test_the_header_refuses_standing_lanes_in_another_form(standing):
    doc: dict[str, Any] = header_of(
        _sim(), root_id=ROOT_ID, segment=0, run_seed=RUN_SEED, environment=ENVIRONMENT
    ).document()
    with pytest.raises(Refused) as caught:
        Header.read({**doc, "sem": {**doc["sem"], "standing": standing}})
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_SHAPE, "sem.standing")


# -- the tick line's bytes with per-NPC lanes (item 5) -----------------------------------------------------------------


def test_the_writers_reserve_counts_the_per_npc_lanes_a_tick_line_can_carry(monkeypatch):
    """The reserve is the line with every lane the tick can carry: those standing and its joins'. Plant: reserve the
    header's lanes alone (none here), and the join that pushes the log past its budget is let through (red)."""
    sim, tape = _sim(Stub()), Tape()
    rec = recorder(sim, tape)
    stamped = _bound_join().stamped(sim.lanes.joining("runner_a", TABLE))
    lines = len(encode_line(stamped.document()).encode())
    needed = len(tape.text.encode()) + lines + tick_line_bytes(("runner_a:bound", "runner_a:events"))
    assert needed - tick_line_bytes(()) - lines - len(tape.text.encode()) > 0  # per-NPC chains cost bytes
    monkeypatch.setattr(recorder_module, "MAX_LOG_BYTES", needed - 1)
    with pytest.raises(Refused) as caught:
        rec.step([_bound_join()])
    assert caught.value.code is RefusalCode.OVER_BUDGET
    monkeypatch.setattr(recorder_module, "MAX_LOG_BYTES", needed)
    rec.step([_bound_join()])
    written = tape.text.splitlines(keepends=True)[-1]
    assert len(written.encode()) <= tick_line_bytes(("runner_a:bound", "runner_a:events"))


def test_the_writer_refuses_a_tick_with_more_lanes_than_a_tick_line_lists(monkeypatch):
    """Wire S-4: the reader refuses a tick line listing more than MAX_LANES chains, so the writer refuses the batch that
    would stand them, before anything is logged. Plant: drop the count (red: the join is let through)."""
    monkeypatch.setattr(recorder_module, "MAX_LANES", 1)
    tape = Tape()
    rec = recorder(_sim(Stub()), tape)
    before = tape.text
    with pytest.raises(Refused, match="could stand 2 lanes; a tick line lists at most 1") as caught:
        rec.step([_bound_join()])
    assert (caught.value.code, tape.text) == (RefusalCode.OVER_BUDGET, before)


def test_the_reserve_after_an_unpublished_join_counts_its_lanes(monkeypatch):
    """Executor S2: tick 1's join committed and its publication raised, so no chain has met its lanes; tick 2's line
    carries them, and the writer reserved for them. Plant: reserve the chains' lanes alone (red: 192 < 437 bytes)."""
    _unpublished_join(monkeypatch)  # publication raises at tick 1 from here on
    tape = Tape()
    writer = recorder(_sim(Stub()), tape)
    with pytest.raises(RuntimeError, match="publication raised"):
        writer.step([_bound_join()])
    reserved = tick_line_bytes(writer._lanes_after(()))  # the reserve the next tick takes
    writer.step([])
    assert len(tape.text.splitlines(keepends=True)[-1].encode()) <= reserved


def test_every_tick_line_of_a_two_body_session_fits_its_reserve():
    tape = Tape()
    run(recorder(start(), tape), 40, session())
    for doc in _lines(tape.text)[1:]:
        if doc.get("kind") == "tick_digest" and doc["lane_chains"]:
            names = tuple(c["name"] for c in doc["lane_chains"])
            assert len(encode_line(doc).encode()) <= tick_line_bytes(names), doc["tick"]


# -- record v2's pid and log v3's header (O272) ------------------------------------------------------------------------

_SESSION = "0123456789abcdef" * 2


@pytest.mark.parametrize(
    "pid",
    [f"runner_a:{_SESSION}:0", f"runner_a:{_SESSION}:12", f"a b:{_SESSION}:{2**53 - 1}", f"{'x' * 64}:{_SESSION}:9"],
)
def test_a_pid_in_its_join_form_is_accepted(pid):
    check_pid(pid, 2)
    rec = dataclasses.replace(LogRecord(3, 0, 1, 2, "strike", "wall_end", _strike()), invocation=pid)
    doc = record_document(rec)
    assert read_record(doc, "a line", vocabulary=1, body_instance_version=1, join_lanes=True) == rec


def _strike() -> Any:
    from simcore.core.intents import Strike  # noqa: PLC0415 - one record's params

    return Strike(5.0e5, 0.2, None)


@pytest.mark.parametrize(
    ("pid", "version"),
    [
        (f"runner_a:{_SESSION}:0", 1),  # record v1 has no pid
        (f"runner_a:{_SESSION}:01", 2),  # a leading zero
        (f"runner_a:{_SESSION}:{2**53}", 2),
        (f"runner_a:{_SESSION}:-1", 2),
        (f"runner_a:{_SESSION.upper()}:0", 2),
        (f"runner_a:{_SESSION[:-1]}:0", 2),
        (f"runner_a:{_SESSION}:0:1", 2),
        (f" a:{_SESSION}:0", 2),  # an outer space in the agent id
        (f"{'x' * 65}:{_SESSION}:0", 2),
        (f"é:{_SESSION}:0", 2),
        (f"runner_a:{_SESSION}:{'1' * 100}", 2),  # a seq past 2**53; the parts bound a pid to 114 bytes (Executor N3)
        (7, 2),
        ("", 2),
    ],
)
def test_anything_else_is_not_a_pid(pid, version):
    with pytest.raises(Refused) as caught:
        check_pid(pid, version)
    assert caught.value.code is RefusalCode.NOT_A_PID


@pytest.mark.parametrize("seed", [-1, 2**53, 1.0, True])
def test_a_run_seed_a_log_cannot_hold_is_refused(seed):
    with pytest.raises(Refused) as caught:
        header_of(start(), root_id=ROOT_ID, segment=0, run_seed=seed, environment=ENVIRONMENT)
    assert caught.value.code in (RefusalCode.OUT_OF_RANGE, RefusalCode.NOT_INT)
    with pytest.raises(Refused):
        Recorder(start(), root_id=ROOT_ID, segment=0, run_seed=seed, environment=ENVIRONMENT, sink=Tape())


def test_the_environment_records_the_unicode_tables_and_no_hash_seed():
    """DD-N3 (O272): the host's hash seed said nothing about a run and is gone; the Unicode tables' version, which
    NFC and identity keys rest on, is recorded."""
    environment = capture()
    assert environment["unidata_version"] == unicodedata.unidata_version
    assert "hash_seed" not in environment
