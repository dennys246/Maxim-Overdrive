"""The data center's AI (plan §3.5, S2-3): its scores, its choice, the words it hears, and what each act costs."""

import dataclasses

import pytest
from slice2_server import ai, config
from slice2_server.ai import AiValues, Perception, decide, request_from, scores
from slice2_server.data_center import DataCenter

CFG = config.load()
V, P = CFG.ai.values, CFG.ai.mind


def _seen(**changes: object) -> Perception:
    calm = Perception(
        room_c=25.0, intake_c=25.0, rack_c=40.0, rack_trip_c=CFG.room.rack.trip_c, tripped=False, fan_on=True,
        tank_full=True, burning=(), stall_threat=0.0, request=None, request_age_s=0.0,
    )  # fmt: skip
    return dataclasses.replace(calm, **changes)  # type: ignore[arg-type]


def test_the_listed_inputs_are_what_it_perceives() -> None:
    assert tuple(CFG.ai.inputs) == ai.INPUTS == tuple(f.name for f in dataclasses.fields(Perception))


def test_the_fan_is_worth_the_rack_times_how_much_the_intake_would_cool_the_room() -> None:
    got = scores(_seen(fan_on=False, room_c=30.0, intake_c=30.0 - P.fan_band_k / 2), V, P)
    assert got["fan_on"] == pytest.approx(V.rack * 0.5 - V.exposure)
    hot = scores(_seen(fan_on=True, room_c=30.0, intake_c=30.0 + 2 * P.fan_band_k), V, P)
    assert hot["fan_off"] == pytest.approx(V.rack - V.exposure), "clamped at all of the rack"


def test_a_spray_pays_for_the_water_and_an_empty_tank_offers_none() -> None:
    got = scores(_seen(burning=("stall",)), V, P)
    assert got["spray_stall"] == pytest.approx(V.stall - V.exposure - V.water)
    assert not {a for a in scores(_seen(burning=("stall",), tank_full=False), V, P) if a.startswith("spray_")}


def test_the_dumpster_is_worth_the_stalls_threat_and_the_hot_intake() -> None:
    seen = _seen(burning=("dumpster",), stall_threat=0.5, room_c=25.0, intake_c=25.0 + P.fan_band_k)
    expected = V.stall * 0.5 + V.rack * 1.0 - V.exposure - V.water
    assert scores(seen, V, P)["spray_dumpster"] == pytest.approx(expected)
    fan_off = dataclasses.replace(seen, fan_on=False)
    assert scores(fan_off, V, P)["spray_dumpster"] == pytest.approx(V.stall * 0.5 - V.exposure - V.water)


def test_the_room_head_is_worth_the_racks_threat_less_the_wetting() -> None:
    hot = _seen(rack_c=CFG.room.rack.trip_c)
    assert scores(hot, V, P)["spray_room"] == pytest.approx(V.rack * (1.0 - P.wet_cost) - V.exposure - V.water)


def test_a_request_adds_heed_only_while_it_is_fresh() -> None:
    plain = scores(_seen(burning=("stall",)), V, P)["spray_stall"]
    fresh = scores(_seen(burning=("stall",), request="spray_stall", request_age_s=P.request_s), V, P)
    stale = scores(_seen(burning=("stall",), request="spray_stall", request_age_s=P.request_s + 0.1), V, P)
    assert (fresh["spray_stall"], stale["spray_stall"]) == (pytest.approx(plain + V.heed), plain)


def test_a_tripped_rack_is_down_whatever_scores() -> None:
    assert decide(_seen(tripped=True, burning=("stall",)), V, P, since_act_s=1e9) == ai.AiDecision("down", None, 0.0)


def test_it_acts_only_over_the_threshold_and_after_the_cooldown() -> None:
    eager = dataclasses.replace(V, water=0.0, heed=0.0)
    seen = _seen(burning=("stall",))
    assert decide(seen, eager, P, since_act_s=P.cooldown_s).act == "spray_stall"
    assert decide(seen, eager, P, since_act_s=P.cooldown_s - 0.1).state == "idle", "the cooldown holds it back"
    score = eager.stall - eager.exposure
    assert decide(seen, eager, dataclasses.replace(P, act_threshold=score), since_act_s=1e9).act == "spray_stall"
    held = decide(seen, eager, dataclasses.replace(P, act_threshold=score + 0.01), since_act_s=1e9)
    assert (held.state, held.score) == ("idle", pytest.approx(score))


def test_a_score_that_sums_to_the_threshold_reaches_it() -> None:
    # Executor EX9: 0.1 + 0.3 - 0.1 - 0.1 was 0.19999999999999998, under a 0.2 threshold by one rounding.
    small = AiValues(rack=0.0, stall=0.1, exposure=0.1, water=0.1, heed=0.3)
    seen = _seen(burning=("stall",), request="spray_stall")
    assert scores(seen, small, P)["spray_stall"] == 0.2
    assert decide(seen, small, dataclasses.replace(P, act_threshold=0.2), since_act_s=1e9).act == "spray_stall"


@pytest.mark.parametrize("asked", ai.REQUESTS)
def test_words_alone_never_make_an_act_with_the_shipped_values(asked: str) -> None:
    # The delta round's D1: in a calm room nothing an act would save, so no request makes the AI act (S2-3).
    seen = _seen(request=asked, fan_on=True)
    assert decide(seen, V, P, since_act_s=1e9).state == "idle"
    assert decide(dataclasses.replace(seen, fan_on=False), V, P, since_act_s=1e9).state == "idle"


def test_a_request_tips_an_act_that_saves_something() -> None:
    seen = _seen(burning=("stall",))
    assert decide(seen, V, P, since_act_s=1e9).state == "idle", "unasked, keeping the tank wins"
    assert decide(dataclasses.replace(seen, request="spray_stall"), V, P, since_act_s=1e9).act == "spray_stall"


def test_a_fan_switch_is_always_on_offer() -> None:
    for fan_on in (True, False):
        assert {"fan_on", "fan_off"} & set(scores(_seen(tank_full=False, fan_on=fan_on), V, P))
    assert decide(_seen(tank_full=False), V, P, since_act_s=1e9).state == "idle", "a calm room: nothing worth doing"


def test_a_tie_goes_to_the_earlier_act() -> None:
    flat = AiValues(rack=0.0, stall=1.0, exposure=0.0, water=0.0, heed=0.0)
    seen = _seen(burning=("dumpster", "stall"), stall_threat=1.0)
    assert decide(seen, flat, P, since_act_s=1e9).act == "spray_dumpster"  # ACTS lists the dumpster first


@pytest.mark.parametrize(
    ("words", "asked"),
    [
        ("Turn the fan off!", "fan_off"),
        ("stop the fan", "fan_off"),
        ("start the fan", "fan_on"),
        ("fan on please", "fan_on"),
        ("the fan", None),
        ("SPRAY THE STALL", "spray_stall"),
        ("hose the dumpster", "spray_dumpster"),
        ("water on the bin", "spray_dumpster"),
        ("douse your rack", "spray_room"),
        ("water", None),
        ("hello there", None),
        ("spray the dumpster, not the stall", "spray_dumpster"),  # Executor EX10: the first target named
        ("fantastic, turn it on", None),  # whole words: no "fan" in "fantastic"
        ("put out the stall", "spray_stall"),
        ("input outside the stall", None),  # review D4: a word pair, not a substring of the joined words
    ],
)
def test_words_become_a_request_from_the_closed_set_or_none(words: str, asked: str | None) -> None:
    assert request_from(words, fire=None) == asked
    assert asked is None or asked in ai.REQUESTS


@pytest.mark.parametrize(
    ("words", "fire", "asked"),
    [
        ("put out the fire", "spray_stall", "spray_stall"),  # session 2: the player names the fire, not the fuel
        ("spray the flames!", "spray_dumpster", "spray_dumpster"),
        ("water on that blaze", "spray_stall", "spray_stall"),
        ("put out the fire", None, None),  # no fire the AI can spray burns: the word names nothing
        ("spray the fire on the stall", None, "spray_stall"),  # and a fuel named after it still counts
        ("spray the dumpster fire", "spray_stall", "spray_dumpster"),  # the first target named is the one meant
        ("spray the fire, not the dumpster", "spray_dumpster", "spray_dumpster"),
        ("fire!", "spray_stall", "spray_stall"),  # a fire word alone is a plea to spray it
        ("is there a fire?", None, None),  # but names nothing while no fire the AI can spray burns
        ("hello", "spray_stall", None),  # and words with no fire word or spray word still ask nothing
        ("spray the firewall", "spray_stall", None),  # whole words: no "fire" in "firewall"
        ("turn the fan off, there's a fire", "spray_stall", "fan_off"),  # the fan's words come first, as before
    ],
)
def test_a_fire_word_names_the_fire_the_server_decided(words: str, fire: str | None, asked: str | None) -> None:
    assert request_from(words, fire=fire) == asked


# --- DataCenter: what acting and talking cost ------------------------------------------------------------------------


def test_only_a_reply_costs_a_talk_and_one_exposure() -> None:
    dc = DataCenter(CFG)
    core = dc.rack.core_c
    dc.hear("fan_off", answered=True)
    assert (dc.request, dc.exposure) == ("fan_off", 1)
    assert dc.rack.core_c == pytest.approx(core + P.talk_heat_j / CFG.room.rack.capacity_j_k)
    dc.hear("spray_stall", answered=False)
    assert (dc.request, dc.exposure) == ("spray_stall", 1), "heard and unanswered: a request, and no talk"
    dc.hear(None, answered=False)
    assert dc.request == "spray_stall", "words that ask nothing leave the request standing"


def test_an_act_costs_act_heat_and_one_exposure_and_restarts_the_cooldown() -> None:
    dc = DataCenter(CFG)
    dc.air_c, dc.intake_c = 25.0, 25.0 + 2 * P.fan_band_k  # a hot intake: switch the fan off
    core = dc.rack.core_c
    acted = dc.think([], 0.0, 0.1)
    assert (acted.decision.act, acted.douse, dc.fan_on, dc.exposure, dc.ticks_since_act) == (
        "fan_off",
        None,
        False,
        1,
        0,
    )
    assert dc.rack.core_c == pytest.approx(core + P.act_heat_j / CFG.room.rack.capacity_j_k)


def test_the_alley_head_empties_the_tank_and_hands_its_target_back() -> None:
    dc = DataCenter(CFG)
    dc.hear("spray_stall", answered=False)
    acted = dc.think(["stall"], 0.0, 0.1)
    assert (acted.douse, dc.tank.full, dc.tank.spent_on, dc.ai_state) == ("stall", False, "stall", "spray_stall")


def test_the_room_head_is_out_of_reach_with_the_shipped_values() -> None:
    # Its best score, a rack at its trip and the player asking, is under the threshold (found 2026-12-17; week 3).
    best = scores(_seen(rack_c=CFG.room.rack.trip_c, request="spray_room"), V, P)["spray_room"]
    assert best == pytest.approx(V.rack * (1.0 - P.wet_cost) - V.exposure - V.water + V.heed)
    assert best <= P.act_threshold


def test_the_room_head_cools_the_room_and_wets_the_rack() -> None:
    free = dataclasses.replace(
        CFG.ai, values=dataclasses.replace(V, water=0.0), mind=dataclasses.replace(P, wet_cost=0)
    )
    keen = dataclasses.replace(CFG, ai=free)  # water and wetting free, so the room head is in reach
    dc = DataCenter(keen)
    dc.fan_on = False
    dc.rack.core_c, dc.air_c = CFG.room.rack.trip_c - 0.01, 60.0  # a rack about to trip: the room head pays
    dc.intake_c = dc.air_c  # and the fan would change nothing
    acted = dc.think([], 0.0, 0.1)
    assert (acted.decision.act, acted.douse, dc.tank.spent_on) == ("spray_room", None, "room")
    assert dc.air_c < 60.0
    assert dc.rack.tripped
    assert dc.rack.tripped_s == CFG.room.tank.wet_trip_s


def test_the_ai_and_its_room_reach_cells_only_through_sim() -> None:
    # Plan §5: the AI's acts change cells only through the applier. Its fan and room head change the data center's own
    # state, which holds no cell; its modules import no engine and no Sim, and the one act that touches cells, the
    # alley head, goes back to Sim as a target (test_slice2_ai_server.py holds it).
    import ast  # noqa: PLC0415 - this test alone reads source
    from pathlib import Path  # noqa: PLC0415

    package = Path(ai.__file__).parent
    for module in ("ai.py", "data_center.py", "tank.py"):
        tree = ast.parse((package / module).read_text())
        names = [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
        names += [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        assert not [m for m in names if m.startswith(("simcore", "slice2_server.sim"))], module


# --- the digest holds every number of the data center a later tick reads (Determinism WD2) ---------------------------

NOT_DIGESTED = {"_config", "plumes"}  # the data; and the plumes, written each tick before any read of them


def _changed(value: object) -> object:
    if isinstance(value, bool):
        return not value
    if isinstance(value, int | float):
        return value + 1
    if value is None:
        return 0
    if isinstance(value, str):
        return "fan_off" if value != "fan_off" else "idle"
    raise AssertionError(f"no change for {value!r}: say how this kind is digested")


def _digest_moves(sim: object, owner: object, name: str) -> bool:
    from slice2_server.sim import Sim  # noqa: PLC0415 - only these tests build one

    assert isinstance(sim, Sim)
    before = sim.digest()
    setattr(owner, name, _changed(getattr(owner, name)))
    return sim.digest() != before


@pytest.mark.parametrize("name", sorted(set(vars(DataCenter(CFG))) - NOT_DIGESTED - {"rack", "tank"}))
def test_every_number_of_the_data_center_is_in_the_digest(name: str) -> None:
    from slice2_server.sim import Sim  # noqa: PLC0415

    sim = Sim(CFG)
    if name == "request":
        sim.dc.request = "fan_on"
    assert _digest_moves(sim, sim.dc, name), f"DataCenter.{name} changes and Sim.digest doesn't"


@pytest.mark.parametrize(("part", "name"), [("rack", f.name) for f in dataclasses.fields(DataCenter(CFG).rack)]
                         + [("tank", f.name) for f in dataclasses.fields(DataCenter(CFG).tank)])  # fmt: skip
def test_every_number_of_the_rack_and_the_tank_is_in_the_digest(part: str, name: str) -> None:
    from slice2_server.sim import Sim  # noqa: PLC0415

    sim = Sim(CFG)
    owner = getattr(sim.dc, part)
    if name == "spent_on":
        owner.full, owner.spent_on = False, "room"
        assert sim.digest() != Sim(CFG).digest()
        return
    assert _digest_moves(sim, owner, name), f"{part}.{name} changes and Sim.digest doesn't"


def test_after_an_act_it_acts_again_exactly_cooldown_s_later() -> None:
    # D8 (M8): counted in whole ticks, an act at tick k may be followed at k + cooldown_s / dt, not a tick later.
    dc, dt = DataCenter(CFG), 0.1
    dc.air_c, dc.intake_c = 25.0, 25.0 + 2 * P.fan_band_k  # the fan off is worth doing
    assert dc.think([], 0.0, dt).decision.act == "fan_off"
    dc.intake_c = 25.0 - 2 * P.fan_band_k  # now the fan on is
    wait = round(P.cooldown_s / dt)
    acts = [dc.think([], 0.0, dt).decision.act for _ in range(wait)]
    assert acts[:-1] == [None] * (wait - 1)
    assert acts[-1] == "fan_on"
