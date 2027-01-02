"""The intent log (sim_core.md §14; boundaries.md §6.2, §6.3): its record, header and tick lines, its reader (a gate:
every rejection path), its writer, and the golden lines in `tests/fixtures/formats/v3/`, with v0's, v1's and v2's kept
as the migration's fixtures."""

from __future__ import annotations

import contextlib
import copy
import dataclasses
import functools
import json
import tracemalloc
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from simcore.adapters import loaders
from simcore.adapters.loaders import read_log_text
from simcore.core import acts
from simcore.core.body.spec import BODY_INSTANCE
from simcore.core.config import T3
from simcore.core.imagination import Imagine
from simcore.core.intents import (
    HOST_COMMAND_RANK,
    KIND_RANK,
    RECORD_VERSION,
    VOCABULARIES,
    VOCABULARY,
    Extinguish,
    Ignite,
    LogRecord,
    Record,
    Strike,
    read_record,
    record_document,
)
from simcore.core.lines import FAILURE_REASONS, AgentFailed, AgentReady, Join, Leave, read_line
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Cylinder
from simcore.core.stimuli.npc_lanes import BodyReading, Produced
from simcore.core.stimuli.schema import read_binding_table
from simcore.core.stimuli.wire import BindingTable
from simcore.host import recorder as recorder_module
from simcore.host.intent_log import FORMS, MAX_LINE_BYTES, Log, TickBatch, TickRule, encode_line, read_log, tick_line
from simcore.host.intent_log_v0 import from_v0, to_v0
from simcore.host.intent_log_v1 import ADDED, from_v1, to_v1
from simcore.host.intent_log_v2 import ADDED as V3_ADDED
from simcore.host.intent_log_v2 import from_v2, to_v2
from simcore.host.lane_chains import NO_LANES, Chains, LaneLine
from simcore.host.log_header import INTENT_LOG, SEM_SLOTS, SEM_VERSIONS, WORLD_KEYS, Forms, Header, sem_of, world_of
from simcore.host.log_step import Ending, TickRaised, raised_name, step_tick
from simcore.host.recorder import Recorder, header_of, tick_line_bytes
from simcore.host.replay import replay
from simcore.protocol.strict_json import decode
from tests._log import (
    ENVIRONMENT,
    INSTANCE,
    ROOT_ID,
    RUN_SEED,
    SHED,
    TICKS,
    WALL_POINT,
    Tape,
    act,
    join,
    laned,
    logged,
    record,
    recorded,
    recorder,
    run,
    session,
    start,
    unnamed,
)
from tests._rows import ProbeRow

FORMATS = Path(__file__).resolve().parent / "fixtures" / "formats" / "v3"
FORMATS_V2 = FORMATS.parent / "v2"  # v2's lines, kept as the reader's migration fixtures (sim_core.md §14)
FORMATS_V1 = FORMATS.parent / "v1"  # v1's lines, kept as the reader's migration fixtures (sim_core.md §14)
FORMATS_V0 = FORMATS.parent / "v0"  # v0's lines, likewise


def _lines(text: str) -> list[dict[str, object]]:
    return [json.loads(line) for line in text.splitlines()]


def _text(docs: list[dict[str, object]]) -> str:
    return "".join(encode_line(d) for d in docs)


def _refused(text: str) -> RefusalCode:
    with pytest.raises(Refused) as caught:
        read_log(text)
    return caught.value.code


def _read(
    doc: object,
    *,
    vocabulary: int = VOCABULARY,
    body_instance_version: int | None = BODY_INSTANCE.version,
    v3: bool = True,
):
    """A line's document read as a current log's header reads it: vocabulary 1, the body-instance format's version, and
    joins carrying their lanes (``v3``; an older log's carry none)."""
    return read_record(doc, "a line", vocabulary=vocabulary, body_instance_version=body_instance_version, join_lanes=v3)


# -- the record --------------------------------------------------------------------------------------------------------

RECORDS: list[Record] = [
    record(Strike(5.0e5, 0.2, None), "wall_end", tick=2, seq=2),
    record(Strike(1.0, 0.1, (11.6, 2.0, 1.5)), "wall_end", tick=2, seq=3, us=99_999),
    record(SHED, "shed", tick=4, seq=5),
    record(Imagine("post", (1.0, 1.0, 0.4), (Cylinder((0.0, 0.0), 0.2, (0.0, 1.0), "wood"),)), "post", tick=5, seq=6),
    act(acts.Kindle(WALL_POINT, 30), tick=6, seq=7),
    act(acts.Douse(WALL_POINT), tick=6, seq=8, actor=2**32 - 1),
    act(acts.Move((3, 4)), tick=7, seq=9),  # canonical: its larger component is 1000
    act(acts.Move(None), tick=7, seq=10),  # stop
    act(acts.MoveTo((1500, 900)), tick=8, seq=11),
    act(acts.Posture("crouch"), tick=8, seq=12),
    act(acts.Gaze(200, -100), tick=8, seq=13),
    act(acts.Grab((3000, 1200, 470)), tick=9, seq=14),
    act(acts.Drop((2700, 1500, 600)), tick=9, seq=15),
    act(acts.Regulate("warmth", "shiver", 1), tick=9, seq=16),
    act(acts.Gaze(0, 0), tick=10, seq=0),  # an actor's first intent may be seq 0
    laned(join(1, tick=1, key="runner_a")),
    AgentReady(apply_tick=1, actor_id=1, npc="runner_a"),
    AgentFailed(apply_tick=12, actor_id=2, npc="runner_b", reason="crashed"),
    Leave(apply_tick=38, actor_id=2**32 - 1),
]


def test_the_round_trip_cases_hold_every_kind_vocabulary_1_logs():
    """The table below is the vocabulary: a kind added to v1 and missing here fails, so its line has a round trip."""
    assert {r.kind for r in RECORDS} == VOCABULARIES[VOCABULARY]


@pytest.mark.parametrize("rec", RECORDS, ids=lambda r: f"{r.kind}-{r.apply_tick}")
def test_every_record_kind_round_trips_through_its_line(rec):
    line = encode_line(record_document(rec))
    assert _read(json.loads(line)) == rec
    assert encode_line(record_document(_read(json.loads(line)))) == line


def test_a_record_carries_boundaries_6_2s_fields_and_a_submit_and_step_hosts_defaults():
    rec = act(acts.Kindle(WALL_POINT, 30), tick=7, seq=1)
    assert set(record_document(rec)) == {
        "schema_version", "kind", "actor_id", "seq", "observed_tick", "issued_tick", "apply_tick", "apply_us",
        "target", "params", "invocation",
    }  # fmt: skip
    assert (rec.schema_version, rec.observed_tick, rec.issued_tick, rec.invocation) == (RECORD_VERSION, 6, 7, None)
    assert rec.target is None  # since record v1: an act aimed at a point names no region
    tracked = LogRecord(7, 0, 1, 2, "ignite", "crate", Ignite(2.0e4, 0.3), observed_tick=3, issued_tick=5)
    assert (tracked.observed_tick, tracked.issued_tick) == (3, 5)


def test_an_intent_issued_with_no_observed_frame_saw_the_frame_before_it():
    """Round 1's Executor S3: with ``issued_tick`` alone, ``observed_tick`` is the tick before it, never the tick
    before application (which would put the observation after the intent)."""
    rec = LogRecord(10, 0, 1, 2, "ignite", "crate", Ignite(2.0e4, 0.3), issued_tick=3)
    assert (rec.observed_tick, rec.issued_tick) == (2, 3)


@pytest.mark.parametrize(
    ("observed", "issued"),
    [(5, 5), (6, 5), (0, 8), (-1, 3)],  # observed before issued, issued no later than applied, ticks from 0
)
def test_a_frame_precedes_its_intent_and_an_intent_its_application(observed, issued):
    with pytest.raises(Refused) as caught:
        LogRecord(7, 0, 1, 2, "ignite", "crate", Ignite(2.0e4, 0.3), observed_tick=observed, issued_tick=issued)
    assert caught.value.code is RefusalCode.OUT_OF_RANGE


@pytest.mark.parametrize(
    "invocation",
    [
        "6f1c2a9e-4b7d-4c1e-9a2b-3d4e5f607182",  # a uuid string: never a stand-in for a pid (boundaries.md §6.2)
        {"invocation_id": "exec-42"},  # an executor-style invocation_id
        7,
    ],
)
def test_a_non_null_invocation_is_refused_until_maxim_has_a_pid(invocation):
    with pytest.raises(Refused) as caught:
        LogRecord(1, 0, 1, 1, "douse", None, acts.Douse(WALL_POINT), invocation=invocation)
    assert caught.value.code is RefusalCode.NOT_A_PID
    doc = {**record_document(act(acts.Douse(WALL_POINT), tick=1, seq=1)), "invocation": invocation}
    with pytest.raises(Refused) as caught:
        _read(doc)
    assert caught.value.code is RefusalCode.NOT_A_PID


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda d: {**d, "schema_version": 3}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "schema_version": True}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "kind": "ignite"}, RefusalCode.UNKNOWN_KIND),  # vocabulary v0's, not v1's
        (lambda d: {**d, "kind": "torch"}, RefusalCode.UNKNOWN_KIND),  # an item type, never a kind
        (lambda d: {**d, "kind": ["douse"]}, RefusalCode.UNKNOWN_KIND),
        (lambda d: {k: v for k, v in d.items() if k != "seq"}, RefusalCode.MISSING_FIELD),
        (lambda d: {**d, "spec_id": "v0:sha256/c14n-1:" + "0" * 64}, RefusalCode.UNKNOWN_FIELD),  # O137
        (lambda d: {**d, "provenance": {"origin": "imagined"}}, RefusalCode.UNKNOWN_FIELD),  # derived, never input
        (lambda d: {**d, "params": {**d["params"], "spec_id": "x"}}, RefusalCode.UNKNOWN_FIELD),
        (lambda d: {**d, "params": []}, RefusalCode.BAD_SHAPE),
        (lambda d: {**d, "target": "crate"}, RefusalCode.BAD_SHAPE),  # an imagine record's target is its object
        (lambda d: {**d, "apply_tick": 0}, RefusalCode.OUT_OF_RANGE),  # tick 0 is construction
        (lambda d: {**d, "apply_tick": 2**53}, RefusalCode.OUT_OF_RANGE),
        (lambda d: {**d, "actor_id": 2**32}, RefusalCode.OUT_OF_RANGE),
        (lambda d: {**d, "seq": 1.0}, RefusalCode.NOT_INT),
        (lambda d: {**d, "target": "a:b"}, RefusalCode.BAD_IDENTITY_KEY),
        (lambda d: {**d, "params": {**d["params"], "primitives": []}}, RefusalCode.MISSING_FIELD),
    ],
)
def test_the_record_reader_refuses_what_no_writer_logs(edit, code):
    """An imagine record carrying a spec id or a provenance field is an unknown field (the content-identity
    checklist's 6c item): both are derived within a segment, never input (ip_and_licensing.md §6)."""
    doc = record_document(record(SHED, "shed", tick=1, seq=1))
    with pytest.raises(Refused) as caught:
        _read(edit(json.loads(json.dumps(doc))))
    assert caught.value.code is code


_KINDLE: dict[str, Any] = record_document(act(acts.Kindle(WALL_POINT, 30), tick=1, seq=1))
_JOIN: dict[str, Any] = laned(join(1, tick=1, key="runner_a")).document()


@pytest.mark.parametrize(
    ("doc", "code", "field"),
    [
        ({**_KINDLE, "target": "wall_south"}, RefusalCode.BAD_SHAPE, None),  # an act aimed at a point names no region
        ({**_KINDLE, "schema_version": 0}, RefusalCode.BAD_SHAPE, None),  # a null target is record v1's
        ({**_KINDLE, "params": {"point_mm": [1, 2, 3]}}, RefusalCode.MISSING_FIELD, "duration_ticks"),
        ({**_KINDLE, "params": {**_KINDLE["params"], "power_w": 1}}, RefusalCode.UNKNOWN_FIELD, None),  # v0's names
        ({**_KINDLE, "params": {"point_mm": [1, 2, 3.5], "duration_ticks": 30}}, RefusalCode.NOT_INT, "point_mm"),
        ({**_KINDLE, "params": {"point_mm": [1, 2, 3], "duration_ticks": 0}}, RefusalCode.OUT_OF_RANGE, None),
        ({**_KINDLE, "kind": "move", "params": {"dir": [0, 0]}}, RefusalCode.OUT_OF_RANGE, "dir"),
        ({**_JOIN, "seq": 1}, RefusalCode.UNKNOWN_FIELD, None),  # a line has no seq: it is never an intent
        ({**_JOIN, "apply_us": 0}, RefusalCode.UNKNOWN_FIELD, None),
        ({**_JOIN, "actor_id": 0}, RefusalCode.OUT_OF_RANGE, "actor_id"),  # ids start at 1
        ({**_JOIN, "bindings": {}}, RefusalCode.BAD_VERSION, None),  # a binding table names its version
        ({**_JOIN, "spawn": "a:b"}, RefusalCode.BAD_IDENTITY_KEY, None),
        ({**_JOIN, "body_key": "caf\u00e9"}, RefusalCode.BAD_IDENTITY_KEY, None),  # its lanes' names hold it (O297)
        ({**_JOIN, "instance": {**_JOIN["instance"], "skin_lab": {"l": 1}}}, RefusalCode.MISSING_FIELD, None),
        ({**_JOIN, "kind": "agent_ready"}, RefusalCode.UNKNOWN_FIELD, None),
        (
            {"kind": "agent_failed", "apply_tick": 1, "actor_id": 1, "npc": "a", "reason": "bored"},
            RefusalCode.OUT_OF_RANGE,
            "reason",
        ),
        ({"kind": "agent_ready", "apply_tick": 1, "actor_id": 1, "npc": "a:b"}, RefusalCode.BAD_IDENTITY_KEY, None),
    ],
)
def test_the_record_reader_refuses_a_v1_act_or_line_no_writer_logs(doc, code, field):
    with pytest.raises(Refused) as caught:
        _read(json.loads(json.dumps(doc)))
    assert caught.value.code is code
    assert field is None or caught.value.field == field


def test_the_record_reader_refuses_a_document_that_is_not_a_mapping():
    """A document that is not a mapping is the wrong shape, refused before its kind is read; a mapping with no kind is
    refused naming ``kind``."""
    raws: list[object] = [[], "join", None]
    for raw in raws:
        with pytest.raises(Refused) as caught:
            _read(raw)
        assert caught.value.code is RefusalCode.BAD_SHAPE
    with pytest.raises(Refused) as caught:
        _read({"schema_version": 1})
    assert (caught.value.code, caught.value.field) == (RefusalCode.UNKNOWN_KIND, "kind")


def test_a_stage_1_value_is_rebuilt_by_its_own_constructor():
    for bad in ("30", 30.0, True):
        with pytest.raises(Refused) as caught:
            _read({**_KINDLE, "params": {"point_mm": list(WALL_POINT), "duration_ticks": bad}})
        assert (caught.value.code, caught.value.field) == (RefusalCode.NOT_INT, "duration_ticks")
    strike = record_document(record(Strike(5.0e5, 0.2, None), "wall_end", tick=1, seq=1))
    for bad in ("2e4", True):  # strike keeps its v0 params in vocabulary 1
        with pytest.raises(Refused) as caught:
            _read({**strike, "params": {"energy_j": bad, "sigma_m": 0.2, "point_m": None}})
        assert caught.value.code is RefusalCode.NOT_FINITE


def test_a_join_line_round_trips_with_its_instance_read_at_the_headers_version():
    """bodies.md §6.2, PR 1 review Wire S4: a join's instance carries no version; it is read at the header's
    ``body_instance``. An instance naming its own version is refused, and so is a join under a header with none."""
    line = laned(join(2, tick=5, key="runner_b"))
    assert _read(json.loads(encode_line(line.document()))) == line
    assert line.instance == INSTANCE
    assert "version" not in line.document()["instance"]  # type: ignore[operator]
    with pytest.raises(Refused) as caught:
        _read({**_JOIN, "instance": {**_JOIN["instance"], "version": BODY_INSTANCE.version}})
    assert (caught.value.code, caught.value.field) == (RefusalCode.UNKNOWN_FIELD, "instance")
    with pytest.raises(Refused) as caught:
        _read(_JOIN, body_instance_version=None)
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_VERSION, "body_instance")


def _line(doc: object, version: int | None = BODY_INSTANCE.version):
    return read_line(doc, "line", body_instance_version=version, lanes=True)


@pytest.mark.parametrize(
    ("doc", "code", "field"),
    [
        ([], RefusalCode.BAD_SHAPE, None),
        ({"kind": "strike"}, RefusalCode.UNKNOWN_KIND, "kind"),  # an intent, never a line
        ({"kind": 7}, RefusalCode.UNKNOWN_KIND, "kind"),
        ({"kind": "leave", "apply_tick": 1}, RefusalCode.MISSING_FIELD, None),
        ({"kind": "leave", "apply_tick": 1, "actor_id": 1, "seq": 1}, RefusalCode.UNKNOWN_FIELD, None),
        ({"kind": "leave", "apply_tick": 0, "actor_id": 1}, RefusalCode.OUT_OF_RANGE, "apply_tick"),
        ({"kind": "leave", "apply_tick": 2**53, "actor_id": 1}, RefusalCode.OUT_OF_RANGE, "apply_tick"),
        ({"kind": "leave", "apply_tick": 1, "actor_id": 0}, RefusalCode.OUT_OF_RANGE, "actor_id"),
        ({"kind": "leave", "apply_tick": 1, "actor_id": 2**32}, RefusalCode.OUT_OF_RANGE, "actor_id"),
        ({"kind": "leave", "apply_tick": 1, "actor_id": 1.0}, RefusalCode.NOT_INT, None),
        ({"kind": "agent_ready", "apply_tick": 1, "actor_id": 1, "npc": "a:b"}, RefusalCode.BAD_IDENTITY_KEY, None),
        (
            {"kind": "agent_failed", "apply_tick": 1, "actor_id": 1, "npc": "a", "reason": "bored"},
            RefusalCode.OUT_OF_RANGE,
            "reason",
        ),
        ({**_JOIN, "spawn": ""}, RefusalCode.BAD_IDENTITY_KEY, None),
        ({**_JOIN, "body_key": None}, RefusalCode.BAD_IDENTITY_KEY, None),
        ({**_JOIN, "bindings": {}}, RefusalCode.BAD_VERSION, None),
        ({**_JOIN, "instance": []}, RefusalCode.BAD_SHAPE, None),
        ({**_JOIN, "instance": {**_JOIN["instance"], "skin_lab": None}}, RefusalCode.BAD_SHAPE, None),
    ],
)
def test_the_line_reader_refuses_each_malformed_line_by_code(doc, code, field):
    with pytest.raises(Refused) as caught:
        _line(json.loads(json.dumps(doc)))
    assert caught.value.code is code
    assert field is None or caught.value.field == field


def test_a_join_is_built_only_from_an_instance_its_format_read():
    """``Join`` takes a ``BodyInstance`` the format read (read_line's), never a raw document: anything else is a
    programming error, not input."""
    assert _line(_JOIN) == laned(join(1, tick=1, key="runner_a"))
    with pytest.raises(TypeError, match="BodyInstance"):
        Join(apply_tick=1, actor_id=1, body_key="a", archetype="human", spawn="runner", instance={})  # type: ignore[arg-type]


def test_a_lifecycle_line_carries_its_reason_s_number_from_1_in_the_closed_order():
    """O221 R3: digest member 5 carries a failed agent's reason as its place in npcs_and_sem §6.6's list, from 1; a
    ready agent's is 0."""
    assert AgentReady(apply_tick=1, actor_id=1, npc="a").reason_number == 0
    numbers = [AgentFailed(apply_tick=1, actor_id=1, npc="a", reason=r).reason_number for r in FAILURE_REASONS]
    assert numbers == [1, 2, 3, 4]
    assert FAILURE_REASONS == ("hung", "crashed", "protocol", "build")


def test_v1_s_migration_adds_v2_s_members_as_null_and_goes_back_to_v1_s_form():
    v1 = {"version": 1, "world": {"scene": "x"}}
    v2 = from_v1(v1)
    assert {k: v2[k] for k in ADDED} == {"body_instance": None, "navigation": None}
    assert to_v1({**v2, "version": 2}) == v1
    assert from_v1({**v1, "navigation": "kept"})["navigation"] == "kept"  # left for v2's schema and to_v1 to refuse


def test_a_line_kind_is_refused_by_name_in_a_vocabulary_0_log():
    for doc in (_JOIN, AgentReady(apply_tick=1, actor_id=1, npc="a").document(), _KINDLE):
        with pytest.raises(Refused, match=r"record kind '\w+' is not in vocabulary 0") as caught:
            _read(doc, vocabulary=0, body_instance_version=None)
        assert (caught.value.code, caught.value.field) == (RefusalCode.UNKNOWN_KIND, "kind")


def test_each_outcome_carries_its_records_id_as_its_receipt_id():
    """boundaries.md §6.1: a receipt names its intent by ``(actor_id, seq)``, refused records' included; a line is
    no intent, so its outcome carries none (delta1_determinism DD-S1)."""
    _, reports = recorded()
    ids = [o.intent for r in reports for o in r.outcomes]
    assert ids == [
        None, None, (1, 1), (9, 1), (9, 2), (9, 3), (1, 2), (1, 3), None, None, (1, 4), (2, 1), (1, 5), (1, 6), (1, 7),
        (1, 8), (1, 9), (1, 10), (1, 11), (1, 12), (1, 13), None, (1, 14), None, (2, 2), (9, 4), (2, 3), (2, 4),
        (9, 5), (2, 5), (2, 6),
    ]  # fmt: skip


def _outcomes(schedule: dict[int, list[Record]], ticks: int) -> list[tuple[int, str, bool, RefusalCode | None]]:
    _, reports = recorded(ticks=ticks, schedule=schedule)
    return [(r.tick, o.affordance, o.success, o.code) for r in reports for o in r.outcomes]


def test_a_join_and_a_leave_of_one_actor_in_one_tick_apply_join_then_leave():
    """A line's rank orders it in its tick (join 0, leave 3): the body joins, then leaves, and has gone by the next
    tick. Submitted the other way round, the batch is out of key order and refused; alone, the leave finds no body."""
    schedule: dict[int, list[Record]] = {
        1: [join(1, tick=1, key="a"), Leave(apply_tick=1, actor_id=1)],
        2: [act(acts.Gaze(0, 0), tick=2, seq=1)],
    }
    assert _outcomes(schedule, 2) == [
        (1, "join", True, None), (1, "leave", True, None), (2, "gaze", False, RefusalCode.NO_BODY),
    ]  # fmt: skip
    with pytest.raises(Refused) as caught:  # submitted leave first: out of key order, refused before it is logged
        recorded(ticks=1, schedule={1: [Leave(apply_tick=1, actor_id=1), join(1, tick=1, key="a")]})
    assert caught.value.code is RefusalCode.BAD_SHAPE
    assert _outcomes({1: [Leave(apply_tick=1, actor_id=1)]}, 1) == [(1, "leave", False, RefusalCode.NO_BODY)]


def test_a_first_join_whose_first_intent_has_seq_0_applies():
    """boundaries.md §6.2: seq counts from 0, so an actor's first intent, in its join's tick or after it, applies."""
    cases: list[tuple[dict[int, list[Record]], int]] = [
        ({1: [join(1, tick=1, key="a"), act(acts.Gaze(0, 0), tick=1, seq=0)]}, 1),
        ({1: [join(1, tick=1, key="a")], 2: [act(acts.Gaze(0, 0), tick=2, seq=0)]}, 2),
    ]
    for schedule, ticks in cases:
        text, reports = recorded(ticks=ticks, schedule=schedule)
        assert [(o.affordance, o.success, o.intent) for r in reports for o in r.outcomes] == [
            ("join", True, None), ("gaze", True, (1, 0)),
        ]  # fmt: skip
        assert read_log(text).batches[-1].records[-1] == schedule[ticks][-1]


def test_host_commands_rank_after_every_world_action():
    assert all(rank < HOST_COMMAND_RANK for rank in KIND_RANK.values())
    assert HOST_COMMAND_RANK == 40  # boundaries.md §6.2


# -- the header --------------------------------------------------------------------------------------------------------


def _head() -> Header:
    return header_of(start(), root_id=ROOT_ID, segment=0, run_seed=RUN_SEED, environment=ENVIRONMENT)


def _header_doc() -> dict[str, object]:
    return _head().document()


def test_the_header_is_its_formats_one_reader_and_round_trips():
    head = _head()
    assert Header.read(json.loads(encode_line(head.document()))) == head
    assert head.document()["version"] == INTENT_LOG.version == 3
    assert (head.vocabulary, head.body_instance) == (VOCABULARY, BODY_INSTANCE.version) == (1, 1)
    assert INTENT_LOG.held_by_others  # bug reports carry logs
    assert not INTENT_LOG.content  # it records the simulation's ticks (O123)
    assert (head.first_tick, head.config, head.environment) == (1, T3, ENVIRONMENT)
    assert set(head.world) == set(WORLD_KEYS)


def test_the_header_carries_the_law_tuple_in_order_and_each_data_file_by_logical_name():
    doc: dict[str, Any] = _header_doc()
    assert [law["name"] for law in doc["laws"]] == ["damage.loads", "heat", "damage.thermal", "tissue"]
    names = [entry["name"] for entry in doc["content"]]
    assert names == [
        "material table", "chemistry", "world limits", "action limits", "recipe", "body archetype", "item type",
        "item type index", "tissue reservoir",
    ]  # fmt: skip
    assert (doc["vocabulary"], doc["tick_digest"], doc["body_instance"]) == (1, "sha256/raw-4", 1)
    assert str(doc["navigation"]).startswith("sha256/c14n-1:")
    assert doc["sem"] == {**dict.fromkeys(doc["sem"]), **SEM_VERSIONS}  # no rows, so no lane (O191); the versions
    assert doc["dx_um"] == 200_000


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda d: {**d, "version": 4}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "tick_digest": "sha256/raw-5"}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "vocabulary": 2}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "body_instance": 1.0}, RefusalCode.NOT_INT),
        (lambda d: {**d, "navigation": "sha1/c14n-1:" + "0" * 64}, RefusalCode.BAD_VERSION),
        (lambda d: {k: v for k, v in d.items() if k != "navigation"}, RefusalCode.MISSING_FIELD),
        (lambda d: {**d, "protocol": 99}, RefusalCode.BAD_VERSION),  # delta round, Wire N4
        (lambda d: {**d, "registry": "sha1/c14n-1:" + "0" * 64}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "sem": {**d["sem"], "lanes": 7}}, RefusalCode.BAD_SHAPE),
        (lambda d: {**d, "rig": "laptop"}, RefusalCode.UNKNOWN_FIELD),  # the rig feeds no physics: dropped (O123)
        (lambda d: {k: v for k, v in d.items() if k != "root_id"}, RefusalCode.MISSING_FIELD),
    ],
)
def test_the_header_reader_refuses_an_unknown_version_scheme_or_field(edit, code):
    with pytest.raises(Refused) as caught:
        Header.read(edit(_header_doc()))
    assert caught.value.code is code


def test_the_world_part_is_the_simulations_identity_and_the_logs_vocabulary_and_protocol():
    sim = start()
    world = world_of(sim)
    assert set(world) == set(WORLD_KEYS)
    assert {k: v for k, v in world.items() if k not in ("vocabulary", "protocol")} == sim.identity
    assert not set(_head().sem) & set(WORLD_KEYS)  # reported, never part of the world (O123, BF1)


def test_a_v2_header_naming_vocabulary_0_reads_and_its_replay_is_refused_naming_vocabulary():
    """bodies.md §6.1: the vocabulary is part of the world. A v2 header may name vocabulary 0 (a v1 log migrated, or
    a host with no bodies), and its records are read in v0's kinds; replaying it against a world that logs v1 is
    refused, naming ``vocabulary``, before any tick runs."""
    lines = _lines(recorded(ticks=1, schedule={})[0])
    head = {**lines[0], "vocabulary": 0}
    log = read_log(_text([head, *lines[1:]]))
    assert log.header.vocabulary == 0
    sim = start()
    with pytest.raises(Refused, match=r"the replay's world is not the log's: vocabulary$") as caught:
        replay(log, sim, environment=ENVIRONMENT)
    assert (caught.value.code, sim.tick) == (RefusalCode.CONTENT_MISMATCH, 1)
    with pytest.raises(Refused, match="line 2: record kind 'join' is not in vocabulary 0") as caught:
        read_log(_text([head, join(1, tick=1, key="a").document(), *lines[1:]]))
    assert caught.value.code is RefusalCode.UNKNOWN_KIND


# -- the log: reading ----------------------------------------------------------------------------------------------


def test_a_recorded_session_reads_back_tick_by_tick():
    text, reports = recorded()
    log, written = read_log(text), logged(session())
    assert isinstance(log, Log)
    assert [b.tick for b in log.batches] == list(range(1, TICKS + 1))
    assert [b.digest for b in log.batches] == [r.digest for r in reports]
    assert [b.records for b in log.batches] == [tuple(written.get(t, [])) for t in range(1, TICKS + 1)]
    assert log.tail == ()
    # tick 1's join opens runner_a's two lanes (npc_lanes.md §2)
    lanes = Chains((), joins_carry_lanes=True).advance(1, reports[0].lanes, {})
    assert [name for name, _ in lanes.lane_chains or ()] == ["runner_a:bound", "runner_a:events"]
    assert log.batches[0] == TickBatch(1, tuple(written[1]), "published", reports[0].digest, lanes=lanes)


def _session_lines() -> list[dict[str, object]]:
    return _lines(recorded()[0])


def _at(lines: list[dict[str, object]], kind: str, tick: int) -> int:
    """The index of the first line of ``kind`` for ``tick`` (a record's ``apply_tick``, a tick line's ``tick``)."""
    return next(
        i for i, d in enumerate(lines) if d.get("kind") == kind and tick in (d.get("apply_tick"), d.get("tick"))
    )


_LINES = _session_lines()
T1 = _at(_LINES, "tick_digest", 1)  # tick 1's tick line, after its join and agent_ready lines
R = _at(_LINES, "move_to", 2)  # tick 2's one record
T = _at(_LINES, "tick_digest", 2)  # and its tick line
assert (T1, R, T) == (3, 4, 5)


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda ls: ls[:T1] + ls[T1 + 1 :], RefusalCode.BAD_SHAPE),  # tick 1's line gone: tick 2's comes when 1 is due
        (lambda ls: [*ls[:R], ls[T], ls[R], *ls[T + 1 :]], RefusalCode.BAD_SHAPE),  # a record after its tick's line
        (lambda ls: [*ls, ls[R], {**ls[T], "tick": TICKS + 1}], RefusalCode.BAD_SHAPE),  # the next tick holds a tick-2
        (lambda ls: [*ls, ls[1], {**ls[T], "tick": TICKS + 1}], RefusalCode.BAD_SHAPE),  # ... a tick-1 line
        (lambda ls: [*ls, {**ls[R], "apply_tick": TICKS + 1}, {**ls[T], "tick": TICKS + 1}], RefusalCode.DUPLICATE_KEY),
        (lambda ls: [*ls[:R], {**ls[R], "apply_us": 100_000}, *ls[R + 1 :]], RefusalCode.OUT_OF_RANGE),
        (lambda ls: [*ls[:R], {**ls[R], "schema_version": 0}, *ls[R + 1 :]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:T], {**ls[T], "digest": None}, *ls[T + 1 :]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:T], {**ls[T], "digest": "ab"}, *ls[T + 1 :]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:T], {**ls[T], "status": "skipped"}, *ls[T + 1 :]], RefusalCode.UNKNOWN_KIND),
        (lambda ls: [*ls[:T], {**ls[T], "raised": "ValueError"}, *ls[T + 1 :]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:T], {**ls[T], "status": "unpublished", "raised": "E"}, *ls[T + 1 :]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:T], {**ls[T], "extra": 1}, *ls[T + 1 :]], RefusalCode.UNKNOWN_FIELD),
    ],
)
def test_the_log_reader_refuses_lines_out_of_their_order_or_shape(edit, code):
    assert _refused(_text(edit(_session_lines()))) is code


def test_a_record_line_at_another_record_version_than_its_logs_is_refused():
    lines = _session_lines()
    lines[R] = record_document(record(Strike(5.0e5, 0.2, None), "wall_end", tick=2, seq=1))
    (strike,) = read_log(_text(lines)).batches[1].records
    assert isinstance(strike, LogRecord)
    assert strike.schema_version == 2  # a v3 log's strike reads at record v2 (O272)
    for older in (0, 1):
        lines[R] = {**lines[R], "schema_version": older}
        with pytest.raises(Refused, match=f"line {R + 1}: ") as caught:
            read_log(_text(lines))
        assert caught.value.code is RefusalCode.BAD_VERSION


@pytest.mark.parametrize(("kind", "tick"), [("posture", 20), ("join", 1)])
def test_records_and_lines_in_a_tick_must_be_in_key_order(kind, tick):
    """Two records of tick 20 (one actor's seqs), or tick 1's join and agent_ready (rank 0 before rank 1)."""
    lines = _session_lines()
    i = _at(lines, kind, tick)
    lines[i], lines[i + 1] = lines[i + 1], lines[i]
    assert _refused(_text(lines)) is RefusalCode.BAD_SHAPE


def test_two_lines_of_one_kind_for_one_actor_in_one_tick_are_refused_by_the_reader_and_the_recorder():
    """A line's key has no seq, so a second ``agent_ready`` for one actor in one tick has the first's key: the strict
    key order refuses it (sim_core §14), when read and before it is logged."""
    lines = _session_lines()
    ready = _at(lines, "agent_ready", 1)
    with pytest.raises(Refused, match=f"line {ready + 2}: ") as caught:
        read_log(_text([*lines[: ready + 1], lines[ready], *lines[ready + 1 :]]))
    assert caught.value.code is RefusalCode.BAD_SHAPE
    tape = Tape()
    sim = start()
    rec = recorder(sim, tape)
    ready_line = AgentReady(apply_tick=1, actor_id=1, npc="runner_a")
    with pytest.raises(Refused) as caught:
        rec.step([join(1, tick=1, key="runner_a"), ready_line, ready_line])
    assert (caught.value.code, len(tape.lines), sim.tick) == (RefusalCode.BAD_SHAPE, 1, 1)
    rec.step([join(1, tick=1, key="runner_a"), ready_line, AgentReady(apply_tick=1, actor_id=2, npc="runner_b")])
    assert sim.tick == 2  # one per actor: two actors' lines in one tick are two keys


def test_a_rolled_back_tick_is_the_logs_last_line():
    lines = _session_lines()
    lines[T1] = tick_line(1, "rolled_back", None, "ValueError")
    assert _refused(_text(lines)) is RefusalCode.BAD_SHAPE
    assert read_log(_text(lines[: T1 + 1])).batches[-1].raised == "ValueError"


def test_a_line_must_be_its_own_c14n_1_text():
    text = recorded()[0]
    first, rest = text.split("\n", 1)
    assert _refused(json.dumps(json.loads(first), indent=1).replace("\n", "") + "\n" + rest) is RefusalCode.BAD_SHAPE
    assert _refused(text.replace('"seq":1', '"seq":1.0', 1)) is RefusalCode.NOT_INT  # canonical, but a float
    assert _refused(text[:-1]) is RefusalCode.BAD_SHAPE  # the last line's newline
    with pytest.raises(Refused, match=f"intent log line {text.count(chr(10))}: every line ends"):
        read_log(text[:-1])
    assert _refused(text.replace('{"actor_id":1,', '{"actor_id":1,"actor_id":1,', 1)) is RefusalCode.BAD_JSON
    assert _refused(text + "\n") is RefusalCode.BAD_JSON  # an empty line is no document
    assert _refused('{"k":NaN}\n') is RefusalCode.BAD_JSON


def test_a_log_ending_mid_tick_keeps_its_last_records_as_its_tail():
    text = recorded(ticks=20)[0]
    lines = text.splitlines(keepends=True)
    log = read_log("".join(lines[:-1]))  # tick 20's line lost: its two records are the tail
    assert log.tail == tuple(logged(session())[20])
    assert [r.intent for r in log.tail if isinstance(r, LogRecord)] == [(1, 5), (1, 6)]
    assert log.batches[-1].tick == 19
    swapped = "".join([*lines[:-3], lines[-2], lines[-3]])  # the tail is still held to the tick rule
    assert _refused(swapped) is RefusalCode.BAD_SHAPE
    lines = recorded(ticks=12)[0].splitlines(keepends=True)
    tail = read_log("".join(lines[:-1])).tail
    assert tail == tuple(logged(session())[12])  # a tail of lines: a join and its agent's fault


_SESSION = _lines(recorded(ticks=13)[0])  # its header, then the session's lines, records and tick lines


def _paths(value: object, path: tuple[object, ...] = ()) -> list[tuple[object, ...]]:
    if isinstance(value, dict):
        return [path] + [p for k, v in value.items() for p in _paths(v, (*path, k))]
    if isinstance(value, list):
        return [path] + [p for i, v in enumerate(value) for p in _paths(v, (*path, i))]
    return [path]


_PATHS = [(i, path) for i, doc in enumerate(_SESSION) if i for path in _paths(doc) if path]  # past the header
_VALUE = st.one_of(
    st.none(),
    st.booleans(),
    st.sampled_from([0, 1, -1, 2, 2**31 - 1, 2**31, 2**32 - 1, 2**32, 2**53 - 1, 99_999, 100_000]),
    st.integers(-(2**53) + 1, 2**53 - 1),
    st.floats(allow_nan=False, allow_infinity=False, width=64),
    st.sampled_from(
        [
            "",
            "crate",
            "wall_end",
            "a:b",
            "ignite",
            "douse",
            "strike",
            "imagine",
            "kindle",
            "move",
            "join",
            "leave",
            "agent_ready",
            "runner_a",
            "human",
            "published",
            "x" * 70,
        ]
    ),
    st.builds(list),  # a fresh container each draw: `st.just` shares one between examples
    st.builds(dict),
)
_SEQS = [(i, path) for i, path in _PATHS if path == ("seq",)]
_EDIT = st.one_of(
    st.tuples(st.just("set"), st.sampled_from(_PATHS), _VALUE),
    st.tuples(st.just("set"), st.sampled_from(_SEQS), st.integers(1, 5)),  # an id the session already uses
    st.tuples(st.just("drop"), st.sampled_from(_PATHS), st.none()),
    st.tuples(st.just("swap"), st.sampled_from(_PATHS), st.integers(1, len(_SESSION) - 1)),
)


def _get(doc: Any, path: tuple[object, ...]) -> Any:
    for key in path:
        doc = doc[key]
    return doc


def _edited(edits: list[tuple[str, tuple[int, tuple[object, ...]], object]]) -> str:
    """The session with each edit made to its decoded values, every line written again in c14n-1, so an edit
    reaches the record and tick readers and the tick rule rather than dying in the JSON parser."""
    docs = copy.deepcopy(_SESSION)
    for op, (line, path), arg in edits:
        if op == "swap":
            docs[line], docs[int(arg)] = docs[int(arg)], docs[line]  # type: ignore[call-overload]
            continue
        try:
            parent = _get(docs[line], path[:-1])
        except (KeyError, IndexError, TypeError):  # an earlier edit moved or removed this path: nothing to edit
            continue
        if op == "drop" and isinstance(parent, dict):
            parent.pop(path[-1], None)
        elif op == "set":
            _put(parent, path[-1], arg)
    return _text(docs)


def _put(parent: object, key: object, value: object) -> None:
    if isinstance(parent, list):
        if isinstance(key, int) and key < len(parent):
            parent[key] = value
        return
    if isinstance(parent, dict) and isinstance(key, str):  # an int key named a list an earlier edit replaced
        parent[key] = value


def test_the_fuzzs_edits_always_write_a_log_and_never_share_a_value_between_examples() -> None:
    """The gate on afdaaa2 failed here, in the fuzz's own writer, not the reader: `st.just({})` handed every example
    one dict, and an edit that set a list's index inside a `{}` an earlier edit had put there wrote an int key c14n-1
    can't encode. The int key also stayed in that shared dict for later examples."""
    i, path = next((i, p) for i, p in _PATHS if isinstance(p[-1], int))
    _edited([("set", (i, path[:-1]), {}), ("set", (i, path), 5)])  # writes: the index of a gone list isn't set


@given(st.lists(_VALUE, min_size=20, max_size=40))
def test_the_fuzz_draws_a_fresh_container_each_time(values: list[object]) -> None:
    mutable = [v for v in values if isinstance(v, (dict, list))]
    assert len({id(v) for v in mutable}) == len(mutable)


# Reach, recounted over the 300 examples on 5b PR (2)'s session (13 ticks: lines, record v1 acts and v0-param kinds),
# with a spy on `read_log` from a pytest plugin, so the test's source and so its derandomized examples are unchanged
# (a comment here is outside its source): none refused as bad JSON; bad_shape 126, missing_field 66, duplicate_key
# 26, not_int 16, unknown_kind 16, bad_identity_key 5, bad_version 3, not_finite 3, out_of_range 2, unknown_field 1,
# bad_name 1, and 35 read whole. On 5a's 9-tick session it was duplicate_key 71, bad_shape 71, missing_field
# 66, not_int 15, unknown_kind 14, bad_identity_key 9, unknown_field 8, not_finite 6, bad_version 2, out_of_range 2,
# not_a_pid 1, 35 read whole: a join's nested instance adds paths, so fewer edits land on seq and version.
@settings(max_examples=300, deadline=None)
@given(st.lists(_EDIT, min_size=1, max_size=3))
def test_the_log_reader_reads_or_refuses_any_edit_of_a_real_log_and_never_crashes(edits):
    """A log is held by strangers (Trust NIT 4): any log gets a Log or a coded refusal, nothing else. Edits change,
    drop or swap decoded values past the header of a recorded session and write each line again in c14n-1, so they
    reach the typed readers and the tick rule (delta round, Trust B: a text-level fuzz died in the parser). A KeyError
    planted in place of the range, duplicate-intent, due-tick or one-form refusal turned it red."""
    with contextlib.suppress(Refused):  # a refusal is an answer; any other exception fails the test
        read_log(_edited(edits))


# -- the file gates a log and its world's documents pass ---------------------------------------------------------------


def test_a_log_file_is_read_whole_under_its_budget(tmp_path, monkeypatch):
    text = recorded(ticks=3)[0]
    (path := tmp_path / "session.log").write_text(text)
    assert read_log(read_log_text(path)).batches == read_log(text).batches
    monkeypatch.setattr(loaders, "MAX_LOG_BYTES", len(text.encode()) - 1)
    with pytest.raises(Refused) as caught:
        read_log_text(path)
    assert caught.value.code is RefusalCode.OVER_BUDGET


# -- the log: writing --------------------------------------------------------------------------------------------------


def test_the_recorder_writes_the_header_first_and_each_tick_once():
    text, _ = recorded(ticks=3)
    docs = _lines(text)
    assert (docs[0]["version"], docs[0]["first_tick"]) == (3, 1)
    assert [d["tick"] for d in docs if d.get("kind") == "tick_digest"] == [1, 2, 3]


def test_the_recorder_refuses_a_batch_its_reader_would_refuse_before_logging_it():
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    for bad in (
        [_douse(tick=2, seq=1)],  # the wrong tick
        [_douse(tick=1, seq=2), _douse(tick=1, seq=1)],  # order
        [_douse(tick=1, seq=1), _douse(tick=1, seq=1, us=5)],  # one intent twice
        [record(Ignite(2.0e4, 0.3), "crate", tick=1, seq=1)],  # vocabulary 0's kind in a vocabulary-1 log
        [record(Extinguish(), "crate", tick=1, seq=1)],
    ):
        with pytest.raises(Refused):
            rec.step(bad)
    with pytest.raises(TypeError):
        rec.step([object()])  # type: ignore[list-item]
    assert (len(tape.lines), sim.tick) == (1, 1)  # the header only: nothing logged, nothing stepped
    rec.step([_douse(tick=1, seq=1)])
    with pytest.raises(Refused) as caught:  # one intent id per log, across ticks
        rec.step([_douse(tick=2, seq=1)])
    assert caught.value.code is RefusalCode.DUPLICATE_KEY


def _douse(*, tick: int, seq: int, us: int = 0) -> LogRecord:
    return act(acts.Douse(WALL_POINT), tick=tick, seq=seq, us=us)


def test_the_recorders_header_is_its_simulations_from_its_next_tick():
    sim = start()
    sim.step([])
    rec = recorder(sim, Tape(), segment=3)
    assert (rec.header.first_tick, rec.header.document()["segment"]) == (2, 3)
    assert rec.header.world == _head().world


def test_a_simulation_stepped_around_its_recorder_closes_the_log():
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    rec.step([])
    sim.step([])
    with pytest.raises(RuntimeError, match="tick 3, its log at 2"):
        rec.step([])
    with pytest.raises(RuntimeError, match="closed"):
        rec.step([])
    assert len(tape.lines) == 2  # the header and tick 1


def test_a_record_whose_line_passes_a_lines_budget_is_refused_before_it_is_logged(monkeypatch):
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    monkeypatch.setattr(recorder_module, "MAX_LINE_BYTES", 64)
    with pytest.raises(Refused) as caught:
        rec.step([record(SHED, "shed", tick=1, seq=1)])
    assert (caught.value.code, len(tape.lines), sim.tick) == (RefusalCode.OVER_BUDGET, 1, 1)


def test_a_record_its_reader_reads_as_another_is_refused(monkeypatch):
    sim = start()
    rec = recorder(sim, Tape())
    other = _douse(tick=1, seq=2)
    monkeypatch.setattr(recorder_module, "read_record", lambda doc, where, **header: other)
    with pytest.raises(Refused) as caught:
        rec.step([_douse(tick=1, seq=1)])
    assert caught.value.code is RefusalCode.BAD_SHAPE


@pytest.mark.parametrize(
    "stores",
    [{("warmth", "core"): 1.5, ("energy", "glycogen"): 2.5}, {("warmth", "core"): 37}],
    ids=["unsorted", "an int value"],
)
def test_a_join_whose_line_its_reader_would_not_write_again_is_refused_before_anything_is_logged(stores):
    """Determinism S1 (PR 2 review): equal records, but not one line. `BodyInstance`'s constructor normalises nothing,
    so its stores' order and an int value survive into the line, which the reader refuses ("not the line its record
    writes"); the recorder refuses it first. Plant: drop the re-encoding check in `recorder._line`, and the tick is
    logged and stepped (red)."""
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    raw = dataclasses.replace(INSTANCE, initial_stores=stores)
    line = dataclasses.replace(join(1, tick=1, key="runner_a"), instance=raw)
    with pytest.raises(Refused, match="another record") as caught:
        rec.step([line])
    assert (caught.value.code, len(tape.lines), sim.tick) == (RefusalCode.BAD_SHAPE, 1, 1)


def test_a_tick_that_could_take_the_log_past_its_budget_is_refused_before_anything_happens(monkeypatch):
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    monkeypatch.setattr(recorder_module, "MAX_LOG_BYTES", len(tape.text.encode()) + 10)
    with pytest.raises(Refused, match="next segment") as caught:
        rec.step([])
    assert (caught.value.code, len(tape.lines), sim.tick) == (RefusalCode.OVER_BUDGET, 1, 1)
    monkeypatch.undo()
    rec.step([])  # refused before the log closed: the log goes on once the tick fits
    assert sim.tick == 2


def test_the_recorder_reserves_a_tick_line_with_every_lanes_chain(monkeypatch):
    """DE N5, DW D5 on the shipped path (code round E1, delta X2): the budget a tick is checked against reserves the
    tick line with every lane's chain, exactly: a byte short is refused, and the reserve itself fits. Plants: reserve
    ``tick_line_bytes(())``, or the first lane's chain alone, and the byte-short tick fits (red)."""
    rows = (ProbeRow(), ProbeRow(name="probe_" + "x" * 40))
    reserve = tick_line_bytes(tuple(sorted(row.name for row in rows)))
    for spare, refused in ((-1, True), (0, False)):
        tape = Tape()
        rec = recorder(start(rows=rows), tape)
        monkeypatch.setattr(recorder_module, "MAX_LOG_BYTES", len(tape.text.encode()) + reserve + spare)
        with pytest.raises(Refused, match="next segment") if refused else contextlib.nullcontext() as caught:
            rec.step([])
        assert caught is None or caught.value.code is RefusalCode.OVER_BUDGET


def test_a_header_line_past_its_budget_is_refused_before_it_is_written(monkeypatch):
    """Code round W5, N1, TB3, A5: the writer never writes a header its reader would refuse."""
    monkeypatch.setattr(recorder_module, "MAX_LINE_BYTES", 1024)
    tape = Tape()
    with pytest.raises(Refused, match="header passes") as caught:
        recorder(start(), tape)
    assert (caught.value.code, tape.lines) == (RefusalCode.OVER_BUDGET, [])


def test_every_version_the_log_reads_has_its_line_forms():
    """Code round A3: one table says how each version's lines are written and read, so a new version can't be read
    in another's form. Plant: drop v0's row, and a v0 log can't be read (red, in the v0 tests)."""
    assert set(FORMS) == {INTENT_LOG.version, *INTENT_LOG.migrations}


class Planted(RuntimeError):
    pass


def test_the_tick_rule_closes_ticks_in_order_and_refuses_after_a_rolled_back_one():
    rule = TickRule(_head())
    batch = [_douse(tick=1, seq=1)]
    rule.check(batch, ["r0"])
    assert (rule.close(batch, Ending("published", bytes(32))), rule.tick) == (1, 2)
    with pytest.raises(Refused, match="r0: intent") as caught:  # one id per log, across ticks
        rule.check([_douse(tick=2, seq=1)], ["r0"])
    assert caught.value.code is RefusalCode.DUPLICATE_KEY
    rule.close([], Ending("rolled_back", None, "Planted"))
    with pytest.raises(Refused, match="rolled-back"):
        rule.check([], ["the batch"])


class Odd(Exception):
    pass


Odd.__name__ = "Bad:Näme " + "x" * 80  # a class name its tick line can't hold as it is


def test_an_exceptions_class_is_named_as_a_wire_name_its_reader_takes():
    name = raised_name(Odd())
    assert (name[:9], len(name)) == ("Bad_N_me_", 64)
    assert raised_name(Planted()) == "Planted"
    assert read_log(_text([_header_doc(), tick_line(1, "rolled_back", None, name)])).batches[0].raised == name


class Escaped(Exception):
    pass


Escaped.__name__ = '"\\' * 40  # characters c14n writes as two bytes each


def test_a_crashed_ticks_line_fits_the_writers_bound_on_a_tick_line():
    """Delta round, Wire D1: a class name of quotes and backslashes would have written a tick line 64 bytes past the
    bound the writer reserves, so a log at its budget could end past it."""
    line = encode_line(tick_line(2**53 - 1, "rolled_back", None, raised_name(Escaped())))
    assert len(line.encode()) <= recorder_module.tick_line_bytes(())


def test_each_refusal_names_the_line_at_fault():
    """Round 1's Trust S1: a refusal names its line, whatever reader refused it."""
    lines = _lines(recorded(ticks=3)[0])
    cases = {
        R + 1: {**lines[R], "actor_id": True},  # the record reader
        2: {**lines[1], "actor_id": True},  # the line reader (a join)
        T1 + 1: {**lines[T1], "digest": "ab"},  # the tick line's reader
    }
    for at, doc in cases.items():
        edited = [*lines[: at - 1], doc, *lines[at:]]
        with pytest.raises(Refused, match=f"^intent log line {at}: "):
            read_log(_text(edited))


def test_a_record_or_header_in_another_form_than_its_value_writes_is_refused():
    """Round 1's Trust NIT 1 and Executor N1: one log, one spelling. A record whose omitted default reads back as the
    same value, or a header with an integer where a real goes, is refused, so two byte-different logs can't replay
    as one session."""
    lines = _lines(recorded(ticks=3)[0])
    with pytest.raises(Refused, match=rf"line {R + 1}: .*not the line its record writes") as caught:
        read_log(_text([*lines[:R], {**lines[R], "observed_tick": None}, *lines[R + 1 :]]))
    assert caught.value.code is RefusalCode.BAD_SHAPE
    move = record_document(act(acts.Move((3, 4)), tick=2, seq=1))  # read back canonical: (750, 1000)
    with pytest.raises(Refused, match=rf"line {R + 1}: .*not the line its record writes"):
        read_log(_text([*lines[:R], {**move, "params": {"dir": [3, 4]}}, *lines[R + 1 :]]))
    constants = {"k_tolerance": 1, "k_omega_error": 0.5, "event_byte_budget": 1, "max_cognition_divisor": 1,
                 "max_emitters": 1, "refresh_and_clustering": "sha256/c14n-1:" + "0" * 64,
                 "cutoff_floors": "sha256/c14n-1:" + "0" * 64}  # fmt: skip
    head = {**lines[0], "sem": {**lines[0]["sem"], "constants": constants}}  # type: ignore[dict-item]
    with pytest.raises(Refused, match=r"line 1: .*not the line its header writes"):
        read_log(_text([head, *lines[1:]]))


def test_a_log_refused_at_line_1_reads_nothing_after_it():
    """Round 1's Trust S2: lines are read one at a time, so a budget-sized log of bare newlines costs line 1, not a
    list of every line (an eager split of this text allocates about 32 MiB of references)."""
    text = "\n" * 2**22
    tracemalloc.start()
    try:
        with pytest.raises(Refused):
            read_log(text)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak < 2**20, peak


def test_step_tick_says_how_a_tick_ended(monkeypatch):
    sim = start()
    ending, report = step_tick(sim, ())
    assert ending == Ending("published", report.digest)
    monkeypatch.setattr(sim, "_run", lambda *a, **k: (_ for _ in ()).throw(Planted("window")))
    with pytest.raises(TickRaised) as caught:  # a tick with a record opens the window
        step_tick(sim, (_douse(tick=2, seq=1),))
    assert caught.value.ending == Ending("rolled_back", None, "Planted")
    assert isinstance(caught.value.error, Planted)


def test_the_recorder_takes_every_collaborator_by_keyword():
    with pytest.raises(TypeError):
        Recorder(start(), root_id=ROOT_ID, segment=0, environment=ENVIRONMENT)  # type: ignore[call-arg]
    with pytest.raises(ValueError, match="without its documents"):  # no identity, no header
        Recorder(unnamed(), root_id=ROOT_ID, segment=0, run_seed=RUN_SEED, environment=ENVIRONMENT, sink=Tape())


def test_a_publication_that_raises_logs_its_committed_tick_with_no_digest(monkeypatch):
    """The checklist's PR 4a deferral: a publication that raises leaves its tick committed with no report. The log
    keeps the tick, unpublished, and the next tick's digest covers its state (sim_core.md §14)."""
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    original = sim._publish

    def raise_once(tick, work):
        monkeypatch.setattr(sim, "_publish", original)
        raise Planted("publication")

    monkeypatch.setattr(sim, "_publish", raise_once)
    with pytest.raises(Planted):
        rec.step(session()[1])
    assert sim.tick == 2  # the tick committed
    rec.step([])
    log = read_log(tape.text)
    assert [(b.status, b.raised, b.digest is None) for b in log.batches] == [
        ("unpublished", "Planted", True),
        ("published", None, False),
    ]


def test_a_step_that_raises_before_it_commits_ends_the_log(monkeypatch):
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    run(rec, 2, session())
    monkeypatch.setattr(sim, "_run", lambda *a, **k: (_ for _ in ()).throw(Planted("window")))
    with pytest.raises(Planted):
        rec.step([record(Strike(5.0e5, 0.2, None), "crate", tick=3, seq=9)])
    assert sim.tick == 3  # rolled back: the tick never happened
    with pytest.raises(RuntimeError, match="rolled-back"):
        rec.step([])
    last = read_log(tape.text).batches[-1]
    assert (last.tick, last.status, last.raised, len(last.records)) == (3, "rolled_back", "Planted", 1)


def test_an_interrupt_mid_step_leaves_the_log_ending_mid_tick(monkeypatch):
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    monkeypatch.setattr(sim, "step", lambda records: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt):
        rec.step(session()[1])
    assert read_log(tape.text).tail == tuple(logged(session())[1])
    monkeypatch.undo()
    with pytest.raises(RuntimeError, match="closed"):  # a retry would log the batch twice (delta round, Executor S3)
        rec.step(session()[1])
    assert read_log(tape.text).tail == tuple(logged(session())[1])


# -- golden lines (tests/fixtures/formats/v3/, and v0's, v1's and v2's kept as the migration's fixtures) ------------


@dataclasses.dataclass(frozen=True)
class _GoldenProducer:
    """A producer's identity, for the goldens' keys: no golden steps it."""

    name: str = "golden"
    reduce_version: int = 0
    events_version: int = 0

    def produce(self, reading: BodyReading, table: BindingTable) -> Produced:
        raise AssertionError("a golden's producer only names itself")


_GOLDEN_TABLE = read_binding_table(json.loads((FORMATS_V1 / "binding_table.json").read_text()))
_GOLDEN_JOIN = join(1, tick=1, key="runner_a")
_GOLDEN_KEYS = start(producer=_GoldenProducer()).lanes.joining("runner_a", _GOLDEN_TABLE)
GOLDEN_RECORD = record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=2)
GOLDEN_RECORDS: dict[str, Record] = {
    "intent_log_record.json": GOLDEN_RECORD,  # record v1: a kind that names its region keeps v0's params
    "intent_log_act.json": act(acts.Kindle(WALL_POINT, 30), tick=3, seq=3),  # a v1 act: a null target
    "intent_log_join.json": laned(_GOLDEN_JOIN),  # a line: its instance at the header's version
    # v3's non-null forms (code review, Wire S-6): a record v2 pid, and a join's table with the keys a world gives it
    "intent_log_record_pid.json": dataclasses.replace(GOLDEN_RECORD, invocation="runner_a:" + "0f" * 16 + ":7"),
    "intent_log_join_bound.json": dataclasses.replace(_GOLDEN_JOIN, bindings=_GOLDEN_TABLE).stamped(_GOLDEN_KEYS),
}
GOLDEN: dict[str, Callable[[], dict[str, object]]] = {
    "intent_log_header.json": lambda: Header.read(_golden_header_doc()).document(),
    "intent_log_header_restored.json": lambda: Header.read(_restored_header_doc()).document(),
    **{name: functools.partial(record_document, rec) for name, rec in GOLDEN_RECORDS.items()},
    "intent_log_tick.json": lambda: tick_line(
        1,
        "published",
        bytes(range(32)),
        lanes=Chains(("probe",), joins_carry_lanes=True).advance(1, (("probe", bytes(range(32, 64))),), {}),
    ),
    "intent_log_tick_npc.json": lambda: tick_line(1, "published", bytes(range(32)), lanes=_npc_chains()),
}
GOLDEN_LANE = {"name": "probe", "derivation_version": 0, "producers": [{"law": "heat", "version": 1}]}


def _golden_header_doc() -> dict[str, object]:
    """The header golden: one row lane listed, so its entry's form is pinned and the tick golden's chains are due."""
    doc: dict[str, Any] = _header_doc()
    return {**doc, "sem": {**doc["sem"], "lanes": [GOLDEN_LANE]}}


def _restored_header_doc() -> dict[str, object]:
    """A restored segment's header golden: a world with a producer, runner_a's two lanes standing with their keys."""
    doc: dict[str, Any] = _golden_header_doc()
    standing = [{"name": name, "key": key} for name, key in _GOLDEN_KEYS]
    producer = {"name": "golden", "reduce_version": 0, "events_version": 0}
    return {**doc, "producer": producer, "sem": {**doc["sem"], "standing": standing}}


def _npc_chains() -> LaneLine:
    """A first published line's chains: the row lane and runner_a's two per-NPC lanes, by name."""
    digests = (("probe", bytes(range(32, 64))), ("runner_a:bound", bytes(range(64, 96))),
               ("runner_a:events", bytes(range(96, 128))))  # fmt: skip
    return Chains(("probe",), ("runner_a:bound", "runner_a:events"), joins_carry_lanes=True).advance(1, digests, {})


@pytest.mark.parametrize("name", sorted(GOLDEN))
def test_each_golden_line_is_what_the_writer_writes_and_reads_back(name):
    """Committed as written: a change to a line's form fails here, and needs a version bump or a migration
    (AGENTS.md, "Every format is versioned"). Regenerate one with ``encode_line(GOLDEN[name]())``. Read as a host
    reads a log: its bytes through the file gate, no newline translation, and the wire's strict decoder."""
    text = read_log_text(FORMATS / name)
    assert text == encode_line(GOLDEN[name]())
    doc = decode(text[:-1], max_bytes=MAX_LINE_BYTES)
    if name.startswith("intent_log_header"):
        assert encode_line(Header.read(doc).document()) == text
    elif name in GOLDEN_RECORDS:
        assert _read(doc) == GOLDEN_RECORDS[name]
    else:
        restored = name == "intent_log_tick_npc.json"
        head = _restored_header_doc() if restored else _golden_header_doc()
        (batch,) = read_log(encode_line(head) + text).batches
        assert batch.digest == bytes(range(32))
        npc = ["runner_a:bound", "runner_a:events"] if restored else []
        assert [name for name, _ in batch.lanes.lane_chains or ()] == ["probe", *npc]


def test_a_v0_log_reads_each_line_in_its_own_form_and_migrates():
    """sim_core.md §14's "Versions" (O191): v0's committed lines, never rewritten, read as a log; the header migrates
    through v1 to v2, renaming `vocabulary` to `binding_vocabulary` and gaining v2's world members as null, and the
    tick line gains null lanes."""
    header, tick = (read_log_text(FORMATS_V0 / n) for n in ("intent_log_header.json", "intent_log_tick.json"))
    log = read_log(header + tick)
    assert log.header.document()["version"] == 3
    assert (log.header.vocabulary, log.header.body_instance, log.header.world["navigation"]) == (0, None, None)
    assert log.header.sem == dict.fromkeys(f.name for f in SEM_SLOTS.fields)
    assert log.header.lanes == ()
    (batch,) = log.batches
    assert (batch.digest, batch.lanes) == (bytes(range(32)), NO_LANES)


def test_a_v1_log_reads_each_line_in_its_own_form_and_migrates():
    """sim_core.md §14's "Versions": v1's committed lines (5a's), never rewritten, read as a log. The header gains
    v2's world members as null (`intent_log_v1.ADDED`), so its replay is refused by its world part; it keeps
    vocabulary 0, so its record line is a record v0 line in v0's kinds, and a join in its log is refused by name."""
    header, tick = (read_log_text(FORMATS_V1 / n) for n in ("intent_log_header.json", "intent_log_tick.json"))
    log = read_log(header + tick)
    assert log.header.document()["version"] == 3
    assert (log.header.vocabulary, log.header.body_instance) == (0, None)
    assert {k: log.header.world[k] for k in ADDED} == dict.fromkeys(ADDED)
    assert encode_line(FORMS[1][0](log.header.document(), json.loads(header))) == header  # held to v1's one form
    (batch,) = log.batches
    assert batch.digest == bytes(range(32))
    assert [name for name, _ in batch.lanes.lane_chains or ()] == ["probe"]
    line = read_log_text(FORMATS_V1 / "intent_log_record.json")
    v0_record = LogRecord(3, 0, 1, 2, "strike", "wall_end", Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), schema_version=0)
    assert _read(json.loads(line), vocabulary=0, body_instance_version=None) == v0_record
    with pytest.raises(Refused, match="line 2: record kind 'join' is not in vocabulary 0") as caught:
        read_log(header + encode_line(_JOIN) + tick)
    assert caught.value.code is RefusalCode.UNKNOWN_KIND
    sim = start()
    with pytest.raises(Refused, match="the replay's world is not the log's: ") as caught:
        replay(log, sim, environment=ENVIRONMENT)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH
    assert {"body_instance", "navigation", "vocabulary"} <= set(str(caught.value).rsplit(": ", 1)[1].split(", "))


def test_a_v2_log_reads_each_line_in_its_own_form_and_migrates():
    """sim_core.md §14's "Versions" (O272): v2's committed lines (5b's), never rewritten, read as a log. The header
    gains v3's run seed and producer as null and trades the host's ``hash_seed`` for a null ``unidata_version``; its
    intents are record v1's, and its joins carry no lanes, so a migrated join opens none (`npc_lanes.md` §2)."""
    header, tick = (read_log_text(FORMATS_V2 / n) for n in ("intent_log_header.json", "intent_log_tick.json"))
    log = read_log(header + tick)
    doc = log.header.document()
    assert doc["version"] == 3
    assert log.header.forms == Forms(record_version=1, joins_carry_lanes=False)
    assert {k: doc[k] for k in V3_ADDED} == dict.fromkeys(V3_ADDED)
    environment: dict[str, object] = doc["environment"]  # type: ignore[assignment]
    assert "hash_seed" not in environment
    assert environment["unidata_version"] is None
    assert encode_line(to_v2(doc, json.loads(header))) == header  # held to v2's one form
    assert from_v2(json.loads(header))["version"] == 2  # the migration renames nothing: the format stamps v3
    (batch,) = log.batches
    assert batch.digest == bytes(range(32))
    for name in ("intent_log_record.json", "intent_log_act.json"):
        assert _read(json.loads(read_log_text(FORMATS_V2 / name)), v3=False).schema_version == 1
    v2_join = _read(json.loads(read_log_text(FORMATS_V2 / "intent_log_join.json")), v3=False)
    assert v2_join == join(1, tick=1, key="runner_a")  # no lanes
    with pytest.raises(Refused) as caught:  # a v2 log's join is never v3's form, nor a v3 log's v2's
        _read(json.loads(read_log_text(FORMATS / "intent_log_join.json")), v3=False)
    assert caught.value.code is RefusalCode.UNKNOWN_FIELD
    with pytest.raises(Refused) as caught:
        _read(json.loads(read_log_text(FORMATS_V2 / "intent_log_join.json")))
    assert caught.value.code is RefusalCode.MISSING_FIELD
    bound = {**json.loads(read_log_text(FORMATS_V2 / "intent_log_join.json")), "bindings": json.loads(
        read_log_text(FORMATS_V1 / "binding_table.json"))}  # fmt: skip
    with pytest.raises(Refused, match="null in a log before v3") as caught:  # a v2 writer logged none (O184)
        _read(bound, v3=False)
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_SHAPE, "bindings")
    v2_cafe = {**json.loads(read_log_text(FORMATS_V2 / "intent_log_join.json")), "body_key": "caf\u00e9"}
    with pytest.raises(Refused, match="a join in a log before v3 whose body_key no lane can name") as caught:  # O297
        _read(v2_cafe, v3=False)
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_IDENTITY_KEY, "body_key")


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda d: {**d, "environment": {**d["environment"], "hash_seed": "a:b"}}, "environment.hash_seed"),
        (lambda d: {**d, "run_seed": 7}, "line 1: not the line its header writes"),
        (lambda d: {**d, "environment": {k: v for k, v in d["environment"].items() if k != "hash_seed"}}, "line 1: "),
    ],
)
def test_a_v2_header_is_held_to_its_own_form(edit, match):
    """A v2 header whose dropped ``hash_seed`` isn't a wire name is refused by name; one holding a v3 member, or
    lacking the ``hash_seed`` v2 wrote, migrates but isn't v2's one form, and is refused at line 1."""
    raw = json.loads(read_log_text(FORMATS_V2 / "intent_log_header.json"))
    tick = read_log_text(FORMATS_V2 / "intent_log_tick.json")
    with pytest.raises(Refused, match=match):
        read_log(encode_line(edit(raw)) + tick)


def test_the_v2_migration_leaves_a_header_without_an_environment_to_the_schema():
    raw = json.loads(read_log_text(FORMATS_V2 / "intent_log_header.json"))
    bare = {k: v for k, v in raw.items() if k != "environment"}
    assert from_v2(bare) == {**dict.fromkeys(V3_ADDED), **bare}
    with pytest.raises(Refused) as caught:
        Header.read(bare)
    assert caught.value.code is RefusalCode.MISSING_FIELD


def test_a_v1_header_holding_a_member_v2_adds_is_refused_at_line_1():
    """A v1 header line carrying ``body_instance`` (a v2 member) migrates and reads, but isn't v1's one form."""
    raw = json.loads(read_log_text(FORMATS_V1 / "intent_log_header.json"))
    tick = read_log_text(FORMATS_V1 / "intent_log_tick.json")
    with pytest.raises(Refused, match="line 1: not the line its header writes"):
        read_log(encode_line({**raw, "body_instance": 1}) + tick)


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (lambda d: {**d, "sem": {**d["sem"], "lanes": "sha256/c14n-1:" + "0" * 64}}, "SEM slots are null"),
        (lambda d: {**d, "sem": {**d["sem"], "vocabulary": "sha256/c14n-1:" + "0" * 64}}, "SEM slots are null"),
    ],
)
def test_a_v0_header_that_fills_a_sem_slot_is_refused(edit, match):
    raw = json.loads(read_log_text(FORMATS_V0 / "intent_log_header.json"))
    with pytest.raises(Refused, match=match) as caught:
        Header.read(edit(raw))
    assert caught.value.code is RefusalCode.BAD_SHAPE


def test_a_v0_header_is_held_to_its_own_form():
    """A v0 header line that isn't v0's one form (here a v1 slot name) is refused at line 1, though it migrates."""
    raw = json.loads(read_log_text(FORMATS_V0 / "intent_log_header.json"))
    sem = {("binding_vocabulary" if k == "vocabulary" else k): v for k, v in raw["sem"].items()}
    tick = read_log_text(FORMATS_V0 / "intent_log_tick.json")
    with pytest.raises(Refused, match="line 1: not the line its header writes"):
        read_log(encode_line({**raw, "sem": sem}) + tick)


def test_the_v0_migration_round_trips_and_leaves_a_malformed_part_to_the_schema():
    raw = json.loads(read_log_text(FORMATS_V0 / "intent_log_header.json"))
    migrated = from_v0(raw)
    sem: dict[str, object] = migrated["sem"]  # type: ignore[assignment]  # a v0 header's mapping
    assert "binding_vocabulary" in sem
    assert "vocabulary" not in sem
    assert to_v0({**migrated, "version": 1}) == raw
    assert from_v0({**raw, "sem": "x"})["sem"] == "x"
    with pytest.raises(Refused) as caught:
        Header.read({**raw, "sem": "x"})
    assert caught.value.code is RefusalCode.BAD_SHAPE


def test_a_world_with_no_rows_fills_no_lane_slot_and_every_version_slot():
    """O191: no rows, no lane; the SEM formats' versions are the code's, filled in every log (part 4, EX-5)."""
    assert sem_of(start()) == {**dict.fromkeys(f.name for f in SEM_SLOTS.fields), **SEM_VERSIONS}
