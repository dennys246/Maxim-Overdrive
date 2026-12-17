"""The AI at the server (plan §3.4, §3.5): words near its camera reach it as a logged request; a client can't send one;
its lines are spoken, logged with their speaker, and never become an act."""

import io
import json
import socket
from pathlib import Path

import pytest
from slice2_pacing import FAST_S
from slice2_server import config, logbook
from slice2_server.intents import Ask
from slice2_server.server import Server
from slice2_server.sim import Sim
from slice2_server.voice import Voice
from slice2_server.wire import encode
from test_slice2_server import META, TOKEN, _hello, _read_to_close

CFG = config.load()


def _near_the_camera(sim: Sim) -> None:
    m = CFG.ai.mind
    sim.body.x, sim.body.y = m.camera_x, m.camera_y - 1.5  # in the alley, under the camera on the room's wall
    assert sim.ai_hears(), "a precondition: the player stands within its hearing"


def _session(messages: list[dict[str, object]], *, near: bool, ai_says: str | None = None) -> tuple[list, list, Sim]:
    """Run a few ticks with ``messages`` sent after the hello: (what the client got, the log's records, the sim)."""
    log = io.StringIO()
    log.write(META)
    sim = Sim(CFG)
    if near:
        _near_the_camera(sim)
    model = None if ai_says is None else (lambda prompt, timeout: ai_says)
    ai_voice = Voice(CFG.ai.voice, CFG.ai.canned, model)
    server = Server(sim, token=TOKEN, log=log, voice=Voice(CFG.npc.voice, CFG.npc.canned, None), ai_voice=ai_voice,
                    wall_tick_s=FAST_S)  # fmt: skip
    with socket.create_connection(("127.0.0.1", server.port)) as sock:
        sock.sendall(_hello() + b"".join(encode(m) for m in messages))
        server.run(3, start_after_auth=True)
        if model is not None:
            for pending in ai_voice._pending:
                pending.result(timeout=10)
            server._deliver_lines()
        server.close()
        got = _read_to_close(sock)
    return got, [json.loads(x) for x in log.getvalue().splitlines()], sim


def _intents(records: list[dict]) -> list[dict]:
    return [i for r in records if "intents" in r for i in r["intents"]]


def _lines(records: list[dict]) -> list[dict]:
    return [r["line"] for r in records if "line" in r]


def test_words_near_the_camera_reach_the_ai_as_a_logged_request_and_it_answers() -> None:
    got, records, sim = _session([{"type": "say", "text": "Spray the stall!"}], near=True)
    assert _intents(records) == [{"type": "say", "text": "Spray the stall!"}, {"type": "ask", "act": "spray_stall"}]
    assert sim.dc.request == "spray_stall"
    assert [(line["speaker"], line["reply"]) for line in _lines(records)] == [("ai", True)]
    assert any(m["type"] == "event" and m["what"] == "ai_heard" for m in got)


def test_words_away_from_the_camera_reach_the_vendor_and_not_the_ai() -> None:
    _, records, sim = _session([{"type": "say", "text": "Spray the stall!"}], near=False)
    assert not sim.ai_hears()
    assert _intents(records) == [{"type": "say", "text": "Spray the stall!"}]
    assert (sim.dc.request, sim.dc.exposure) == (None, 0)
    assert [(line["speaker"], line["reply"]) for line in _lines(records)] == [("vendor", True)]


def test_words_that_ask_nothing_still_reach_it_as_an_empty_request() -> None:
    _, records, sim = _session([{"type": "say", "text": "hello up there"}], near=True)
    assert _intents(records)[1] == {"type": "ask", "act": None}
    assert sim.dc.exposure == 1, "its answer is a talk, and talking is seen"


def test_a_client_cannot_send_the_servers_ask() -> None:
    got, records, sim = _session([{"type": "ask", "act": "spray_stall"}], near=True)
    assert any(m["type"] == "error" and m["code"] == "bad_intent" for m in got)
    assert _intents(records) == []
    assert (sim.dc.request, sim.dc.exposure) == (None, 0)


def test_the_ais_line_never_becomes_an_act(tmp_path: Path) -> None:
    # Its model says it will spray and switch the fan; the player's words asked nothing. Nothing in the world moves.
    _, records, sim = _session(
        [{"type": "say", "text": "nice evening"}], near=True, ai_says="Spraying the stall, fan off!"
    )
    assert [line["text"] for line in _lines(records)] == ["Spraying the stall, fan off!"]
    assert _intents(records)[1] == {"type": "ask", "act": None}
    assert (sim.dc.request, sim.dc.tank.full, sim.dc.fan_on) == (None, True, True)
    path = tmp_path / "said.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in records))
    lines = [r["line"] for _, r in logbook.read(path) if "line" in r]  # the reader takes the AI's line
    assert [line["speaker"] for line in lines] == ["ai"]


def test_the_welcome_says_where_the_ais_camera_is() -> None:
    got, _, _ = _session([], near=False)
    m = CFG.ai.mind
    assert next(x for x in got if x["type"] == "welcome")["ai_camera"] == [m.camera_x, m.camera_y, m.camera_z]


def _a_log_with_line(tmp_path: Path, **line: object) -> Path:
    said = {"type": "npc_line", "text": "hi", "state": "idle", "source": "canned", "latency_s": 0.0, "queued_s": 0.0,
            "why_canned": "no model configured", "reply": True, **line}  # fmt: skip
    path = tmp_path / "line.jsonl"
    path.write_text(META + json.dumps({"line": said, "tick": 0}) + "\n")
    return path


@pytest.mark.parametrize(
    ("line", "refused"),
    [
        ({"speaker": "ai", "state": "spray_stall"}, None),
        ({"state": "flee"}, None),  # no speaker: the vendor's, as every slice 1 line
        ({"speaker": "vendor", "state": "spray_stall"}, "a line the server"),  # an AI state in the vendor's mouth
        ({"speaker": "ai", "state": "flee"}, "a line the server"),
        ({"speaker": "crowd"}, "a line's speaker"),
        ({"speaker": ["ai"]}, "a line's speaker"),
    ],
)
def test_the_log_reader_holds_each_speaker_to_its_own_states(tmp_path: Path, line: dict, refused: str | None) -> None:
    path = _a_log_with_line(tmp_path, **line)
    if refused is None:
        assert [r["line"]["state"] for _, r in logbook.read(path) if "line" in r] == [line["state"]]
        return
    with pytest.raises(logbook.LogRefused, match=refused):
        list(logbook.read(path))


def test_the_ais_spray_goes_to_the_fire_and_spends_its_tank_not_the_vendors_charge() -> None:
    sim = Sim(CFG)
    sim.charges = 0  # the vendor's extinguisher is spent, so the stall's small fire is the AI's to put out
    stall = sim.fire.fuels["stall"]
    assert sim.fire.kindle("stall") is None
    sim.step([])
    assert stall.burning, "a precondition: the stall's fire reached the world through the applier"
    sim.step([Ask("spray_stall")])
    sim.dc.since_act_s = 1e9  # past its cooldown, so the request decides it now
    events = [e for _ in range(3) for e in sim.step([])]
    doused = [e for e in events if e["what"] == "doused"]
    assert [(e["region"], e["by"]) for e in doused] == [("stall", "ai")]
    assert (stall.burning, sim.dc.tank.spent_on, sim.charges) == (False, "stall", 0), "the AI's douse isn't charged"
