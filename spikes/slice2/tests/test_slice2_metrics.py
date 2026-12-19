"""The playtest numbers: replayed counts, log-read counts, and the trust check."""

import json
import os
from collections.abc import Callable
from pathlib import Path

import pytest
from slice2_pacing import FAST_S
from slice2_server import RULES_VERSION, config, hearing
from slice2_server.__main__ import main, serve
from slice2_server.body import Command
from slice2_server.intents import Kindle, Move, Say, parse_client
from slice2_server.logbook import LogRefused
from slice2_server.metrics import (
    Observer,
    line_numbers,
    log_meta,
    observe,
    report,
    said_to,
    session_metrics,
    stat_numbers,
)
from slice2_server.server import line_record
from slice2_server.sim import Sim
from slice2_server.voice import Voice

EAST = Move(Command(1.0, 0.0, 1.0))
STOP = Move(Command())


def test_a_demo_shaped_session_counts_the_kindle_and_the_vendors_douse() -> None:
    # The demo's path: walk east 38 ticks, kindle at tick 34, then watch.
    ticks = (
        [[EAST]] + [[] for _ in range(33)] + [[Kindle()]] + [[] for _ in range(3)] + [[STOP]] + [[] for _ in range(150)]
    )
    seen, _ = observe(ticks)
    assert seen.kindles_ok == 1
    assert seen.douses == 1
    assert seen.vendor_states.get("douse") == 1
    assert seen.vendor_states.get("doused") == 1
    assert seen.ticks == len(ticks)


def test_overdrive_seconds_count_while_it_is_held_moving_or_not() -> None:
    # Held standing still counts too (owner, 2026-11-24, after session 1); released, it doesn't.
    run = Move(Command(1.0, 0.0, 1.0, overdrive=True))
    held_still = Move(Command(0.0, 0.0, 0.0, overdrive=True))
    released = Move(Command(0.0, 0.0, 0.0, overdrive=False))
    ticks = [[run]] + [[] for _ in range(19)] + [[held_still]] + [[] for _ in range(9)]
    seen, _ = observe(ticks + [[released]] + [[] for _ in range(9)])
    assert seen.overdrive_ticks == 30


def test_walking_into_the_puddle_counts_an_entry_with_the_coolant_left() -> None:
    # From the spawn (0.6, 2.0): south-east to (2.0, 1.0), east along y = 1.0 under the dumpster and the stall to
    # (7.0, 1.0), then north-east over the far crate to the puddle at the alley's end, about (10.8, 2.95).
    legs = [(Command(0.814, -0.581, 1.0), 11), (Command(1.0, 0.0, 1.0), 33), (Command(0.899, 0.438, 1.0), 29)]
    ticks: list[list[Move]] = []
    for command, n in legs:
        ticks += [[Move(command)]] + [[] for _ in range(n - 1)]
    seen, sim = observe([*ticks, [STOP]] + [[] for _ in range(20)])
    assert seen.puddle_ticks > 0, f"ended at ({sim.body.x:.2f}, {sim.body.y:.2f})"
    assert seen.puddle_entries == [pytest.approx(1.0)]


def test_trips_count_each_new_trip_once() -> None:
    sim, seen = Sim(config.load()), Observer()
    for tripped in [0, 5, 5, 0, 0, 5, 0]:
        sim.heat.tripped_s = float(tripped)
        seen.after(sim, [])
    assert seen.trips == 2
    assert seen.tripped_ticks == 3


def test_events_are_counted_by_kind() -> None:
    seen = Observer()
    for event in [
        {"what": "kindle", "ok": False},
        {"what": "ignited"},
        {"what": "burnt_out"},
        {"what": "strike", "ok": True, "overdrive": True},
        {"what": "strike", "ok": True, "overdrive": False},
        {"what": "strike", "ok": False},
    ]:
        seen._count(event)
    assert (seen.kindles_refused, seen.spreads, seen.burnouts) == (1, 1, 1)
    assert (seen.strikes, seen.overdrive_strikes) == (2, 1)


def test_voice_and_budget_numbers_from_the_log() -> None:
    lines = [
        {"source": "llm", "latency_s": 0.2, "queued_s": 0.0, "why_canned": None},
        {"source": "llm", "latency_s": 1.0, "queued_s": 0.8, "why_canned": None, "reply": True},
        {"source": "canned", "latency_s": 2.5, "queued_s": 0.0, "why_canned": "TimeoutError: timed out"},
    ]
    v = line_numbers(lines)
    assert (v["lines"], v["from_model"], v["canned"]) == (3, 2, 1)
    assert v["canned_reasons"] == ["TimeoutError: timed out"]
    assert v["latency_p95_s"] == 2.5
    assert v["replies"] == 1  # a log from before replies has no "reply" key and counts none
    stats = [
        {"ticks": 50, "overruns": 5, "tick_cpu_ms_mean": 10.0, "tick_cpu_ms_max": 20.0, "state_kb_mean": 1.0},
        {"ticks": 50, "overruns": 0, "tick_cpu_ms_mean": 20.0, "tick_cpu_ms_max": 30.0, "state_kb_mean": 2.0},
    ]
    b = stat_numbers(stats)
    assert b["overruns_per_50_ticks"] == 2.5
    assert b["tick_cpu_ms_mean"] == 15.0
    assert b["tick_cpu_ms_max"] == 30.0


@pytest.mark.parametrize(
    ("meta", "said"),
    [
        ({"dx_m": 0.2, "tick_s": 0.1}, "pre-version log"),  # every log recorded before the port onto Simulation
        ({"log": "slice-log-0", "dx_m": 0.2, "tick_s": 0.1}, "slice-log-0 log"),
        ({**log_meta(0.2, data=config.raw())["meta"], "engine": {"tick_us": 100000, "physics_every": 5}}, "cadence"),
    ],
)
def test_a_log_from_another_engine_is_refused_by_name(tmp_path: Path, capsys, meta: dict, said: str) -> None:
    # A log replays only on the engine it was recorded on: one from before the port would diverge in its last bits
    # and be reported as "does NOT match", which hides why. It is refused instead, saying which log it is.
    log = tmp_path / "old.jsonl"
    log.write_text(json.dumps({"meta": meta}) + "\n" + json.dumps({"end": {"tick": 0, "digest": "0" * 64}}) + "\n")
    with pytest.raises(LogRefused, match=said):
        session_metrics(log)
    for command in ("metrics", "replay"):
        assert main([command, str(log)]) == 2
        assert said in capsys.readouterr().err


def test_a_real_session_log_replays_and_a_tampered_one_is_flagged(tmp_path: Path) -> None:
    serve(0.2, 0, llm=False, root=tmp_path, ticks=5, wall_tick_s=FAST_S, start_after_auth=False)
    (log,) = (tmp_path / "sessions").iterdir()
    m = session_metrics(log)
    assert m["replay_matches"] is True
    assert m["ended"] == "cleanly"
    assert main(["metrics", str(log)]) == 0
    lines = log.read_text().splitlines()
    end = json.loads(lines[-1])
    end["end"]["digest"] = "0" * 64  # as if the replay had diverged
    log.write_text("\n".join([*lines[:-1], json.dumps(end)]) + "\n")
    tampered = session_metrics(log)
    assert tampered["replay_matches"] is False
    assert "does NOT match" in report(tampered)
    assert main(["metrics", str(log)]) == 1


# The committed session log (CLAUDE.md: "Old fixtures stay committed"): a short scripted session that walks south of
# the dumpster to the crate, lights it, strikes it in Overdrive and watches the vendor douse it, then walks back and
# lights the dumpster, whose plume heats the fan's intake (week 1's exit, plan §4). The AI turns the fan off once,
# sprays the stall when the player, under its camera, asks, and the rack never trips.
# A change to the engine, the plume, the fan's draw or the rack that moves the slice's replay turns this red in the
# gate. Line of sight is not reached: no solid stands between a fire and a target in this alley, so every ray is
# clear (the build review's delta DL1); test_slice2_los.py and test_slice2_fire.py hold it instead. If the change is
# meant, rebuild the log with _build_fixture (from spikes/slice2: ../../.venv/bin/python -c "import sys;
# sys.path[:0] = ['.', 'tests']; import test_slice2_metrics as t; t._build_fixture(t.FIXTURE)") and say so in the
# commit; a new log layout bumps LOG_VERSION and keeps the old file.
FIXTURE = Path(__file__).parent / "fixtures" / "session_slice2-log-7.jsonl"
FIXTURE_TICKS = 4300  # the stall lights at tick 1283; the player asks the AI to spray it at 1300; the run ends
# with the rack untripped
# Older layouts, kept: slice 1's last, copied with the spike, slice 2's first (before room.yaml), second (before the
# rack's node), third (before the build review's fold), fourth (before the stall burned), fifth (before a say named
# its listener, O199) and sixth (before session 5's puddle moved). The server refuses each by its version.
OLD_FIXTURES = {
    "slice-log-2": Path(__file__).parent / "fixtures" / "session_slice-log-2.jsonl",
    "slice2-log-1": Path(__file__).parent / "fixtures" / "session_slice2-log-1.jsonl",
    "slice2-log-2": Path(__file__).parent / "fixtures" / "session_slice2-log-2.jsonl",
    "slice2-log-3": Path(__file__).parent / "fixtures" / "session_slice2-log-3.jsonl",
    "slice2-log-4": Path(__file__).parent / "fixtures" / "session_slice2-log-4.jsonl",
    "slice2-log-5": Path(__file__).parent / "fixtures" / "session_slice2-log-5.jsonl",
    "slice2-log-6": Path(__file__).parent / "fixtures" / "session_slice2-log-6.jsonl",
}


def _script() -> dict[int, list[dict[str, object]]]:
    def move(x: float, y: float, effort: float, overdrive: bool = False) -> dict[str, object]:
        return {"type": "move", "dir": [x, y], "effort": effort, "overdrive": overdrive}

    return {
        0: [move(1.0, -0.5, 1.0)],
        14: [move(0.0, 0.0, 0.0)],
        15: [move(1.0, 0.0, 1.0)],
        42: [move(0.0, 0.0, 0.0)],
        43: [move(0.0, 1.0, 1.0)],
        50: [move(0.0, 0.0, 0.0)],
        51: [move(0.0, 0.0, 0.0), {"type": "kindle"}],
        52: [move(0.0, 0.0, 0.0, True), {"type": "strike"}],
        53: [move(0.0, 0.0, 0.0)],
        57: [move(-1.0, -1.0, 1.0)],
        64: [move(0.0, 0.0, 0.0)],
        65: [move(-1.0, 0.0, 1.0)],
        85: [move(0.0, 0.0, 0.0)],
        86: [move(0.0, 1.0, 0.3)],
        91: [move(0.0, 0.0, 0.0)],
        92: [move(0.0, 0.0, 0.0), {"type": "kindle"}],
        # The player walks east past the stall and up under the AI's camera, and asks it to spray the lit stall; the
        # builder makes the AI's ask as the server does (hearing.hear); the replay test's ai_heard says it heard.
        1250: [move(1.0, 0.0, 1.0)],
        1278: [move(0.0, 1.0, 1.0)],
        1283: [move(0.0, 0.0, 0.0)],
        1300: [{"type": "say", "text": "spray the stall!", "to": "ai"}],
    }


def _heard(
    sim: Sim, raw: list[dict[str, object]], voices: dict[str, Voice], last: list[int]
) -> tuple[list[dict], list[dict]]:
    """The tick's intents with each say routed as the server routes it (``Server._hear``), and the answers' line
    records. ``last`` holds the tick of the AI's last answer, kept across ticks as the server keeps it. Canned voices
    answer at once, so they are never busy."""
    intents, lines = [], []
    for r in raw:
        if r["type"] != "say":
            intents.append(r)
            continue
        said = parse_client(r)
        assert isinstance(said, Say)
        heard = hearing.hear(sim, said, voice_busy=False, last_answer_tick=last[0] if last else None)
        intents += hearing.record(r, heard)
        if not heard.heard or (heard.ask is not None and not heard.ask.answered):
            continue  # out of earshot, or heard and not answered: no line
        if heard.ask is not None:
            last[:] = [sim.tick]
        speaker, state = ("vendor", sim.vendor_state) if heard.ask is None else ("ai", sim.dc.ai_state)
        line = voices[speaker].answer(state, "", said.text)
        assert line is not None, "a canned voice answers at once"
        lines.append({"line": line_record(line, speaker), "tick": sim.tick})
    return intents, lines


def _build_fixture(
    path: Path, ticks: int = FIXTURE_TICKS, script: dict[int, list[dict[str, object]]] | None = None
) -> None:
    from slice2_server.intents import parse  # noqa: PLC0415 - only the rebuild needs it

    cfg = config.load()
    sim, script = Sim(cfg, dx_m=0.2), _script() if script is None else script
    voices = {"vendor": Voice(cfg.npc.voice, cfg.npc.canned, None), "ai": Voice(cfg.ai.voice, cfg.ai.canned, None)}
    rows, last = [log_meta(0.2, data=config.raw())], []
    for tick in range(ticks):
        raw, lines = _heard(sim, script.get(tick, []), voices, last)
        rows += lines + ([{"tick": tick, "intents": raw}] if raw else [])  # the server logs a line as it is said
        sim.step([parse(r) for r in raw])
    rows.append({"end": {"tick": ticks, "digest": sim.digest()}})
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def _short_fixture(tmp_path: Path) -> Path:
    """The committed session's first 100 ticks, built now (one full replay is seconds; the gate needs it once)."""
    log = tmp_path / "short.jsonl"
    _build_fixture(log, ticks=100)
    return log


# The full replay is about 6 s, so it is slow (CLAUDE.md, Testing; the build review's DX2) and runs under the tier
# variable, which the gate sets: the rack's trip at its end is the fixture's point, so it is never cut short.
@pytest.mark.slow
@pytest.mark.skipif(
    not os.environ.get("MAXIM_OVERDRIVE_ALL_TIERS"), reason="a 6 s replay; set MAXIM_OVERDRIVE_ALL_TIERS=1"
)
def test_the_committed_session_log_still_replays() -> None:
    m = session_metrics(FIXTURE)
    assert m["replay_matches"] is True, "the engine moved the slice's replay; see FIXTURE's comment"
    r = m["replayed"]
    assert isinstance(r, dict)
    assert (r["kindles_ok"], r["strikes"], r["overdrive_strikes"], r["douses"]) == (2, 1, 1, 2)  # it reaches them
    assert r["ai_acts"] == {"fan_off": 1, "spray_stall": 1}, "the AI shuts the fan, and sprays the stall when asked"
    assert (r["ai_heard"], r["ai_doused"]) == (1, 1)
    assert r["rack_trips"] == 0, "with the fan off, the plume never reaches the rack"
    assert isinstance(r["intake_max_c"], float)
    assert r["intake_max_c"] > 150.0, "the dumpster's plume reaches the fan's air (207 C at its peak)"


def test_a_replay_runs_on_the_data_the_session_was_played_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Delta 1: a retune of the YAML would have made every earlier playtest log report "does NOT match". The log keeps
    # its data, and the replay reads that, never the files as they are now.
    def retuned() -> config.SliceConfig:
        raise AssertionError("the replay read today's data files")

    log = _short_fixture(tmp_path)
    monkeypatch.setattr(config, "load", retuned)
    assert session_metrics(log)["replay_matches"] is True


@pytest.mark.parametrize(
    ("damage", "said"),
    [
        (lambda text: text[:400], "isn't a whole record"),  # a server killed mid-write
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": "x"'), "a meta record the server doesn't log"),
        # Slice 2's build review (delta, trust SF3): each crashed replay past the refusal.
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": 1' + "0" * 400), "a meta record the server doesn't log"),
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": 0.15'), "a grid the server doesn't log"),
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": -0.2'), "a grid the server doesn't log"),
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": true'), "a meta record the server doesn't log"),
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": 0'), "a grid the server doesn't log"),
        # Delta 4: the shipped bodies would tunnel through a 0.1 m grid's cells; fold 2 had offered it anyway.
        (lambda text: text.replace('"dx_m": 0.2', '"dx_m": 0.1'), "a grid the server doesn't log"),
        (lambda text: text.replace('"tick_s": 0.1', '"tick_s": 0.1, "x": ' + "9" * 5000), "can't be read"),
        (lambda text: text.replace('"mass_kg": 80.0', '"mass_kg": -1.0'), "data this slice can't run on"),
        (lambda text: text.replace('"type": "kindle"', '"type": "fly"'), "an intent the server doesn't log"),
        # Fix pass review TB1: a say and its ask that disagree replayed to a match, and counted wrong.
        (
            lambda text: text.replace(
                '"heard": true, "text": "spray the stall!", "to": "ai"',
                '"heard": false, "text": "spray the stall!", "to": "ai"',
            ),
            "don't pair",
        ),
        (lambda text: text.replace('"to": "ai", "type": "say"}', '"to": "vendor", "type": "say"}'), "don't pair"),
        (lambda text: text.replace(', {"act": "spray_stall", "answered": true, "type": "ask"}', ""), "don't pair"),
        (
            lambda text: text.replace('{"heard": true, "text": "spray the stall!", "to": "ai", "type": "say"}, ', ""),
            "don't pair",
        ),
        # Delta 2 (trust SF3): replay's reader was looser than the redactor's; it is the same one now (logbook.read).
        (lambda text: text.replace('"tick": 92}', '"tick": 1e400}'), "a tick the server doesn't log"),
        (lambda text: text.replace('"tick": 92}', '"tick": -1}'), "a tick the server doesn't log"),
        (lambda text: text.replace('"end": {"digest"', '"end": {"tick": NaN, "x"'), "NaN isn't a number"),
        (lambda text: text.replace('"tick": 4300}', '"tick": 1000000000}'), "an end record the server doesn't log"),
        (lambda text: text + "5\n", "isn't a record"),
        (lambda text: text + '{"stats": {"ticks": "x"}, "tick": 1, "work_j": 0}\n', "a stats record the server"),
        (lambda text: "[1]\n" + text, "isn't a record"),
    ],
)
def test_a_damaged_log_is_refused_by_name(tmp_path: Path, capsys, damage, said: str) -> None:
    # Delta 1 S2: a truncated log, or one with a bad number, crashed the metrics command with a traceback.
    log = tmp_path / "damaged.jsonl"
    log.write_text(damage(FIXTURE.read_text()))
    assert log.read_text() != FIXTURE.read_text(), "a precondition: the damage applied"
    with pytest.raises(LogRefused, match=said):
        session_metrics(log)
    assert main(["metrics", str(log)]) == 2
    assert said in capsys.readouterr().err


@pytest.mark.parametrize("version", sorted(OLD_FIXTURES))
def test_an_older_committed_log_is_refused_by_its_version(version: str) -> None:
    # Each carries its data like today's, so only its version can refuse it.
    with pytest.raises(LogRefused, match=f"is a {version} log"):
        session_metrics(OLD_FIXTURES[version])


def test_the_replay_command_runs_on_the_logged_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys) -> None:
    # Delta 2 S2: only metrics was held to the log's data; replay could read today's files after a retune.
    def retuned() -> config.SliceConfig:
        raise AssertionError("the replay read today's data files")

    log = _short_fixture(tmp_path)
    monkeypatch.setattr(config, "load", retuned)
    assert main(["replay", str(log)]) == 0
    assert "MATCH" in capsys.readouterr().out


def test_a_session_runs_on_the_data_it_logged(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Delta 2 S2: serve read the files once for the log; nothing held it to run on that same reading.
    reads, real_raw = [], config.raw

    def raw_once() -> dict[str, object]:
        reads.append(1)
        assert len(reads) == 1, "serve read the data files a second time"
        return real_raw()

    def no_load() -> config.SliceConfig:
        raise AssertionError("serve read the data files a second time")

    monkeypatch.setattr(config, "raw", raw_once)
    monkeypatch.setattr(config, "load", no_load)
    serve(0.2, 0, llm=False, root=tmp_path, ticks=5, wall_tick_s=FAST_S, start_after_auth=False)
    (log,) = (tmp_path / "sessions").iterdir()
    assert session_metrics(log)["replay_matches"] is True


# --- review round 1 (2026-12-03), Wire integrity S1: a mismatch didn't say whether the rules had changed ----------


def _session_log(tmp_path: Path) -> Path:
    serve(0.2, 0, llm=False, root=tmp_path, ticks=5, wall_tick_s=FAST_S, start_after_auth=False)
    (log,) = (tmp_path / "sessions").iterdir()
    return log


def _rewrite(log: Path, index: int, change: Callable[[dict], None]) -> None:
    lines = log.read_text().splitlines()
    record = json.loads(lines[index])
    change(record)
    lines[index] = json.dumps(record)
    log.write_text("\n".join(lines) + "\n")


def test_a_log_names_the_rules_it_was_recorded_under(tmp_path: Path) -> None:
    meta = json.loads(_session_log(tmp_path).read_text().splitlines()[0])["meta"]
    assert meta["rules"] == RULES_VERSION


def test_a_log_from_other_rules_says_so_when_its_replay_does_not_match(tmp_path: Path) -> None:
    log = _session_log(tmp_path)
    _rewrite(log, 0, lambda r: r["meta"].pop("rules"))  # a log from before the rules were logged
    _rewrite(log, -1, lambda r: r["end"].update(digest="0" * 64))  # whose replay, on these rules, diverges
    text = report(session_metrics(log))
    assert "recorded under rules from before they were logged" in text
    assert f"this code runs {RULES_VERSION}" in text


def test_a_clean_mismatch_on_the_same_rules_is_worded_as_one(tmp_path: Path) -> None:
    log = _session_log(tmp_path)
    _rewrite(log, -1, lambda r: r["end"].update(digest="0" * 64))
    text = report(session_metrics(log))
    assert "the session ended cleanly on another digest" in text
    assert "the session cleanly" not in text


def test_a_cut_off_log_says_it_was_cut_off_before_naming_its_rules(tmp_path: Path) -> None:
    # Delta round, Executor-Wire N3: with no end there is no digest to match, whatever the rules.
    log = _session_log(tmp_path)
    _rewrite(log, 0, lambda r: r["meta"].pop("rules"))
    log.write_text("\n".join(log.read_text().splitlines()[:-1]) + "\n")  # no end record
    text = report(session_metrics(log))
    assert "the session was cut off, with no end record" in text
    assert "recorded under" not in text


def test_words_out_of_earshot_are_counted_said_and_not_heard() -> None:
    # Fix pass review, WI1: every log the tests read had heard on every say, so counting every say as heard passed.
    says = [Say("a", "vendor", heard=True), Say("b", "vendor", heard=False), Say("c", "ai", heard=False), Kindle()]
    assert said_to(says) == {"vendor": {"said": 2, "heard": 1}, "ai": {"said": 1, "heard": 0}}


def test_the_report_counts_the_words_said_to_each_listener_and_how_many_it_heard() -> None:
    # Delta D7, then O199: each listener's words are its own, and the report says how many reached it.
    m = session_metrics(FIXTURE)
    assert m["said"] == {"vendor": {"said": 0, "heard": 0}, "ai": {"said": 1, "heard": 1}}
    assert m["replayed"]["ai_heard"] == 1  # type: ignore[index]
    assert "said: to the vendor 0 (0 heard), to the ai 1 (1 heard)" in report(m)
    assert "said: not counted" in report({**m, "said": None})
