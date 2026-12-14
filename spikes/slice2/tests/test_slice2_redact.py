"""Redaction (O139, O140): the player's words leave a session log, and its replay and numbers don't move."""

import json
from pathlib import Path

import pytest
from slice2_server import config
from slice2_server.__main__ import main
from slice2_server.intents import parse
from slice2_server.metrics import LogRefused, log_meta, session_metrics
from slice2_server.redact import redact_log
from slice2_server.sim import Sim

META = json.dumps(log_meta(0.2, data={}))
STATS = dict.fromkeys(
    ("ticks", "tick_cpu_ms_mean", "tick_cpu_ms_max", "encode_cpu_ms_mean", "state_kb_mean", "overruns"), 0
)
FIXTURE = Path(__file__).parent / "fixtures" / "session_slice2-log-4.jsonl"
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
    first["intents"].append({"type": "say", "text": SAID})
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
        ('{"tick": 0, "intents": [{"type": "say", "text": 3}]}', "an intent the server doesn't log"),
        ('{"tick": 0, "line": {"type": "npc_line"}}', "a line the server doesn't log"),
        # The build review's hostile shapes (round 1, trust SHOULD-FIX 1): each was copied with its text before.
        ('{"line": {"type": "npc_line", "text": "SECRET1"}, "line": 5, "tick": 3}', "repeats a key"),
        ('{"tick": 0, "intents": [{"type": "say", "text": "SECRET2"}], "intents": null}', "repeats a key"),
        ('{"tick": 0, "line": "SECRET4"}', "a line the server doesn't log"),
        ('{"tick": 0, "intents": {"type": "say", "text": "SECRET5"}}', "intents that aren't a list"),
        ('{"tick": 0, "intents": [{"type": "say", "text": "hi", "note": "SECRET6"}]}', "an intent the server"),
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
        ("[" * 100_000, "nested too deep"),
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
