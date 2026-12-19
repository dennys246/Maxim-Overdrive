"""Each voice is told the world as it stands when its line is asked for, and nothing its rules don't hold (lesson 46).

Session 5 (``docs/design/reviews/slice2_build/session5.md``) found the vendor's voice saying "energy" with no energy
in its rules, the persona's "tired" being the only seed; the fleeing vendor told it ran for the alley's mouth when
it ran for the far end; and an answer told the vendor's last change of state, which can be minutes old.
"""

import dataclasses
import io

import pytest
from slice2_pacing import FAST_S
from slice2_quiet import quiet
from slice2_server import ai, config, grounding, npc
from slice2_server.body import Body
from slice2_server.intents import Kindle, Say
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
    assert sim.vendor_doing.refuge == "end", "a precondition: it runs for the far end"
    server, prompts, voice = _speaking(sim)
    server._ask_for_lines(events)
    server._hear(Say("where are you going?", "vendor"), {"type": "say", "text": "", "to": "vendor"})
    _settle(server, voice)
    assert len(prompts) == 2
    for prompt in prompts:
        assert "far end" in prompt
        assert "mouth" not in prompt
        assert "burning now: the dumpster" in prompt  # the fires, read from the simulation (delta round D1)


def test_an_answer_is_told_the_vendors_state_now_not_its_last_change() -> None:
    # The vendor saw the crate burn and warned; the crate is out now and it is back at its stall.
    sim = Sim(quiet(C))
    server, prompts, voice = _speaking(sim)
    sim.vendor_doing = npc.Doing("warn", "crate")
    server._ask_for_lines([{"what": "npc", "state": "warn", "target": "crate", "player_core_c": 37.0}])
    sim.vendor_doing = npc.Doing("idle")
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
    sim.vendor_doing = npc.Doing("doused", "crate")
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


def test_what_the_vendor_does_holds_its_target_and_refuge_or_is_refused() -> None:
    # Architecture S1: three fields that nothing made agree told a voice "the None is burning" when one was set alone.
    for bad in (("warn", None, None), ("idle", "crate", None), ("flee", None, None), ("flee", None, "roof"),
                ("douse", "crate", "end")):  # fmt: skip
        try:
            npc.Doing(*bad)
        except ValueError:
            continue
        raise AssertionError(f"{bad} was accepted")
    assert set(npc.REFUGES) == set(grounding.REFUGE_WORDS), "every refuge has its words (Architecture N1)"


def test_the_vendors_target_and_refuge_never_reach_the_simulations_outcome() -> None:
    # Determinism N1: they are derived each tick from the decision and kept out of the digest, so a run whose target
    # and refuge are rewritten before every tick must end where an untouched run ends.
    def run(poison: bool) -> str:
        sim, _ = _fleeing_from_the_dumpster()
        for _ in range(300):
            d = sim.vendor_doing
            if poison and d.state == "flee":
                sim.vendor_doing = dataclasses.replace(d, refuge="mouth" if d.refuge == "end" else "end")
            elif poison and d.target is not None:
                sim.vendor_doing = dataclasses.replace(d, target="crate_far" if d.target != "crate_far" else "crate")
            sim.step([])
        return sim.digest()

    assert run(poison=True) == run(poison=False)


def test_each_snapshot_holds_only_what_its_speakers_rules_hold() -> None:
    # Architecture S2: the AI's snapshot holds its state, its inputs and the one count its data center keeps.
    vendor = set(npc.Perception.__dataclass_fields__) | {"doing"}
    assert {f.name for f in dataclasses.fields(grounding.VendorNow)} - vendor <= {"burning"}  # Perception.fires, named
    assert {f.name for f in dataclasses.fields(grounding.AiNow)} <= set(ai.INPUTS) | {"state", "exposure"}


def test_a_real_douse_tells_the_vendor_which_fire_it_put_out() -> None:
    # Executor SF1: the doused state comes from the fire's step (Sim._after_fire), not the decision.
    sim = Sim(C)
    sim.body = Body(5.4, 2.4, 0.4, yaw=0.6)  # as test_slice2_sim_vendor._lit_crate: beside the crate, facing it
    assert any(e["what"] == "kindle" and e["ok"] for e in sim.step([Kindle()]))
    for _ in range(100):
        sim.step([])
        if sim.vendor_state == "doused":
            break
    told = grounding.facts(grounding.vendor_now(sim))
    assert told.startswith("you just put out the fire on the crate; nothing is burning; you have no water left"), told


def test_what_the_vendor_is_about_is_kept_every_tick_not_only_on_a_change() -> None:
    # Executor SF1: a flight whose refuge flips, or a warning that moves to a nearer fire, changes no state.
    sim = Sim(quiet(C))
    assert sim._vendor_becomes(npc.Doing("flee", refuge="mouth"))
    assert sim._vendor_becomes(npc.Doing("flee", refuge="end")) == [], "no change of state, so no event"
    assert sim.vendor_doing.refuge == "end"


@pytest.mark.parametrize("state", config.NPC_STATES)
def test_every_vendor_state_has_words(state: str) -> None:
    # Executor SF2: a state with no words would raise on the server's tick thread.
    doing = npc.Doing(
        state, "crate" if state in ("douse", "doused", "warn") else None, "end" if state == "flee" else None
    )
    now = grounding.VendorNow(doing=doing, charges=1, burning=(), player_core_c=37.0, player_warn_c=70.0)
    assert grounding.facts(now)


@pytest.mark.parametrize("state", ai.STATES)
def test_every_ai_state_has_words(state: str) -> None:
    now = grounding.AiNow(state=state, fan_on=True, tank_full=True, burning=(), exposure=0)
    assert grounding.ai_facts(now)


def test_each_voice_is_told_the_fires_and_the_ai_its_empty_tank() -> None:
    # Executor SF3: the fires and an empty tank were told and never checked.
    vendor = grounding.VendorNow(
        doing=npc.Doing("idle"), charges=1, burning=("crate", "dumpster"), player_core_c=37.0, player_warn_c=70.0
    )
    assert "burning now: the crate, the dumpster" in grounding.facts(vendor)
    spent = grounding.AiNow(state="idle", fan_on=True, tank_full=False, burning=("stall",), exposure=1)
    told = grounding.ai_facts(spent)
    assert "your water tank is empty" in told
    assert "burning now: the stall" in told
