"""Redaction (O139, O140): the player's words leave a session log, and its replay and numbers don't move."""

import json
from pathlib import Path

import pytest
from slice2_server import config, logbook
from slice2_server.__main__ import main
from slice2_server.intents import parse
from slice2_server.logbook import LogRefused
from slice2_server.metrics import log_meta, session_metrics
from slice2_server.redact import redact_log
from slice2_server.sim import Sim

META = json.dumps(log_meta(0.2, data=config.raw()))  # a meta record the reader takes: its data is the data files
# A stats record the reader takes: over one tick, so each case refuses only for what it changes (delta 3).
STATS = {**dict.fromkeys(("tick_cpu_ms_mean", "tick_cpu_ms_max", "encode_cpu_ms_mean", "state_kb_mean"), 0.0)}
STATS |= {"ticks": 1, "overruns": 0}


def _meta(**change: object) -> str:
    """The meta line, with ``change`` made to its record."""
    return json.dumps({"meta": {**json.loads(META)["meta"], **change}})


def _data(**body: object) -> dict[str, object]:
    """The data files, with ``body`` changed in their body section."""
    data = config.raw()
    return {**data, "body": {**data["body"], "body": {**data["body"]["body"], **body}}}  # type: ignore[dict-item]


def _fire(**fire: object) -> dict[str, object]:
    """The data files, with ``fire`` changed in the fuel file's fire section."""
    data = config.raw()
    fuel = data["fuel"]
    return {**data, "fuel": {**fuel, "fire": {**fuel["fire"], **fire}}}  # type: ignore[dict-item]


def _materials(**extra: object) -> dict[str, object]:
    """The data files, with ``extra`` fuel materials."""
    data = config.raw()
    fuel = data["fuel"]
    return {**data, "fuel": {**fuel, "materials": {**fuel["materials"], **extra}}}  # type: ignore[dict-item]


FIXTURE = Path(__file__).parent / "fixtures" / "session_slice2-log-6.jsonl"
SAID = "the box behind you is on fire, Ama"
LINE = {
    "type": "npc_line",
    "text": "You said 'the box behind you is on fire, Ama' and you lit it!",
    "state": "warn",
    "source": "llm",
    "latency_s": 0.41,
    "queued_s": 0.0,
    "why_canned": None,
    "reply": True,
}


def _short_session(tmp_path: Path, ticks: int = 100) -> list[str]:
    """The committed session's first ``ticks``, ended with their own digest: the whole one replays for seconds."""
    script = [json.loads(r) for r in FIXTURE.read_text().splitlines() if '"intents"' in r]
    sim, rows = Sim(config.load(), dx_m=0.2), [json.dumps(log_meta(0.2, data=config.raw()), sort_keys=True)]
    for tick in range(ticks):
        raw = next((r["intents"] for r in script if r["tick"] == tick), [])
        rows += [json.dumps({"tick": tick, "intents": raw}, sort_keys=True)] if raw else []
        sim.step([parse(r) for r in raw])
    return [*rows, json.dumps({"end": {"tick": ticks, "digest": sim.digest()}}, sort_keys=True)]


def _spoken_log(tmp_path: Path) -> Path:
    """A session with a player's `say` and a vendor's line in it, as a played session would hold them."""
    records = _short_session(tmp_path)
    first = json.loads(records[1])
    first["intents"].append({"type": "say", "text": SAID, "to": "vendor", "heard": True})
    records[1] = json.dumps(first, separators=(",", ":"))
    records.insert(2, json.dumps({"line": LINE, "tick": first["tick"]}, separators=(",", ":")))
    log = tmp_path / "spoken.jsonl"
    log.write_text("".join(f"{r}\n" for r in records))
    return log


def test_every_say_and_vendor_line_is_blanked_to_its_own_length(tmp_path: Path) -> None:
    out = tmp_path / "redacted.jsonl"
    assert redact_log(_spoken_log(tmp_path), out) == 2
    text = out.read_text()
    assert "Ama" not in text
    assert "behind you" not in text
    records = [json.loads(r) for r in text.splitlines()]
    says = [i["text"] for r in records for i in r.get("intents", []) if i["type"] == "say"]
    lines = [r["line"] for r in records if "line" in r]
    assert says == ["x" * len(SAID)]
    assert lines == [{**LINE, "text": "x" * len(LINE["text"])}]


def test_a_record_without_words_is_copied_byte_for_byte(tmp_path: Path) -> None:
    source = _spoken_log(tmp_path)
    out = tmp_path / "redacted.jsonl"
    redact_log(source, out)
    before, after = source.read_text().splitlines(), out.read_text().splitlines()
    assert len(before) == len(after)
    untouched = [(b, a) for b, a in zip(before, after, strict=True) if '"say"' not in b and '"line"' not in b]
    assert untouched
    assert all(b == a for b, a in untouched)  # the meta line keeps its default separators too
    assert before[0] == after[0]


def test_a_redacted_log_replays_and_measures_as_its_original(tmp_path: Path) -> None:
    source = _spoken_log(tmp_path)
    out = tmp_path / "redacted.jsonl"
    redact_log(source, out)
    original, redacted = session_metrics(source), session_metrics(out)
    assert original["replay_matches"] is True
    assert redacted == {**original, "log": str(out)}  # every number; only the file's own name differs
    assert main(["replay", str(out)]) == 0


@pytest.mark.parametrize(
    "case",
    [
        ("not json", "isn't a whole record"),
        ("[1, 2]", "isn't a record"),
        (
            '{"tick": 0, "intents": [{"type": "say", "text": 3, "to": "ai", "heard": true}]}',
            "an intent the server doesn't log",
        ),
        ('{"tick": 0, "line": {"type": "npc_line"}}', "a line the server doesn't log"),
        # The build review's hostile shapes (round 1, trust SHOULD-FIX 1): each was copied with its text before.
        ('{"line": {"type": "npc_line", "text": "SECRET1"}, "line": 5, "tick": 3}', "repeats a key"),
        ('{"tick": 0, "intents": [{"type": "say", "text": "SECRET2"}], "intents": null}', "repeats a key"),
        ('{"tick": 0, "line": "SECRET4"}', "a line the server doesn't log"),
        ('{"tick": 0, "intents": {"type": "say", "text": "SECRET5"}}', "intents that aren't a list"),
        (
            '{"tick": 0, "intents": [{"type": "say", "text": "hi", "to": "ai", "heard": true, "note": "SECRET6"}]}',
            "an intent the server",
        ),
        ('{"tick": 0, "intents": [{"type": "shout", "text": "SECRET6"}]}', "an intent the server"),
        ('{"tick": 0, "intents": ["SECRET6"]}', "an intent the server"),
        (
            '{"tick": 0, "line": {"type": "npc_line", "text": "a", "state": "idle", "source": "llm", "latency_s": 0,'
            ' "queued_s": 0, "why_canned": null, "note": "SECRET7"}}',
            "a line the server doesn't log",
        ),
        ('{"tick": 0, "said": "SECRET9"}', r"keys \['said', 'tick'\] the server doesn't log"),
        # The delta's value-level shapes (delta 1, trust SHOULD-FIX 1): right keys, text in a value.
        ('{"tick": 0, "intents": [{"type": "move", "dir": "SECRET", "effort": 1, "overdrive": false}]}', "intent"),
        ('{"tick": 0, "intents": [{}]}', "intent"),
        (
            '{"line": {"type": "npc_line", "text": "a", "state": "SECRET", "source": "llm", "latency_s": 0,'
            ' "queued_s": 0, "why_canned": null}, "tick": 0}',
            "a line",
        ),
        (
            '{"line": {"type": "npc_line", "text": "a", "state": "warn", "source": "llm", "latency_s": "SECRET",'
            ' "queued_s": 0, "why_canned": null}, "tick": 0}',
            "timing",
        ),
        (
            '{"line": {"type": "npc_line", "text": "a", "state": "warn", "source": "llm", "latency_s": 0,'
            ' "queued_s": 0, "why_canned": null, "reply": "SECRET"}, "tick": 0}',
            "reply flag",
        ),
        ('{"crashed": "SECRET"}', "a crash"),
        ('{"crashed": {"tick": "SECRET"}}', "a crash"),
        ('{"end": {"tick": 1, "digest": "SECRET"}}', "an end record"),
        ('{"stats": {"ticks": "SECRET"}, "tick": 0, "work_j": 0}', "a stats record"),
        ('{"meta": {"log": "x", "note": "SECRET"}}', "a meta record"),
        ('{"client": "SECRET", "tick": 0}', "a client record"),
        ('{"tick": "SECRET", "intents": []}', "a tick"),
        ('{"tick": ' + "9" * 5000 + ', "intents": []}', "can't be read"),
        ("[" * 10_000_000, "nested too deep"),  # deeper than any C stack: 3.14 parses 100,000 levels
        # Delta 2 (trust SF1): text in a key, or in a meta value.
        ('{"stats": {"SECRET_D": 1}, "tick": 1, "work_j": 0}', "a stats record"),
        ('{"meta": {"dx_m": 0.2, "tick_s": 0.1, "engine": "SECRET_A"}}', "a meta record"),
        ('{"meta": {"dx_m": 0.2, "tick_s": 0.1, "log": "SECRET A"}}', "a meta record"),
        ('{"meta": {"dx_m": 0.2, "tick_s": 0.1, "SECRET": 1}}', "a meta record"),
        ('{"meta": {"dx_m": 0.2, "tick_s": 0.1, "engine": {"tick_us": 1, "SECRET": 1}}}', "a meta record"),
        # Delta 2 (trust SF2): an integer past a float's range crashed the intent parser, and with it the redactor.
        (
            '{"tick": 0, "intents": [{"type": "move", "dir": [1'
            + "0" * 400
            + ', 0], "effort": 1, "overdrive": false}]}',
            "an intent the server doesn't log",
        ),
        (
            '{"tick": 0, "intents": [{"type": "move", "dir": [1, 0], "effort": 1'
            + "0" * 400
            + ', "overdrive": false}]}',
            "an intent the server doesn't log",
        ),
        # Delta 2 (trust SF4, executor DX1): each value check, with a test that fails if it goes.
        ('{"stats": ' + json.dumps(STATS) + ', "tick": 0, "work_j": "SECRET"}', "a body's work"),
        ('{"stats": ' + json.dumps(STATS) + ', "tick": 0, "work_j": 1' + "0" * 400 + "}", "a body's work"),
        ('{"end": {"tick": "SECRET", "digest": "' + "0" * 64 + '"}}', "an end record"),
        ('{"end": {"tick": 1, "digest": "' + "0" * 64 + '", "note": "SECRET"}}', "an end record"),
        ('{"end": {"tick": 1, "digest": "' + "S" * 64 + '"}}', "an end record"),
        ('{"line": ' + json.dumps({**LINE, "source": "SECRET"}) + ', "tick": 0}', "a line"),
        ('{"line": ' + json.dumps({**LINE, "type": "SECRET"}) + ', "tick": 0}', "a line"),
        ('{"line": ' + json.dumps({**LINE, "text": 5}) + ', "tick": 0}', "a line's text"),
        ('{"client": "left", "why": 5, "tick": 0}', "a client's reason"),
        # Delta 2 (trust NIT2): what isn't strict JSON, or a tick before the session.
        ('{"tick": NaN, "intents": []}', "NaN isn't a number"),
        ('{"tick": -1, "intents": []}', "a tick"),
        # Delta 3 (trust SF3, executor DY1): each check the delta found could go with every test green, refused by the
        # reader alone (never a replay, so a check planted out fails at once rather than running a billion ticks).
        (_meta(tick_s="SECRET"), "a meta record"),
        (_meta(engine={"tick_us": "SECRET", "physics_every": 1}), "a meta record"),
        (_meta(engine={"tick_us": 0, "physics_every": 1}), "a meta record"),
        (_meta(data="SECRET"), "data this slice can't run on"),
        (_meta(dx_m="SECRET"), "a meta record"),
        (_meta(engine=["tick_us", "physics_every"]), "a meta record"),
        (_meta(log="slice-log-0"), "is a slice-log-0 log"),
        ('{"stats": ' + json.dumps({**STATS, "tick_cpu_ms_mean": "SECRET"}) + ', "tick": 0, "work_j": 0}', "a stats"),
        ('{"line": ' + json.dumps({**LINE, "queued_s": "SECRET"}) + ', "tick": 0}', "a line's timing"),
        ('{"line": ' + json.dumps({**LINE, "why_canned": 5}) + ', "tick": 0}', "a line's text"),
        ('{"client": "joined", "why": "SECRET", "tick": 0}', "a client record"),
        ('{"end": {"tick": 1, "digest": "' + "0" * 63 + '"}}', "an end record"),
        ('{"tick": 72001, "intents": []}', "a tick"),  # two hours of play and one tick (O135)
        # Delta 3 (trust SF1, SF2; wire WY3): a stats record over no ticks; data the slice can't run on; a null client.
        ('{"stats": ' + json.dumps({**STATS, "ticks": 0}) + ', "tick": 0, "work_j": 0}', "a stats record"),
        ('{"stats": ' + json.dumps({**STATS, "ticks": 1.5}) + ', "tick": 0, "work_j": 0}', "a stats record"),
        ('{"stats": ' + json.dumps({**STATS, "overruns": -1}) + ', "tick": 0, "work_j": 0}', "a stats record"),
        (
            '{"stats": '
            + json.dumps(STATS)
            + ', "tick": 0, "work_j": 0}\n{"end": {"tick": 0, "digest": "'
            + "x" * 64
            + '"}}',
            "an end record",
        ),  # a precondition: the stats record is one the reader takes
        (_meta(data={**config.raw(), "SECRET": {}}), "data this slice can't run on"),
        (_meta(data=_data(substeps=1e15)), "data this slice can't run on"),
        # Delta 4 (trust SF2): data the parser takes and the world refuses, by name, never a crash in replay.
        (_meta(data=_data(radius_m=0.9)), "a world this slice won't build"),  # the vendor's stall in a solid
        (_meta(data=_materials(zzz_extra=config.raw()["fuel"]["materials"]["wood"])), "a world this slice won't"),
        (_meta(data=_fire(radiant_fraction=3)), "fire.radiant_frac"),  # a fire of negative power at its first kindle
        ('{"client": null, "tick": 0}', "a client record"),
        # Delta 3 (trust NIT3): the server's order, which replay relies on.
        ('{"tick": 5, "intents": []}\n{"tick": 4, "intents": []}', "a tick before the one above it"),
        ('{"tick": 5, "intents": []}\n{"tick": 5, "intents": []}', "a second intents record for one tick"),
        ('{"end": {"tick": 5, "digest": "' + "0" * 64 + '"}}\n{"tick": 5, "intents": []}', "after the session's end"),
        # Delta 4 (trust SF1, executor DZ1, wire WZ1): the end holds past the client's leaving; and its tick (NIT2).
        (
            '{"end": {"tick": 5, "digest": "' + "0" * 64 + '"}}\n{"client": "left", "why": "x", "tick": 5}\n'
            '{"tick": 6, "intents": []}',
            "after the session's end",
        ),
        ('{"crashed": {"tick": 5}}\n{"client": "left", "why": "x", "tick": 5}\n{"crashed": {"tick": 6}}', "after"),
        ('{"tick": 5, "intents": []}\n{"end": {"tick": 5, "digest": "' + "0" * 64 + '"}}', "an end at its last"),
        # Delta 4 (trust SF4): the checks its mechanical plants found could go with every test green.
        ('{"stats": ' + json.dumps(STATS) + ', "tick": 0, "work_j": true}', "a body's work"),
        ('{"tick": true, "intents": []}', "a tick"),
        ('{"meta": ["dx_m", "tick_s"]}', "a meta record"),
        ('{"end": ["tick", "digest"]}', "an end record"),
        ('{"stats": ' + json.dumps(sorted(STATS)) + ', "tick": 0, "work_j": 0}', "a stats record"),
        ('{"line": ' + json.dumps(sorted(LINE)) + ', "tick": 0}', "a line"),
        ('{"end": {"tick": 1, "digest": ' + json.dumps(list("0" * 64)) + "}}", "an end record"),
        (_meta(log=["slice-log-2"]), "a meta record"),
        # Delta 5 (architecture D5-SF1): the engine's cadence and tick are the reader's, the tick the world's.
        (_meta(tick_s=7.0), "a world this slice won't build"),
        (_meta(engine={"tick_us": 100000, "physics_every": 5}), "engine cadence"),
    ],
)
def test_a_record_it_cannot_read_is_refused_and_nothing_is_written(tmp_path: Path, case: tuple[str, str]) -> None:
    raw, why = case
    source, out = tmp_path / "bad.jsonl", tmp_path / "out.jsonl"
    source.write_text(raw + "\n" if raw.startswith('{"meta"') else f"{META}\n{raw}\n")  # after the meta, its place
    with pytest.raises(LogRefused, match=why):
        redact_log(source, out)
    assert not out.exists()


def test_the_meta_record_stands_on_the_first_line_only(tmp_path: Path) -> None:
    """Delta 2 (trust SF1): the scan reads the meta record as authored text, so it can stand nowhere else."""
    for text in (f"{META}\n{META}\n", '{"tick": 0, "intents": []}\n'):
        source, out = tmp_path / "bad.jsonl", tmp_path / "out.jsonl"
        source.write_text(text)
        with pytest.raises(LogRefused, match="a meta record off the first line"):
            redact_log(source, out)
        assert not out.exists()


def test_after_the_end_only_the_clients_leaving_may_come(tmp_path: Path) -> None:
    """``Server.close`` logs the end, then drops the client: the reader takes that order (delta 3, trust NIT3)."""
    source, out = tmp_path / "log.jsonl", tmp_path / "out.jsonl"
    end = json.dumps({"end": {"tick": 5, "digest": "0" * 64}})
    source.write_text(f"{META}\n{end}\n" + json.dumps({"client": "left", "why": "server closing", "tick": 5}) + "\n")
    assert redact_log(source, out) == 1


def test_a_log_that_isnt_utf8_is_refused(tmp_path: Path) -> None:
    source, out = tmp_path / "bad.jsonl", tmp_path / "out.jsonl"
    source.write_bytes(b'{"tick": 0, "intents": []}\n\xff\n')
    with pytest.raises(LogRefused, match="isn't UTF-8"):
        redact_log(source, out)
    assert not out.exists()


def test_server_made_reasons_are_blanked_too(tmp_path: Path) -> None:
    source, out = tmp_path / "log.jsonl", tmp_path / "out.jsonl"
    line = {"type": "npc_line", "text": "Hi.", "state": "idle", "source": "canned", "latency_s": 0.0,
            "queued_s": 0.0, "why_canned": "timed out: Ama", "reply": True}  # fmt: skip
    source.write_text(
        f"{META}\n"
        + json.dumps({"line": line, "tick": 1})
        + "\n"
        + json.dumps({"client": "left", "why": "Ama", "tick": 2})
        + "\n"
    )
    assert redact_log(source, out) == 2
    assert "Ama" not in out.read_text()


def test_it_never_writes_through_a_dangling_link(tmp_path: Path) -> None:
    source, link = _spoken_log(tmp_path), tmp_path / "link.jsonl"
    link.symlink_to(tmp_path / "elsewhere.jsonl")
    with pytest.raises(LogRefused, match="never writes over a file"):
        redact_log(source, link)
    assert not (tmp_path / "elsewhere.jsonl").exists()


def test_it_never_writes_over_a_file(tmp_path: Path) -> None:
    source = _spoken_log(tmp_path)
    with pytest.raises(LogRefused, match="never writes over a file"):
        redact_log(source, source)
    assert main(["redact", str(source), str(source)]) == 2
    assert "Ama" in source.read_text()


def test_the_command_writes_the_copy(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "redacted.jsonl"
    assert main(["redact", str(_spoken_log(tmp_path)), str(out)]) == 0
    assert "redacted 2 records" in capsys.readouterr().out
    assert out.exists()


def test_the_reader_takes_the_tick_the_server_stops_at_and_none_past_it(tmp_path: Path) -> None:
    """Delta 5 (trust SF2, executor DA1): O135's two hours of play, and an end the server writes at that tick reads
    (the tick past it is refused in the cases above)."""
    assert logbook.MAX_TICK == 2 * 3600 * 10
    log = tmp_path / "bound.jsonl"
    log.write_text(f"{META}\n" + json.dumps({"end": {"tick": logbook.MAX_TICK, "digest": "0" * 64}}) + "\n")
    assert len(logbook.read(log)) == 2


def test_an_empty_log_is_refused_by_the_reader(tmp_path: Path) -> None:
    """Delta 5 (D5-SF1): with metrics' own meta check gone, the reader refuses a log with no meta record."""
    log = tmp_path / "empty.jsonl"
    log.write_text("")
    with pytest.raises(LogRefused, match="doesn't start with a meta record"):
        logbook.read(log)


def test_a_fire_at_the_top_of_its_burnout_bound_runs_through_its_kindle() -> None:
    """Delta 5 (trust SF1, executor DA2): at a burnout fraction of 1 a fire burnt out on its first tick, before the
    engine lit it, and the session crashed at the first kindle. The bound's top edge now runs through it."""
    script = [json.loads(r) for r in FIXTURE.read_text().splitlines() if '"intents"' in r]
    kindled = [r["tick"] for r in script for i in r["intents"] if i["type"] == "kindle"]
    assert kindled, "a precondition: the script kindles"
    assert kindled[0] < 100, "a precondition: within the ticks run"
    sim = Sim(config.parse(_fire(burnout_fraction=config.BOUNDS["burnout_fraction"][1])), dx_m=0.2)
    for tick in range(100):
        sim.step([parse(r) for r in next((r["intents"] for r in script if r["tick"] == tick), [])])
    assert sim.tick == 100


def test_a_log_whose_player_asked_the_ai_redacts_and_replays_as_its_original(tmp_path: Path) -> None:
    # Determinism WD4, Wire SF2: the ask keeps the request mapped from the words, so the redacted log replays the AI's
    # choice; take the ask out and it doesn't. The player walks past the dumpster and under the camera, and speaks.
    from test_slice2_metrics import _build_fixture  # noqa: PLC0415 - the builder routes words as the server does

    def move(x: float, y: float) -> dict[str, object]:
        return {"type": "move", "dir": [x, y], "effort": 1.0 if (x, y) != (0.0, 0.0) else 0.0, "overdrive": False}

    said = {"type": "say", "text": "Switch the fan off, please", "to": "ai"}
    script = {0: [move(0.0, -1.0)], 4: [move(1.0, 0.0)], 47: [move(0.0, 0.0)], 55: [said]}  # south of the dumpster
    source, out = tmp_path / "asked.jsonl", tmp_path / "redacted.jsonl"
    _build_fixture(source, ticks=65, script=script)
    asks = [i for _, r in logbook.read(source) if "intents" in r for i in r["intents"] if i["type"] == "ask"]
    assert asks == [{"type": "ask", "act": "fan_off", "answered": True}], "a precondition: the AI heard it"
    redact_log(source, out)
    original, redacted = session_metrics(source), session_metrics(out)
    assert original["replay_matches"] is True
    for numbers in (original, redacted):  # the canned lines' reasons are blanked (test_server_made_reasons_...)
        del numbers["ai_voice"]["canned_reasons"]  # type: ignore[attr-defined]
    assert original["ai_voice"]["replies"] == 1, "the AI's answer counts as the AI's"  # type: ignore[index]
    assert original["voice"]["lines"] == 0, "and not the vendor's"  # type: ignore[index]
    assert redacted == {**original, "log": str(out)}
    assert "Switch the fan" not in out.read_text()
    stripped = tmp_path / "stripped.jsonl"
    stripped.write_text(source.read_text().replace(', {"act": "fan_off", "answered": true, "type": "ask"}', ""))
    with pytest.raises(LogRefused, match="don't pair"):  # the ask must be logged; since TB1 the reader says so
        session_metrics(stripped)
