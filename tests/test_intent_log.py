"""The intent log (sim_core.md §14; boundaries.md §6.2, §6.3): its record, header and tick lines, its reader (a gate:
every rejection path), its writer, and the golden lines in `tests/fixtures/formats/v0/`."""

from __future__ import annotations

import contextlib
import copy
import json
import tracemalloc
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from simcore.adapters import loaders
from simcore.adapters.loaders import read_log_text
from simcore.core.config import T3
from simcore.core.imagination import Imagine
from simcore.core.intents import (
    HOST_COMMAND_RANK,
    KIND_RANK,
    Extinguish,
    Ignite,
    LogRecord,
    Strike,
    read_record,
    record_document,
)
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Cylinder
from simcore.host import recorder as recorder_module
from simcore.host.intent_log import (
    FORMS,
    INTENT_LOG,
    MAX_LINE_BYTES,
    SEM_SLOTS,
    WORLD_KEYS,
    Header,
    Log,
    TickBatch,
    TickRule,
    encode_line,
    read_log,
    sem_of,
    tick_line,
    world_of,
)
from simcore.host.intent_log_v0 import from_v0, to_v0
from simcore.host.lane_chains import NO_LANES, Chains
from simcore.host.log_step import Ending, TickRaised, raised_name, step_tick
from simcore.host.recorder import Recorder, header_of, tick_line_bytes
from simcore.protocol.strict_json import decode
from tests._log import ENVIRONMENT, ROOT_ID, SHED, Tape, record, recorded, recorder, run, session, start, unnamed
from tests._rows import ProbeRow

FORMATS = Path(__file__).resolve().parent / "fixtures" / "formats" / "v1"
FORMATS_V0 = FORMATS.parent / "v0"  # v0's lines, kept as the reader's migration fixtures (sim_core.md §14)


def _lines(text: str) -> list[dict[str, object]]:
    return [json.loads(line) for line in text.splitlines()]


def _text(docs: list[dict[str, object]]) -> str:
    return "".join(encode_line(d) for d in docs)


def _refused(text: str) -> RefusalCode:
    with pytest.raises(Refused) as caught:
        read_log(text)
    return caught.value.code


# -- the record --------------------------------------------------------------------------------------------------------

RECORDS = [
    record(Ignite(2.0e4, 0.3), "crate", tick=1, seq=1),
    record(Strike(5.0e5, 0.2, None), "wall_end", tick=2, seq=2),
    record(Strike(1.0, 0.1, (11.6, 2.0, 1.5)), "wall_end", tick=2, seq=3, us=99_999),
    record(Extinguish(), "crate", tick=3, seq=4, actor=2**32 - 1),
    record(SHED, "shed", tick=4, seq=5),
    record(Imagine("post", (1.0, 1.0, 0.4), (Cylinder((0.0, 0.0), 0.2, (0.0, 1.0), "wood"),)), "post", tick=5, seq=6),
]


@pytest.mark.parametrize("rec", RECORDS, ids=lambda r: f"{r.kind}-{r.seq}")
def test_every_record_kind_round_trips_through_its_line(rec):
    line = encode_line(record_document(rec))
    assert read_record(json.loads(line), "a line") == rec
    assert encode_line(record_document(read_record(json.loads(line), "a line"))) == line


def test_a_record_carries_boundaries_6_2s_fields_and_a_submit_and_step_hosts_defaults():
    rec = record(Ignite(2.0e4, 0.3), "crate", tick=7, seq=1)
    assert set(record_document(rec)) == {
        "schema_version", "kind", "actor_id", "seq", "observed_tick", "issued_tick", "apply_tick", "apply_us",
        "target", "params", "invocation",
    }  # fmt: skip
    assert (rec.schema_version, rec.observed_tick, rec.issued_tick, rec.invocation) == (0, 6, 7, None)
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
        LogRecord(1, 0, 1, 1, "douse", "crate", Extinguish(), invocation=invocation)
    assert caught.value.code is RefusalCode.NOT_A_PID
    doc = {**record_document(record(Extinguish(), "crate", tick=1, seq=1)), "invocation": invocation}
    with pytest.raises(Refused) as caught:
        read_record(doc, "a line")
    assert caught.value.code is RefusalCode.NOT_A_PID


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda d: {**d, "schema_version": 1}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "schema_version": True}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "kind": "kindle"}, RefusalCode.UNKNOWN_KIND),  # vocabulary v1's, not v0's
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
        read_record(edit(json.loads(json.dumps(doc))), "a line")
    assert caught.value.code is code


def test_the_record_reader_refuses_a_document_that_is_not_a_mapping():
    with pytest.raises(Refused) as caught:
        read_record([], "a line")
    assert caught.value.code is RefusalCode.BAD_SHAPE


def test_a_stage_1_value_is_rebuilt_by_its_own_constructor():
    doc = record_document(record(Ignite(2.0e4, 0.3), "crate", tick=1, seq=1))
    for bad, code in (("2e4", RefusalCode.NOT_FINITE), (True, RefusalCode.NOT_FINITE)):
        with pytest.raises(Refused) as caught:
            read_record({**doc, "params": {"power_w": bad, "radius_m": 0.3}}, "a line")
        assert caught.value.code is code


def test_each_outcome_carries_its_records_id_as_its_receipt_id():
    """boundaries.md §6.1: a receipt names its intent by ``(actor_id, seq)``, refused records' included."""
    _, reports = recorded(ticks=9)
    ids = [o.intent for r in reports for o in r.outcomes]
    assert ids == [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (1, 5)]


def test_host_commands_rank_after_every_world_action():
    assert all(rank < HOST_COMMAND_RANK for rank in KIND_RANK.values())
    assert HOST_COMMAND_RANK == 40  # boundaries.md §6.2


# -- the header --------------------------------------------------------------------------------------------------------


def _head() -> Header:
    return header_of(start(), root_id=ROOT_ID, segment=0, environment=ENVIRONMENT)


def _header_doc() -> dict[str, object]:
    return _head().document()


def test_the_header_is_its_formats_one_reader_and_round_trips():
    head = _head()
    assert Header.read(json.loads(encode_line(head.document()))) == head
    assert head.document()["version"] == INTENT_LOG.version == 1
    assert INTENT_LOG.held_by_others  # bug reports carry logs
    assert not INTENT_LOG.content  # it records the simulation's ticks (O123)
    assert (head.first_tick, head.config, head.environment) == (1, T3, ENVIRONMENT)
    assert set(head.world) == set(WORLD_KEYS)


def test_the_header_carries_the_law_tuple_in_order_and_each_data_file_by_logical_name():
    doc: dict[str, Any] = _header_doc()
    assert [law["name"] for law in doc["laws"]] == ["damage.loads", "heat", "damage.thermal"]
    names = [entry["name"] for entry in doc["content"]]
    assert names == ["material table", "chemistry", "world limits", "action limits", "recipe"]
    assert doc["sem"] == dict.fromkeys(doc["sem"])  # no rows, so no lane: every slot null (O191)
    assert doc["dx_um"] == 200_000


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda d: {**d, "version": 2}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "tick_digest": "sha256/raw-2"}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "vocabulary": 1}, RefusalCode.BAD_VERSION),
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
    assert _head().sem == dict.fromkeys(_head().sem)  # reported, never part of the world (O123, BF1)


# -- the log: reading ----------------------------------------------------------------------------------------------


def test_a_recorded_session_reads_back_tick_by_tick():
    text, reports = recorded()
    log = read_log(text)
    assert isinstance(log, Log)
    assert [b.tick for b in log.batches] == list(range(1, 15))
    assert [b.digest for b in log.batches] == [r.digest for r in reports]
    assert [b.records for b in log.batches] == [tuple(session().get(t, [])) for t in range(1, 15)]
    assert log.tail == ()
    assert log.batches[0] == TickBatch(1, tuple(session()[1]), "published", reports[0].digest)


def _session_lines() -> list[dict[str, object]]:
    return _lines(recorded()[0])


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda ls: ls[:2] + ls[3:], RefusalCode.BAD_SHAPE),  # tick 1's line gone: tick 2's comes when 1 is due
        (lambda ls: [*ls[:1], ls[2], ls[1], *ls[3:]], RefusalCode.BAD_SHAPE),  # a record after its tick's line
        (lambda ls: [*ls, ls[1], {**ls[2], "tick": 15}], RefusalCode.BAD_SHAPE),  # tick 15 holds a tick-1 record
        (lambda ls: [*ls, {**ls[1], "apply_tick": 15}, {**ls[2], "tick": 15}], RefusalCode.DUPLICATE_KEY),
        (lambda ls: [*ls[:1], {**ls[1], "apply_us": 100_000}, *ls[2:]], RefusalCode.OUT_OF_RANGE),
        (lambda ls: [*ls[:2], {**ls[2], "digest": None}, *ls[3:]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:2], {**ls[2], "digest": "ab"}, *ls[3:]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:2], {**ls[2], "status": "skipped"}, *ls[3:]], RefusalCode.UNKNOWN_KIND),
        (lambda ls: [*ls[:2], {**ls[2], "raised": "ValueError"}, *ls[3:]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:2], {**ls[2], "status": "unpublished", "raised": "E"}, *ls[3:]], RefusalCode.BAD_SHAPE),
        (lambda ls: [*ls[:2], {**ls[2], "extra": 1}, *ls[3:]], RefusalCode.UNKNOWN_FIELD),
    ],
)
def test_the_log_reader_refuses_lines_out_of_their_order_or_shape(edit, code):
    assert _refused(_text(edit(_session_lines()))) is code


def test_records_in_a_tick_must_be_in_key_order():
    lines = _lines(recorded()[0])
    eight = [i for i, d in enumerate(lines) if d.get("apply_tick") == 8]
    lines[eight[0]], lines[eight[1]] = lines[eight[1]], lines[eight[0]]
    assert _refused(_text(lines)) is RefusalCode.BAD_SHAPE


def test_a_rolled_back_tick_is_the_logs_last_line():
    lines = _session_lines()
    lines[2] = tick_line(1, "rolled_back", None, "ValueError")
    assert _refused(_text(lines)) is RefusalCode.BAD_SHAPE
    assert read_log(_text(lines[:3])).batches[-1].raised == "ValueError"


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
    text = recorded(ticks=8)[0]
    lines = text.splitlines(keepends=True)
    log = read_log("".join(lines[:-1]))  # tick 8's line lost: its two records are the tail
    assert [r.intent for r in log.tail] == [(1, 4), (2, 1)]
    assert log.batches[-1].tick == 7
    swapped = "".join([*lines[:-3], lines[-2], lines[-3]])  # the tail is still held to the tick rule
    assert _refused(swapped) is RefusalCode.BAD_SHAPE


_SESSION = _lines(recorded(ticks=9)[0])  # its header, then the session's records and tick lines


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
    st.sampled_from(["", "crate", "wall_end", "a:b", "ignite", "douse", "strike", "imagine", "published", "x" * 70]),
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


@settings(max_examples=300, deadline=None)
@given(st.lists(_EDIT, min_size=1, max_size=3))
def test_the_log_reader_reads_or_refuses_any_edit_of_a_real_log_and_never_crashes(edits):
    """A log is held by strangers (Trust NIT 4): any log gets a Log or a coded refusal, nothing else. Edits change,
    drop or swap decoded values past the header of a recorded session and write each line again in c14n-1, so they
    reach the typed readers and the tick rule (delta round, Trust B: a text-level fuzz died in the parser). Reach,
    recounted over 300 examples after fresh containers (the afdaaa2 gate): none refused as bad JSON; duplicate_key
    71, bad_shape 71, missing_field 66, not_int 15, unknown_kind 14, bad_identity_key 9, unknown_field 8, not_finite
    6, bad_version 2, out_of_range 2, not_a_pid 1, and 35 read whole. A KeyError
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
    assert (docs[0]["version"], docs[0]["first_tick"]) == (1, 1)
    assert [d["tick"] for d in docs if d.get("kind") == "tick_digest"] == [1, 2, 3]


def test_the_recorder_refuses_a_batch_its_reader_would_refuse_before_logging_it():
    sim = start()
    tape = Tape()
    rec = recorder(sim, tape)
    for bad in (
        [record(Extinguish(), "crate", tick=2, seq=1)],  # the wrong tick
        [record(Extinguish(), "crate", tick=1, seq=2), record(Extinguish(), "crate", tick=1, seq=1)],  # order
        [record(Extinguish(), "crate", tick=1, seq=1), record(Extinguish(), "crate", tick=1, seq=1, us=5)],
    ):
        with pytest.raises(Refused):
            rec.step(bad)
    with pytest.raises(TypeError):
        rec.step([object()])  # type: ignore[list-item]
    assert (len(tape.lines), sim.tick) == (1, 1)  # the header only: nothing logged, nothing stepped
    rec.step([record(Extinguish(), "crate", tick=1, seq=1)])
    with pytest.raises(Refused) as caught:  # one intent id per log, across ticks
        rec.step([record(Extinguish(), "crate", tick=2, seq=1)])
    assert caught.value.code is RefusalCode.DUPLICATE_KEY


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
    other = record(Extinguish(), "crate", tick=1, seq=2)
    monkeypatch.setattr(recorder_module, "read_record", lambda doc, where: other)
    with pytest.raises(Refused) as caught:
        rec.step([record(Extinguish(), "crate", tick=1, seq=1)])
    assert caught.value.code is RefusalCode.BAD_SHAPE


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
    batch = [record(Extinguish(), "crate", tick=1, seq=1)]
    rule.check(batch, ["r0"])
    assert (rule.close(batch, Ending("published", bytes(32))), rule.tick) == (1, 2)
    with pytest.raises(Refused, match="r0: intent") as caught:  # one id per log, across ticks
        rule.check([record(Extinguish(), "crate", tick=2, seq=1)], ["r0"])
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
        2: {**lines[1], "actor_id": True},  # the record reader
        3: {**lines[2], "digest": "ab"},  # the tick line's reader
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
    with pytest.raises(Refused, match=r"line 2: .*not the line its record writes") as caught:
        read_log(_text([lines[0], {**lines[1], "observed_tick": None}, *lines[2:]]))
    assert caught.value.code is RefusalCode.BAD_SHAPE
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
        step_tick(sim, (record(Extinguish(), "crate", tick=2, seq=1),))
    assert caught.value.ending == Ending("rolled_back", None, "Planted")
    assert isinstance(caught.value.error, Planted)


def test_the_recorder_takes_every_collaborator_by_keyword():
    with pytest.raises(TypeError):
        Recorder(start(), root_id=ROOT_ID, segment=0, environment=ENVIRONMENT)  # type: ignore[call-arg]
    with pytest.raises(ValueError, match="without its documents"):  # no identity, no header
        Recorder(unnamed(), root_id=ROOT_ID, segment=0, environment=ENVIRONMENT, sink=Tape())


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
    assert read_log(tape.text).tail == tuple(session()[1])
    monkeypatch.undo()
    with pytest.raises(RuntimeError, match="closed"):  # a retry would log the batch twice (delta round, Executor S3)
        rec.step(session()[1])
    assert read_log(tape.text).tail == tuple(session()[1])


# -- golden lines (tests/fixtures/formats/v1/, and v0's kept as the migration's fixtures) ---------------------------


GOLDEN_RECORD = record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=2)
GOLDEN = {
    "intent_log_header.json": lambda: Header.read(_golden_header_doc()).document(),
    "intent_log_record.json": lambda: record_document(
        record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=2)
    ),
    "intent_log_tick.json": lambda: tick_line(
        1, "published", bytes(range(32)), lanes=Chains(("probe",)).advance(1, (("probe", bytes(range(32, 64))),))
    ),
}
GOLDEN_LANE = {"name": "probe", "derivation_version": 0, "producers": [{"law": "heat", "version": 1}]}


def _golden_header_doc() -> dict[str, object]:
    """The header golden: one row lane listed, so its entry's form is pinned and the tick golden's chains are due."""
    doc: dict[str, Any] = _header_doc()
    return {**doc, "sem": {**doc["sem"], "lanes": [GOLDEN_LANE]}}


@pytest.mark.parametrize("name", sorted(GOLDEN))
def test_each_golden_line_is_what_the_writer_writes_and_reads_back(name):
    """Committed as written: a change to a line's form fails here, and needs a version bump or a migration
    (CLAUDE.md, "Every format is versioned"). Regenerate one with ``encode_line(GOLDEN[name]())``. Read as a host
    reads a log: its bytes through the file gate, no newline translation, and the wire's strict decoder."""
    text = read_log_text(FORMATS / name)
    assert text == encode_line(GOLDEN[name]())
    doc = decode(text[:-1], max_bytes=MAX_LINE_BYTES)
    if name == "intent_log_header.json":
        assert encode_line(Header.read(doc).document()) == text
    elif name == "intent_log_record.json":
        assert read_record(doc, name) == GOLDEN_RECORD
    else:
        (batch,) = read_log(encode_line(_golden_header_doc()) + text).batches
        assert batch.digest == bytes(range(32))
        assert [name for name, _ in batch.lanes.lane_chains or ()] == ["probe"]


def test_a_v0_log_reads_each_line_in_its_own_form_and_migrates():
    """sim_core.md §14's "Versions" (O191): v0's committed lines, never rewritten, read as a log; the header migrates,
    renaming `vocabulary` to `binding_vocabulary`, and the tick line gains null lanes."""
    header, tick = (read_log_text(FORMATS_V0 / n) for n in ("intent_log_header.json", "intent_log_tick.json"))
    log = read_log(header + tick)
    assert log.header.document()["version"] == 1
    assert log.header.sem == dict.fromkeys(f.name for f in SEM_SLOTS.fields)
    assert log.header.lanes == ()
    (batch,) = log.batches
    assert (batch.digest, batch.lanes) == (bytes(range(32)), NO_LANES)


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


def test_a_world_with_no_rows_fills_no_sem_slot():
    assert sem_of(start()) == dict.fromkeys(f.name for f in SEM_SLOTS.fields)
