"""The AI at the server (plan §3.4, §3.5): words to it, within its camera's range, reach it as a logged request; a
client can't send one; its lines are spoken, logged with their speaker, and never become an act. Who hears is the
player's choice, checked against each listener's own range (O199)."""

import dataclasses
import io
import itertools
import json
import math
import socket
from pathlib import Path

import pytest
from slice2_pacing import FAST_S
from slice2_server import config, hearing, logbook
from slice2_server.intents import Ask, Say
from slice2_server.server import Server
from slice2_server.sim import Sim
from slice2_server.voice import Voice
from slice2_server.wire import encode
from test_slice2_server import META, TOKEN, _hello, _read_to_close

CFG = config.load()
UNDER_THE_CAMERA = (7.0, 2.2)  # in the alley, within the camera's range and beyond the vendor's
BESIDE_THE_VENDOR = (4.6, 2.4)  # in front of the stall: within both ranges, nearer the vendor (session 1's place)
AT_THE_FAR_END = (11.0, 1.0)  # out of both ranges


def _place(sim: Sim, at: tuple[float, float]) -> None:
    sim.body.x, sim.body.y = at


def _session(
    messages: list[dict[str, object]],
    *,
    at: tuple[float, float] | None = None,
    tripped: bool = False,
    ai_says: str | None = None,
    busy: bool = False,
) -> tuple[list, list, Sim, Server]:
    """Run a few ticks with ``messages`` sent after the hello: (what the client got, the log's records, the sim)."""
    log = io.StringIO()
    log.write(META)
    sim = Sim(CFG)
    if at is not None:
        _place(sim, at)
    if tripped:
        sim.dc.rack.tripped_s = 60.0
    model = None if ai_says is None else (lambda prompt, timeout: ai_says)
    ai_voice = Voice(CFG.ai.voice, CFG.ai.canned, model)
    if busy:
        ai_voice.busy = lambda: True  # type: ignore[method-assign]  # an answer still being generated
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
    return got, [json.loads(x) for x in log.getvalue().splitlines()], sim, server


def _intents(records: list[dict]) -> list[dict]:
    return [i for r in records if "intents" in r for i in r["intents"]]


def _lines(records: list[dict]) -> list[dict]:
    return [r["line"] for r in records if "line" in r]


def _asks(records: list[dict]) -> list[dict]:
    return [i for i in _intents(records) if i["type"] == "ask"]


def _who_answered(records: list[dict]) -> list[tuple[str, bool]]:
    return [(line["speaker"], line["reply"]) for line in _lines(records)]


SAY = {"type": "say", "text": "Spray the stall!", "to": "ai"}
SAY_VENDOR = {"type": "say", "text": "Spray the stall!", "to": "vendor"}


def _heard(message: dict[str, object], heard: bool) -> dict[str, object]:
    return {**message, "heard": heard}


def _heard_messages(got: list[dict]) -> list[dict]:
    return [m for m in got if m["type"] == "heard"]


def test_each_listener_hears_within_its_own_range() -> None:
    sim = Sim(CFG)
    _place(sim, (7.0, 1.2))  # 2.95 m from the camera to the chest
    assert hearing.in_range(sim, "ai"), "within its range"
    _place(sim, (7.0, 1.0))  # 3.10 m
    assert not hearing.in_range(sim, "ai"), "beyond its 3.0 m range"
    reach = CFG.npc.vendor.hear_range_m
    _place(sim, (sim.vendor.x + reach - 0.01, sim.vendor.y))
    assert hearing.in_range(sim, "vendor")
    _place(sim, (sim.vendor.x + reach + 0.01, sim.vendor.y))
    assert not hearing.in_range(sim, "vendor")
    with pytest.raises(ValueError, match="no listener"):
        hearing.in_range(sim, "crowd")


def test_words_under_the_camera_reach_the_ai_as_a_logged_request_and_it_answers() -> None:
    got, records, sim, _ = _session([SAY], at=UNDER_THE_CAMERA)
    assert _intents(records) == [_heard(SAY, True), {"type": "ask", "act": "spray_stall", "answered": True}]
    assert (sim.dc.request, sim.dc.exposure) == ("spray_stall", 1)
    assert _who_answered(records) == [("ai", True)]
    assert any(m["type"] == "event" and m["what"] == "ai_heard" for m in got)
    assert _heard_messages(got) == [{"type": "heard", "to": "ai", "heard": True, "act": "spray_stall"}]


def test_words_to_the_ai_beside_the_vendor_reach_the_ai_though_the_vendor_is_nearer() -> None:
    # Session 1: eight lines meant for the AI, said here, all reached the vendor under the nearer-listener rule.
    _, records, sim, _ = _session([SAY], at=BESIDE_THE_VENDOR)
    assert _intents(records) == [_heard(SAY, True), {"type": "ask", "act": "spray_stall", "answered": True}]
    assert sim.dc.request == "spray_stall"
    assert _who_answered(records) == [("ai", True)]


def test_words_to_the_vendor_reach_the_vendor_though_the_camera_is_in_range() -> None:
    got, records, sim, _ = _session([SAY_VENDOR], at=BESIDE_THE_VENDOR)
    assert _intents(records) == [_heard(SAY_VENDOR, True)]
    assert (sim.dc.request, sim.dc.exposure) == (None, 0)
    assert _who_answered(records) == [("vendor", True)]
    assert _heard_messages(got) == [{"type": "heard", "to": "vendor", "heard": True, "act": None}]


@pytest.mark.parametrize("message", [SAY, SAY_VENDOR], ids=["ai", "vendor"])
def test_words_out_of_earshot_reach_no_one_and_the_player_is_told(message: dict[str, object]) -> None:
    got, records, sim, _ = _session([message], at=AT_THE_FAR_END)
    assert _intents(records) == [_heard(message, False)]
    assert (sim.dc.request, sim.dc.exposure) == (None, 0)
    assert _who_answered(records) == []
    assert _heard_messages(got) == [{"type": "heard", "to": message["to"], "heard": False, "act": None}]


# Where the vendor stands while the player talks: at its stall, where session 1 pinned it while fleeing, at the
# refuges it flees to, and where it douses the crate from (lesson 78: a point test proves the code, not that play
# reaches it, so the sweep covers the places play put it).
VENDOR_AT = {
    "stall": (CFG.npc.vendor.stall_x, CFG.npc.vendor.stall_y),
    "pinned fleeing": (3.547, 2.862),
    "mouth": (CFG.npc.vendor.safe_x, CFG.npc.vendor.safe_y),
    "far end": (CFG.npc.vendor.safe_end_x, CFG.npc.vendor.safe_end_y),
    "dousing the crate": (5.6, 2.2),
}


def _floor(sim: Sim) -> list[tuple[float, float]]:
    """The centre of every floor square the player's body can stand on, at the world's 0.2 m."""
    from slice2_server import nav  # noqa: PLC0415
    from slice2_server.body import Cells  # noqa: PLC0415

    free = nav.standable(Cells(sim.frame.solid, sim.frame.dx_m), sim.body.feet_z, CFG.body)
    dx = sim.frame.dx_m
    return [((i + 0.5) * dx, (j + 0.5) * dx) for i, j in zip(*free.nonzero(), strict=True)]


@pytest.mark.parametrize("vendor_at", VENDOR_AT, ids=list(VENDOR_AT))
def test_over_the_whole_floor_each_listener_hears_by_its_own_range_alone(vendor_at: str) -> None:
    # O199: wherever the vendor stands, words to the AI reach it exactly where the camera's range covers the player,
    # and words to the vendor exactly where the vendor's covers them; neither listener ever takes the other's words.
    sim = Sim(CFG)
    sim.vendor.x, sim.vendor.y = VENDOR_AT[vendor_at]
    m, z = CFG.ai.mind, sim.body.feet_z + 1.0
    floor = _floor(sim)
    assert len(floor) > 500, "the sweep covers the alley's floor"
    ai_heard = 0
    for at in floor:
        _place(sim, at)
        to_camera = math.dist((*at, z), (m.camera_x, m.camera_y, m.camera_z))
        to_vendor = math.dist(at, (sim.vendor.x, sim.vendor.y))
        for to, near in (("ai", to_camera <= m.hear_range_m), ("vendor", to_vendor <= CFG.npc.vendor.hear_range_m)):
            heard = hearing.hear(sim, Say("spray the stall", to), voice_busy=False, last_answer_tick=None)
            assert heard.heard is near, (vendor_at, at, to)
            assert (heard.ask is not None) is (near and to == "ai"), (vendor_at, at, to)
        ai_heard += to_camera <= m.hear_range_m
    assert ai_heard > 50, "the camera's range covers a stretch of floor"


def test_words_that_ask_nothing_reach_it_and_leave_a_fresh_request_standing() -> None:
    _, records, sim, _ = _session([SAY, {"type": "say", "text": "hurry!", "to": "ai"}], at=UNDER_THE_CAMERA)
    assert [a["act"] for a in _asks(records)] == ["spray_stall", None]
    assert sim.dc.request == "spray_stall", "'hurry!' doesn't cancel the stall (Executor EX7)"


def test_one_answer_a_tick_and_a_burst_of_words_costs_one_talk() -> None:
    _, records, sim, _ = _session([SAY] * 5, at=UNDER_THE_CAMERA)
    assert [a["answered"] for a in _asks(records)] == [True, False, False, False, False]
    assert sim.dc.exposure == 1, "only the answered ask is charged (Executor EX3, Physics WP5)"
    assert _who_answered(records) == [("ai", True)]


def test_a_tripped_ai_hears_and_neither_answers_nor_pays() -> None:
    _, records, sim, _ = _session([SAY], at=UNDER_THE_CAMERA, tripped=True)
    assert _asks(records) == [{"type": "ask", "act": "spray_stall", "answered": False}]
    assert (sim.dc.request, sim.dc.exposure) == ("spray_stall", 0)
    assert [who for who in _who_answered(records) if who[1]] == [], "its 'down' line is no answer"


def test_a_busy_voice_answers_nothing_more_and_is_charged_nothing() -> None:
    _, records, sim, _ = _session([SAY], at=UNDER_THE_CAMERA, busy=True)
    assert [a["answered"] for a in _asks(records)] == [False]
    assert sim.dc.exposure == 0


def test_a_client_cannot_send_the_servers_ask() -> None:
    message = {"type": "ask", "act": "spray_stall", "answered": True}
    got, records, sim, _ = _session([message], at=UNDER_THE_CAMERA)
    assert any(m["type"] == "error" and m["code"] == "bad_intent" for m in got)
    assert _intents(records) == []
    assert (sim.dc.request, sim.dc.exposure) == (None, 0)


def test_the_ais_line_never_becomes_an_act(tmp_path: Path) -> None:
    # Its model says it will spray and switch the fan; the player's words asked nothing. Nothing in the world moves.
    said = {"type": "say", "text": "nice evening", "to": "ai"}
    _, records, sim, _ = _session([said], at=UNDER_THE_CAMERA, ai_says="Spraying the stall, fan off!")
    assert [line["text"] for line in _lines(records)] == ["Spraying the stall, fan off!"]
    assert _asks(records) == [{"type": "ask", "act": None, "answered": True}]
    assert (sim.dc.request, sim.dc.tank.full, sim.dc.fan_on) == (None, True, True)
    path = tmp_path / "said.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in records))
    lines = [r["line"] for _, r in logbook.read(path) if "line" in r]  # the reader takes the AI's line
    assert [line["speaker"] for line in lines] == ["ai"]


def test_a_change_of_the_ais_state_asks_its_voice_for_a_line_and_idle_asks_none() -> None:
    # Executor EX5: these lines ran under no test.
    prompts: list[str] = []
    ai_voice = Voice(CFG.ai.voice, CFG.ai.canned, lambda prompt, timeout: (prompts.append(prompt), "Fan's off.")[1])
    log = io.StringIO()
    server = Server(Sim(CFG), token=TOKEN, log=log, ai_voice=ai_voice, wall_tick_s=FAST_S)
    server._ask_for_lines([{"what": "ai", "state": "idle", "exposure": 0}])
    server.sim.dc.ai_state, server.sim.dc.exposure = "fan_off", 3  # the line is about the AI as it stands (grounding)
    server._ask_for_lines([{"what": "ai", "state": "fan_off", "act": "fan_off", "exposure": 3}])
    for pending in ai_voice._pending:
        pending.result(timeout=10)
    server._deliver_lines()
    server.close()
    assert len(prompts) == 1, "idle asks for no line"
    assert "switched off the fan" in prompts[0]
    assert "acted 3 times" in prompts[0]
    lines = [json.loads(x)["line"] for x in log.getvalue().splitlines() if '"line"' in x]
    assert [(line["speaker"], line["state"], line["reply"]) for line in lines] == [("ai", "fan_off", False)]


def test_the_welcome_says_where_the_ais_camera_is() -> None:
    got, _, _, _ = _session([])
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
    events = sim.step([Ask("spray_stall", answered=True)]) + [e for _ in range(3) for e in sim.step([])]
    doused = [e for e in events if e["what"] == "doused"]
    assert [(e["region"], e["by"]) for e in doused] == [("stall", "ai")]
    assert (stall.burning, sim.dc.tank.spent_on, sim.charges) == (False, "stall", 0), "the AI's douse isn't charged"


# --- the delta round's untested mechanisms (EX4, EX5, A4, D3, D8) ----------------------------------------------------


def test_the_stall_threat_the_ai_is_handed_is_the_fires() -> None:
    # EX4: the threat _ai_step reads, the dumpster's flux on the stall over its critical flux, reaches the AI's mind.
    vendor = dataclasses.replace(CFG.npc.vendor, charges=0)
    sim = Sim(dataclasses.replace(CFG, npc=dataclasses.replace(CFG.npc, vendor=vendor)))
    seen: list[tuple[float, float]] = []
    think = sim.dc.think

    def watched(burning: list[str], threat: float, dt: float) -> object:
        seen.append((threat, sim.fire.flux_on("stall") / sim.fire.critical_flux_w_m2("stall")))
        return think(burning, threat, dt)

    sim.dc.think = watched  # type: ignore[method-assign,assignment]
    assert sim.fire.kindle("dumpster") is None
    for _ in range(600):
        sim.step([])
    assert all(handed == pytest.approx(fire, rel=1e-12) for handed, fire in seen)
    assert max(handed for handed, _ in seen) > 0.5, "a minute in, the dumpster threatens the stall"


def test_the_ai_reports_a_change_of_state_and_nothing_else() -> None:
    # EX5: an "ai" event only when its state changes, so its voice is asked once per change.
    sim = Sim(CFG)
    states = [e["state"] for _ in range(200) for e in sim.step([]) if e["what"] == "ai"]
    assert all(a != b for a, b in itertools.pairwise(states)), states
    assert len(states) <= 2, "a calm alley: at most the fan's one switch and back to idle"


def test_the_ai_never_sprays_a_fire_the_vendor_is_dousing_that_tick() -> None:
    # A4: one douse, one douser. The vendor douses its own stall's small fire; the AI, asked, keeps its tank.
    sim = Sim(CFG)
    assert sim.fire.kindle("stall") is None
    sim.step([])
    events = sim.step([Ask("spray_stall", answered=True)])
    assert [(e["region"], e["by"]) for e in events if e["what"] == "doused"] == [("stall", "vendor")]
    assert sim.dc.tank.full, "the AI left the stall to the vendor"


def test_answers_keep_their_gap_and_words_in_it_are_heard_unanswered() -> None:
    # D3: a held Enter with canned lines once answered every tick and tripped the rack at tick 421.
    sim = Sim(CFG)
    _place(sim, UNDER_THE_CAMERA)
    gap = round(CFG.ai.mind.reply_gap_s / sim.tick_s)
    sim.tick = 100
    hi = Say("hi", "ai")
    early = hearing.hear(sim, hi, voice_busy=False, last_answer_tick=100 - gap + 1).ask
    rested = hearing.hear(sim, hi, voice_busy=False, last_answer_tick=100 - gap).ask
    busy = hearing.hear(sim, hi, voice_busy=True, last_answer_tick=None).ask
    assert (early, rested, busy) == (Ask(None, answered=False), Ask(None, answered=True), Ask(None, answered=False))


def _say_to_ai(server: Server, text: str) -> None:
    server._hear(Say(text, "ai"), {"type": "say", "text": text, "to": "ai"})


def test_words_the_ai_heard_and_did_not_answer_reach_its_next_prompt() -> None:
    # D8 (M13): words in a reply's gap go into the voice's memory for its next line.
    prompts: list[str] = []
    ai_voice = Voice(CFG.ai.voice, CFG.ai.canned, lambda prompt, timeout: (prompts.append(prompt), "Noted.")[1])
    sim = Sim(CFG)
    _place(sim, UNDER_THE_CAMERA)
    server = Server(sim, token=TOKEN, log=io.StringIO(), ai_voice=ai_voice, wall_tick_s=FAST_S)
    _say_to_ai(server, "first words")
    _say_to_ai(server, "second words, in the gap")
    for pending in ai_voice._pending:
        pending.result(timeout=10)
    sim.tick += round(CFG.ai.mind.reply_gap_s / sim.tick_s)
    _say_to_ai(server, "third words")
    for pending in ai_voice._pending:
        pending.result(timeout=10)
    server.close()
    assert "second words, in the gap" in prompts[-1]


def test_each_speakers_voice_numbers_are_its_own(tmp_path: Path) -> None:
    # D8 (M7): one vendor line and one AI line, counted apart.
    from slice2_server.metrics import session_metrics  # noqa: PLC0415

    def line(speaker: str, latency: float) -> str:
        said = {"type": "npc_line", "speaker": speaker, "text": "hi", "state": "idle", "source": "llm",
                "latency_s": latency, "queued_s": 0.0, "why_canned": None, "reply": True}  # fmt: skip
        return json.dumps({"line": said, "tick": 0}) + "\n"

    path = tmp_path / "two.jsonl"
    path.write_text(
        META
        + line("vendor", 1.0)
        + line("ai", 3.0)
        + json.dumps({"end": {"tick": 0, "digest": Sim(CFG).digest()}})
        + "\n"
    )
    m = session_metrics(path)
    assert (m["voice"]["lines"], m["voice"]["latency_p95_s"]) == (1, 1.0)  # type: ignore[index]
    assert (m["ai_voice"]["lines"], m["ai_voice"]["latency_p95_s"]) == (1, 3.0)  # type: ignore[index]


# --- "the fire": the burning fuel the AI can spray nearest its camera (session 2) -------------------------------------


def _burning(sim: Sim, *names: str) -> Sim:
    for name in names:
        assert sim.fire.kindle(name) is None
    sim.step([])
    if [n for n, f in sim.fire.fuels.items() if f.burning] != [n for n in sim.fire.fuels if n in names]:
        raise RuntimeError(f"a precondition: only {names} burn")
    return sim


@pytest.mark.parametrize(
    ("burning", "meant"),
    [((), None), (("crate",), None), (("stall",), "spray_stall"), (("dumpster",), "spray_dumpster"),
     (("stall", "dumpster"), "spray_stall")],  # the stall's centroid is 2.63 m from the lens, the dumpster's 3.44 m
    ids=["nothing", "only-the-crate", "stall", "dumpster", "both"],
)  # fmt: skip
def test_the_fire_is_the_burning_fuel_it_can_spray_nearest_its_camera(burning: tuple, meant: str | None) -> None:
    assert hearing.fire_meant(_burning(Sim(CFG), *burning)) == meant


def test_the_fire_is_the_nearest_not_the_first_named() -> None:
    # With the lens moved over the dumpster, both burning means the dumpster, though ai.FUELS names the stall first.
    mind = dataclasses.replace(CFG.ai.mind, camera_x=2.0)
    sim = Sim(dataclasses.replace(CFG, ai=dataclasses.replace(CFG.ai, mind=mind)))
    assert hearing.fire_meant(_burning(sim, "stall", "dumpster")) == "spray_dumpster"


def test_words_for_the_fire_reach_the_ai_as_a_request_for_the_burning_stall() -> None:
    sim = _burning(Sim(CFG), "stall")
    _place(sim, UNDER_THE_CAMERA)
    heard = hearing.hear(sim, Say("put out the fire!", "ai"), voice_busy=False, last_answer_tick=None)
    assert heard == hearing.Heard(True, Ask("spray_stall", answered=True))
