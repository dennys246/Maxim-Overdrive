"""Each voice is told the world as it stands when its line is asked for, and nothing its rules don't hold (lesson 46).

Session 5 (``docs/design/reviews/slice2_build/session5.md``) found the vendor's voice saying "energy" with no energy
in its rules, the persona's "tired" being the only seed; the fleeing vendor told it ran for the alley's mouth when
it ran for the far end; and an answer told the vendor's last change of state, which can be minutes old.
"""

import io

from slice2_pacing import FAST_S
from slice2_quiet import quiet
from slice2_server import config, grounding
from slice2_server.intents import Say
from slice2_server.server import Server
from slice2_server.sim import Sim
from slice2_server.voice import Voice

C = config.load()
TOKEN = "t" * 32


def _speaking(sim: Sim, *, ai: bool = False) -> tuple[Server, list[str], Voice]:
    """A server whose vendor (or AI) voice keeps every prompt it is given."""
    prompts: list[str] = []
    speaker = C.ai if ai else C.npc
    voice = Voice(speaker.voice, speaker.canned, lambda prompt, _timeout: (prompts.append(prompt), "Line.")[1])
    kw = {"ai_voice": voice} if ai else {"voice": voice}
    return Server(sim, token=TOKEN, log=io.StringIO(), wall_tick_s=FAST_S, **kw), prompts, voice


def _settle(server: Server, voice: Voice) -> None:
    for pending in list(voice._pending):
        pending.result(timeout=10)
    server.close()


def _fleeing_from_the_dumpster() -> tuple[Sim, list[dict[str, object]]]:
    """The vendor by the dumpster as it grows at once: it flees, to the far end (the dumpster is by the mouth)."""
    sim = Sim(quiet(C))
    sim.vendor.x, sim.vendor.y = 3.547, 2.862  # session 1's pinned place (test_slice2_sim_vendor.FLEES)
    assert sim.fire.kindle("dumpster") is None
    sim.step([])
    sim.fire.fuels["dumpster"].burning_s = 1e6
    events: list[dict[str, object]] = []
    while sim.vendor_state != "flee":
        events = sim.step([])
    return sim, events


def test_a_fleeing_vendor_is_told_the_refuge_it_runs_for() -> None:
    sim, events = _fleeing_from_the_dumpster()
    assert sim.vendor_refuge == "end", "a precondition: it runs for the far end"
    server, prompts, voice = _speaking(sim)
    server._ask_for_lines(events)
    server._hear(Say("where are you going?", "vendor"), {"type": "say", "text": "", "to": "vendor"})
    _settle(server, voice)
    assert len(prompts) == 2
    for prompt in prompts:
        assert "far end" in prompt
        assert "mouth" not in prompt


def test_an_answer_is_told_the_vendors_state_now_not_its_last_change() -> None:
    # The vendor saw the crate burn and warned; the crate is out now and it is back at its stall.
    sim = Sim(quiet(C))
    server, prompts, voice = _speaking(sim)
    sim.vendor_state, sim.vendor_target = "warn", "crate"
    server._ask_for_lines([{"what": "npc", "state": "warn", "target": "crate", "player_core_c": 37.0}])
    sim.vendor_state, sim.vendor_target = "idle", None
    server._hear(Say("is it safe?", "vendor"), {"type": "say", "text": "", "to": "vendor"})
    _settle(server, voice)
    assert "the crate is burning" not in prompts[1]
    assert "nothing is burning" in prompts[1]


def test_the_vendor_is_told_whether_it_has_water_left() -> None:
    sim = Sim(quiet(C))
    full = grounding.facts(grounding.vendor_now(sim))
    sim.charges = 0
    spent = grounding.facts(grounding.vendor_now(sim))
    assert "water for one small fire" in full
    assert "no water left" in spent


def test_an_ai_answer_is_told_its_tank_and_fan_now() -> None:
    sim = Sim(quiet(C))
    server, prompts, voice = _speaking(sim, ai=True)
    sim.body.x, sim.body.y = C.ai.mind.camera_x, C.ai.mind.camera_y - 1.0  # under its camera, in range
    sim.dc.fan_on = False
    server._hear(Say("what can you do?", "ai"), {"type": "say", "text": "", "to": "ai"})
    _settle(server, voice)
    assert "your water tank is full" in prompts[0]
    assert "your fan is off" in prompts[0]


def test_one_line_per_speaker_per_tick_and_it_is_the_state_that_stands() -> None:
    # A vendor beside a small fire can start dousing and put it out in one tick: "I'll get it" is stale by then.
    sim = Sim(quiet(C))
    server, prompts, voice = _speaking(sim)
    sim.vendor_state, sim.vendor_target = "doused", "crate"
    server._ask_for_lines([
        {"what": "npc", "state": "douse", "target": "crate", "player_core_c": 37.0},
        {"what": "npc", "state": "doused", "target": "crate", "player_core_c": 37.0},
    ])  # fmt: skip
    _settle(server, voice)
    assert len(prompts) == 1
    assert "you just put out the fire on the crate" in prompts[0]


def test_no_persona_claims_a_body_state_its_rules_do_not_hold() -> None:
    # Neither speaker has hunger, tiredness or energy in its rules; a persona that says so makes the voice invent them.
    for persona in (C.npc.voice.persona, C.ai.voice.persona):
        words = set(persona.lower().replace(",", " ").replace(".", " ").split())
        assert not words & {"tired", "hungry", "exhausted", "sleepy", "energy", "weary", "injured"}, persona
