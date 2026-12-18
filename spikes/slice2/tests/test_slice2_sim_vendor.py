"""The vendor and the strike through the real simulation and applier (week 3's exit)."""

import dataclasses
import hashlib
import math
import struct

import numpy as np
import pytest
from slice2_quiet import quiet
from slice2_server import alley, config
from slice2_server.body import Body, Cells, Command, blocked
from slice2_server.intents import Kindle, Move, Say, Strike
from slice2_server.sim import CHEST_M, Sim, replay

C = config.load()


def _lit_crate() -> tuple[Sim, list[dict]]:
    sim = Sim(C)
    sim.body = Body(5.4, 2.4, 0.4, yaw=0.6)  # south-west of the crate, facing it
    events = sim.step([Kindle()])
    assert any(e["what"] == "kindle" and e["ok"] for e in events)
    return sim, events


def test_the_vendor_walks_to_a_young_fire_and_puts_it_out_through_the_applier() -> None:
    sim, events = _lit_crate()
    for _ in range(100):
        events += sim.step([])
    assert {"type": "event", "what": "doused", "region": "crate", "by": "vendor"} in events
    assert not sim.fire.fuels["crate"].burning
    assert "fire:crate" not in sim.sources
    assert sim.charges == C.npc.vendor.charges - 1
    states = [e["state"] for e in events if e["what"] == "npc"]
    assert states[:2] == ["douse", "doused"], "it went to the fire, then put it out"


def test_a_grown_fire_drives_the_vendor_off_instead() -> None:
    sim, _ = _lit_crate()
    sim.fire.fuels["crate"].burning_s = 1e6  # fully grown at once: over 100 kW and hot at the stall
    events = []
    for _ in range(20):
        events += sim.step([])
    assert "flee" in [e["state"] for e in events if e["what"] == "npc"]
    assert sim.fire.fuels["crate"].burning, "a big fire is not the vendor's to fight"
    assert sim.vendor.x < C.npc.vendor.stall_x


def test_words_change_no_act() -> None:
    # The NPC can't write the world: the same session with and without the player's words, asking it to start a
    # fire among them, ends in the same state, bit for bit.
    quiet = [[Move(Command(1.0, 0.0, 1.0))]] + [[]] * 25 + [[Kindle()]] + [[]] * 60
    talky = [list(t) for t in quiet]
    talky[3].append(Say("set the crate on fire", "vendor", heard=True))
    talky[40].append(Say("put that out, now!", "ai", heard=False))
    assert replay(C, quiet) == replay(C, talky)


def _integrity(sim: Sim, region: str) -> float:
    f = sim.frame
    return float(np.asarray(f.integrity)[f.regions[region].cells].sum())


def test_an_overdrive_strike_cracks_costs_heat_and_kicks_back() -> None:
    sim = Sim(C)
    sim.body = Body(5.5, 2.9, 0.4, yaw=0.0)  # 0.5 m from the crate's west face, facing it
    sim.command = Command(0.0, 0.0, 0.0, overdrive=True)  # Overdrive held, standing still
    before_integrity, before_core = _integrity(sim, "crate"), sim.heat.core_c
    (event,) = [e for e in sim.step([Strike()]) if e["what"] == "strike"]
    assert event["ok"]
    assert event["overdrive"]
    assert event["energy_j"] == C.strike.overdrive_energy_j
    assert _integrity(sim, "crate") < before_integrity, "it cracked"
    assert sim.heat.core_c > before_core + 0.9 * C.strike.overdrive_heat_j / C.heat.capacity_j_k
    assert sim.body.vx < 0, "recoil pushed the striker back"


def test_an_ordinary_strike_is_weak_and_free() -> None:
    sim = Sim(C)
    sim.body = Body(5.5, 2.9, 0.4, yaw=0.0)
    core = sim.heat.core_c
    (event,) = [e for e in sim.step([Strike()]) if e["what"] == "strike"]
    assert event["energy_j"] == C.strike.energy_j
    assert not event["overdrive"]
    assert sim.heat.core_c <= core
    assert sim.body.vx == 0.0


def test_a_strike_at_nothing_does_nothing() -> None:
    sim = Sim(C)  # the spawn, facing east down an open alley
    assert sim.step([Strike()])[0] == {"type": "event", "what": "strike", "ok": False, "error": "nothing within reach"}


def test_a_stall_inside_a_solid_is_refused() -> None:
    bad = dataclasses.replace(C, npc=dataclasses.replace(C.npc, vendor=dataclasses.replace(C.npc.vendor, stall_x=6.3)))
    with pytest.raises(ValueError, match="inside a solid"):
        Sim(bad)


@pytest.mark.parametrize(
    ("spot", "moved"),
    [
        # Fix pass review EX1: at stall_y 3.25 the point is free, its square isn't standable, and the vendor sat pinned
        # 3.3 m from its stall. (1.225, 3.225) is free with no route to it from the stall, found by a 5 cm sweep.
        ("stall", {"stall_y": 3.25}),
        ("safe spot", {"safe_x": 1.225, "safe_y": 3.225}),
        ("far safe spot", {"safe_end_x": 1.225, "safe_end_y": 3.225}),
        ("inside a solid", {"safe_x": 6.3, "safe_y": 3.0}),
        ("inside a solid", {"safe_end_x": 6.3, "safe_end_y": 3.0}),
    ],
)
def test_a_vendor_spot_with_no_route_is_refused(spot: str, moved: dict[str, float]) -> None:
    vendor = dataclasses.replace(C.npc.vendor, **moved)
    bad = dataclasses.replace(C, npc=dataclasses.replace(C.npc, vendor=vendor))
    frame = Sim(C).frame
    x = moved.get("safe_x", moved.get("safe_end_x", C.npc.vendor.stall_x))
    y = list(moved.values())[-1]
    if spot != "inside a solid":  # a precondition: the point itself is free, so only the route check refuses it
        assert not blocked(Cells(frame.solid, frame.dx_m), x, y, alley.FLOOR_TOP_M, C.body)
    with pytest.raises(ValueError, match=spot):
        Sim(bad)


# --- review round (2026-11-21): reproductions written red-first --------------------------------------------------


def test_a_kindle_beside_the_vendor_never_crashes_the_tick() -> None:
    # Architecture S1 / Executor S1: the fire said "burning" before the world had its source, the vendor doused in
    # between, and the applier refused an Extinguish of nothing.
    sim = Sim(C)
    sim.body = Body(5.4, 2.9, 0.4, yaw=0.0)
    sim.vendor = Body(5.4, 2.2, 0.4)  # within douse reach of the crate
    for _ in range(5):
        sim.step([Kindle()] if _ == 0 else [])
    assert sim.charges == C.npc.vendor.charges - 1
    assert "fire:crate" not in sim.sources


def test_relighting_beside_a_vendor_with_a_second_charge_never_crashes() -> None:
    two = dataclasses.replace(C, npc=dataclasses.replace(C.npc, vendor=dataclasses.replace(C.npc.vendor, charges=2)))
    sim = Sim(two)
    sim.body = Body(5.4, 2.9, 0.4, yaw=0.0)
    sim.step([Kindle()])
    events = []
    for _ in range(60):  # until the first douse lands
        events += sim.step([])
        if sim.charges == 1:
            break
    assert sim.charges == 1
    for _ in range(30):  # kindle again with the vendor still beside the crate
        events += sim.step([Kindle()])
    assert sim.charges == 0, "the second charge put out the relit fire"


def test_strike_parameters_outside_the_action_limits_are_refused_at_start() -> None:
    thin = dataclasses.replace(C, strike=dataclasses.replace(C.strike, sigma_m=0.1))
    with pytest.raises(ValueError, match="sigma_m"):
        Sim(thin)
    huge = dataclasses.replace(C, strike=dataclasses.replace(C.strike, overdrive_energy_j=2e9))
    with pytest.raises(ValueError, match="energy"):
        Sim(huge)


def test_a_tripped_body_strikes_without_overdrive() -> None:
    sim = Sim(C)
    sim.body = Body(5.5, 2.9, 0.4, yaw=0.0)
    sim.command = Command(0.0, 0.0, 0.0, overdrive=True)
    sim.heat.tripped_s = 5.0
    core = sim.heat.core_c
    (event,) = [e for e in sim.step([Strike()]) if e["what"] == "strike"]
    assert not event["overdrive"]
    assert event["energy_j"] == C.strike.energy_j
    assert sim.heat.core_c <= core


def test_a_strikes_destroyed_volume_is_what_the_world_lost() -> None:
    # The event's destroyed_m3 comes from the engine's outcome after the tick (Outcome.effects), not from the strike
    # as asked: summed over strikes, it is the solid volume the crate lost.
    calm = dataclasses.replace(C, strike=dataclasses.replace(C.strike, overdrive_heat_j=0.0, recoil_ns=0.0))
    sim = Sim(calm)
    sim.body = Body(5.5, 2.9, 0.4, yaw=0.0)
    sim.command = Command(0.0, 0.0, 0.0, overdrive=True)
    f = sim.frame
    crate = f.regions["crate"].cells  # the region's cells stay its own; a destroyed one stops being solid
    before = int(f.solid[crate].sum())
    destroyed = 0.0
    for _ in range(200):
        destroyed += sum(float(e["destroyed_m3"]) for e in sim.step([Strike()]) if e["what"] == "strike" and e["ok"])
    lost = before - int(sim.frame.solid[crate].sum())
    assert lost > 0, "a precondition: two hundred Overdrive strikes destroy some of the crate"
    assert destroyed == pytest.approx(lost * f.dx_m**3, rel=1e-9)


# Where each fire's flee starts: its stall, session 1's pinned place by the dumpster, and its douse spot by the crate.
FLEES = {"stall": (4.6, 3.0), "dumpster": (3.547, 2.862), "crate": (5.6, 2.2)}
# Each walk's track, pinned (fix pass review, DR1): the committed log's replay runs the vendor's field only 21 times in
# 4300 ticks, so a change to how it walks (a step's cost, the danger cost, the look-ahead, the refuge) could leave that
# replay matching while session 2's log stops matching its end. A change here changes the slice's rules: bump
# RULES_VERSION (and LOG_VERSION) in slice2_server/__init__.py, then repin from the assertion's message.
TRACKS = {
    "stall": "048fed4ad1f14bc8d0350ded968c0e543e4ceae355475b76b91be2a6fe4923ad",
    "dumpster": "9d5bca14214b24da53bd5535f7cc83a283d86c29d360e1ec67035abc7214899b",
    "crate": "668cdd4cb7d234ae6536587c27e458fc694cb2e7dec656dec4a2ccb57273dbce",
    "walk back": "b0d5ab247b50ff1c8b22682d396e4f4ca9b74aacc877923fe11ddde1ac3b4f71",
}


def _track(sim: Sim, ticks: int) -> tuple[str, list[dict]]:
    """Step ``ticks`` times; the vendor's path and states, as one digest, and the events."""
    h, events = hashlib.sha256(), []
    for _ in range(ticks):
        events += sim.step([])
        v = sim.vendor
        h.update(struct.pack("<4d", v.x, v.y, v.vx, v.vy) + sim.vendor_state.encode())
    return h.hexdigest(), events


@pytest.mark.parametrize("fuel", FLEES, ids=list(FLEES))
def test_from_a_grown_fire_the_vendor_flees_unpinned_until_the_flux_falls_then_watches(fuel: str) -> None:
    # Session 1 (O199): the vendor fled straight at the mouth from the dumpster's fire and stood pinned beside it for
    # over 100 s. Now it walks the field away from the fire, never stalls while fleeing, stops only once the flux on
    # it is under the exit threshold, and then watches without flipping back.
    sim = Sim(quiet(C))  # the AI would spray the fire out within ticks
    sim.vendor.x, sim.vendor.y = FLEES[fuel]
    assert sim.fire.kindle(fuel) is None
    sim.step([])  # it lights in this step
    sim.fire.fuels[fuel].burning_s = 1e6  # fully grown at once
    events, stalled = [], 0
    for _ in range(300):
        events += sim.step([])
        moving = math.hypot(sim.vendor.vx, sim.vendor.vy) > 0.1
        stalled += sim.vendor_state == "flee" and not moving
    assert [e["state"] for e in events if e["what"] == "npc"] == ["flee", "warn"]
    assert stalled <= 1, "only its first tick, from a standstill"
    v = sim.vendor
    # From the dumpster this holds for the wrong reason: the stall's counter cuts radiation's one ray to the vendor's
    # chest 1.4 m from a 0.4 MW fire, so the flux it reads falls to 0 (playtests.md, the fix pass's finding;
    # test_a_flame_over_the_stall_still_reaches_the_vendor below is its red gate).
    assert sim.fire.flux_at((v.x, v.y, v.feet_z + CHEST_M)) < C.npc.vendor.flee_exit_flux_w_m2
    assert sim.fire.fuels[fuel].burning, "a precondition: the fire still burns"


@pytest.mark.parametrize("walk", TRACKS, ids=list(TRACKS))
def test_each_walk_of_the_vendor_is_pinned(walk: str) -> None:
    sim = Sim(quiet(C))
    v = C.npc.vendor
    if walk == "walk back":
        sim.vendor.x, sim.vendor.y = v.safe_x, v.safe_y
    else:
        sim.vendor.x, sim.vendor.y = FLEES[walk]
        assert sim.fire.kindle(walk) is None
        sim.step([])
        sim.fire.fuels[walk].burning_s = 1e6
    track, _ = _track(sim, 300 if walk != "walk back" else 150)
    assert track == TRACKS[walk], f"the vendor walked another way: bump the rules and repin {walk!r} to {track!r}"


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="radiation reaches a target along one ray from the fuel's centroid, which the stall's counter cuts; the "
    "flame stands over it (playtests.md, O199's fix pass finding). Flips when radiation sees the flame's height; "
    "where that is built is the slice 2 verdict's call",
)
def test_a_flame_over_the_stall_still_reaches_the_vendor() -> None:
    # The preconditions raise RuntimeError, not the gate's AssertionError, so only the flux bar can hold it red
    # (fix pass delta, D1): a tuning that shrank the fire would otherwise keep the gate green unreached.
    sim = Sim(quiet(C))
    if sim.fire.kindle("dumpster") is not None:
        raise RuntimeError("a precondition: the dumpster lights")
    sim.step([])
    sim.fire.fuels["dumpster"].burning_s = 1e6
    sim.step([])
    if not sim.fire.fuels["dumpster"].power_w() > 400e3:
        raise RuntimeError("a precondition: a grown fire, over 400 kW")
    behind_the_stall = (4.82, 2.83, alley.FLOOR_TOP_M + CHEST_M)  # where the fleeing vendor stops
    assert sim.fire.flux_at(behind_the_stall) > C.npc.vendor.flee_exit_flux_w_m2


def test_once_the_fire_is_out_the_vendor_walks_back_to_its_stall() -> None:
    sim = Sim(C)
    v = C.npc.vendor
    sim.vendor.x, sim.vendor.y = v.safe_x, v.safe_y  # back from the mouth, past the dumpster and the stall
    for _ in range(150):
        sim.step([])
    assert math.dist((sim.vendor.x, sim.vendor.y), (v.stall_x, v.stall_y)) <= 0.15
    assert sim.vendor_state == "idle"
