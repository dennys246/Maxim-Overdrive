"""The intent log (sim_core.md §14; boundaries.md §6.2, §6.3): its record, header and tick lines, its reader (a gate:
every rejection path), its writer, and the golden lines in `tests/fixtures/formats/v0/`."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from simcore.adapters import loaders
from simcore.adapters.loaders import read_document, read_log_text, read_recipe_documents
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
from simcore.core.materials import MATERIAL_TABLE
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import Cylinder
from simcore.host.intent_log import (
    INTENT_LOG,
    WORLD_KEYS,
    Header,
    Log,
    Recorder,
    TickBatch,
    encode_line,
    read_log,
    tick_line,
)
from tests._log import ENVIRONMENT, ROOT, SHED, Tape, record, recorded, run, session, start

FORMATS = Path(__file__).resolve().parent / "fixtures" / "formats" / "v0"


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


def _header_doc() -> dict[str, object]:
    _, head = start()
    return head.document()


def test_the_header_is_its_formats_one_reader_and_round_trips():
    _, head = start()
    assert Header.read(json.loads(encode_line(head.document()))) == head
    assert head.document()["version"] == INTENT_LOG.version == 0
    assert INTENT_LOG.held_by_others  # bug reports carry logs
    assert not INTENT_LOG.content  # it records the simulation's ticks (O123)
    assert (head.first_tick, head.config, head.environment) == (1, T3, ENVIRONMENT)
    assert set(head.world) == set(WORLD_KEYS)


def test_the_header_carries_the_law_tuple_in_order_and_each_data_file_by_logical_name():
    doc: dict[str, Any] = _header_doc()
    assert [law["name"] for law in doc["laws"]] == ["damage.loads", "heat", "damage.thermal"]
    names = [entry["name"] for entry in doc["content"]]
    assert names == ["material table", "chemistry", "world limits", "action limits", "recipe"]
    assert doc["sem"] == dict.fromkeys(doc["sem"])  # reserved slots, null in v0
    assert doc["dx_um"] == 200_000


@pytest.mark.parametrize(
    ("edit", "code"),
    [
        (lambda d: {**d, "version": 1}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "tick_digest": "sha256/raw-2"}, RefusalCode.BAD_VERSION),
        (lambda d: {**d, "vocabulary": 1}, RefusalCode.BAD_VERSION),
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


# -- the file gates a log and its world's documents pass ---------------------------------------------------------------


def test_a_log_file_is_read_whole_under_its_budget(tmp_path, monkeypatch):
    text = recorded(ticks=3)[0]
    (path := tmp_path / "session.log").write_text(text)
    assert read_log(read_log_text(path)).batches == read_log(text).batches
    monkeypatch.setattr(loaders, "MAX_LOG_BYTES", len(text.encode()) - 1)
    with pytest.raises(Refused) as caught:
        read_log_text(path)
    assert caught.value.code is RefusalCode.OVER_BUDGET


def test_a_document_is_read_by_its_format_and_refused_at_another_version(tmp_path):
    (path := tmp_path / "core.yaml").write_text((ROOT / "data" / "materials" / "core.yaml").read_text())
    assert set(read_document(path, MATERIAL_TABLE)) == {"materials"}  # the version, checked, isn't the content
    path.write_text(path.read_text().replace("version: 0", "version: 99", 1))
    with pytest.raises(Refused) as caught:
        read_document(path, MATERIAL_TABLE)
    assert caught.value.code is RefusalCode.BAD_VERSION


def test_recipe_documents_are_read_in_file_name_order_under_load_recipes_rules(tmp_path):
    docs = read_recipe_documents(ROOT / "tests" / "fixtures" / "fire" / "recipes")
    assert [d["name"] for d in docs] == ["stick_like", "board_like"]
    (tmp_path / "notes.txt").write_text("x")
    with pytest.raises(Refused) as caught:
        read_recipe_documents(tmp_path)
    assert caught.value.code is RefusalCode.BAD_NAME


# -- the log: writing --------------------------------------------------------------------------------------------------


def test_the_recorder_writes_the_header_first_and_each_tick_once():
    text, _ = recorded(ticks=3)
    docs = _lines(text)
    assert (docs[0]["version"], docs[0]["first_tick"]) == (0, 1)
    assert [d["tick"] for d in docs if d.get("kind") == "tick_digest"] == [1, 2, 3]


def test_the_recorder_refuses_a_batch_its_reader_would_refuse_before_logging_it():
    sim, head = start()
    tape = Tape()
    recorder = Recorder(sim, head, sink=tape)
    for bad in (
        [record(Extinguish(), "crate", tick=2, seq=1)],  # the wrong tick
        [record(Extinguish(), "crate", tick=1, seq=2), record(Extinguish(), "crate", tick=1, seq=1)],  # order
        [record(Extinguish(), "crate", tick=1, seq=1), record(Extinguish(), "crate", tick=1, seq=1, us=5)],
    ):
        with pytest.raises(Refused):
            recorder.step(bad)
    with pytest.raises(TypeError):
        recorder.step([object()])  # type: ignore[list-item]
    assert (len(tape.lines), sim.tick) == (1, 1)  # the header only: nothing logged, nothing stepped
    recorder.step([record(Extinguish(), "crate", tick=1, seq=1)])
    with pytest.raises(Refused) as caught:  # one intent id per log, across ticks
        recorder.step([record(Extinguish(), "crate", tick=2, seq=1)])
    assert caught.value.code is RefusalCode.DUPLICATE_KEY


def test_the_recorder_refuses_a_header_that_is_not_its_simulations():
    sim, head = start()
    sim.step([])
    with pytest.raises(Refused, match="tick 1") as caught:
        Recorder(sim, head, sink=Tape())
    assert caught.value.code is RefusalCode.OUT_OF_RANGE
    sim, head = start()
    other = Header.read({**head.document(), "config": {"tick_us": 50_000, "physics_every": 5, "substep_refine": 1}})
    with pytest.raises(Refused, match="truth constants") as caught:
        Recorder(sim, other, sink=Tape())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


class Planted(RuntimeError):
    pass


def test_a_publication_that_raises_logs_its_committed_tick_with_no_digest(monkeypatch):
    """The checklist's PR 4a deferral: a publication that raises leaves its tick committed with no report. The log
    keeps the tick, unpublished, and the next tick's digest covers its state (sim_core.md §14)."""
    sim, head = start()
    tape = Tape()
    recorder = Recorder(sim, head, sink=tape)
    original = sim._publish

    def raise_once(tick, work):
        monkeypatch.setattr(sim, "_publish", original)
        raise Planted("publication")

    monkeypatch.setattr(sim, "_publish", raise_once)
    with pytest.raises(Planted):
        recorder.step(session()[1])
    assert sim.tick == 2  # the tick committed
    recorder.step([])
    log = read_log(tape.text)
    assert [(b.status, b.raised, b.digest is None) for b in log.batches] == [
        ("unpublished", "Planted", True),
        ("published", None, False),
    ]


def test_a_step_that_raises_before_it_commits_ends_the_log(monkeypatch):
    sim, head = start()
    tape = Tape()
    recorder = Recorder(sim, head, sink=tape)
    run(recorder, 2, session())
    monkeypatch.setattr(sim, "_run", lambda *a, **k: (_ for _ in ()).throw(Planted("window")))
    with pytest.raises(Planted):
        recorder.step([record(Strike(5.0e5, 0.2, None), "crate", tick=3, seq=9)])
    assert sim.tick == 3  # rolled back: the tick never happened
    with pytest.raises(Refused, match="rolled-back"):
        recorder.step([])
    last = read_log(tape.text).batches[-1]
    assert (last.tick, last.status, last.raised, len(last.records)) == (3, "rolled_back", "Planted", 1)


def test_an_interrupt_mid_step_leaves_the_log_ending_mid_tick(monkeypatch):
    sim, head = start()
    tape = Tape()
    recorder = Recorder(sim, head, sink=tape)
    monkeypatch.setattr(sim, "step", lambda records: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt):
        recorder.step(session()[1])
    assert read_log(tape.text).tail == tuple(session()[1])


# -- golden lines (tests/fixtures/formats/v0/) ---------------------------------------------------------------------


GOLDEN_RECORD = record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=2)
GOLDEN = {
    "intent_log_header.json": lambda: Header.read(_golden_header_doc()).document(),
    "intent_log_record.json": lambda: record_document(
        record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=2)
    ),
    "intent_log_tick.json": lambda: tick_line(1, "published", bytes(range(32))),
}


def _golden_header_doc() -> dict[str, object]:
    return {**start()[1].document(), "environment": dict(ENVIRONMENT)}


@pytest.mark.parametrize("name", sorted(GOLDEN))
def test_each_golden_line_is_what_the_writer_writes_and_reads_back(name):
    """Committed as written: a change to a line's form fails here, and needs a version bump or a migration
    (CLAUDE.md, "Every format is versioned"). Regenerate one with ``encode_line(GOLDEN[name]())``."""
    text = (FORMATS / name).read_text()
    assert text == encode_line(GOLDEN[name]())
    doc = json.loads(text)
    if name == "intent_log_header.json":
        assert encode_line(Header.read(doc).document()) == text
    elif name == "intent_log_record.json":
        assert read_record(doc, name) == GOLDEN_RECORD
    else:
        assert read_log(encode_line(_golden_header_doc()) + text).batches[0].digest == bytes(range(32))
