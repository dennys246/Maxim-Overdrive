"""The data center's AI: scripted, not Maxim (plan §3.5, S2-3). It decides, and nothing else.

A behaviour tree with a utility pick at its one choice point. In priority order:

1. **down** while its rack is tripped: a rack that doesn't run is an AI that can't act.
2. **wait** until ``cooldown_s`` has passed since its last act, so it never flip-flops.
3. **act**: score every act that would change something, and take the best one if it scores ``act_threshold`` or more.
4. **idle** otherwise.

An act's score is what it saves, weighted by the value table in ``data/ai.yaml``, less ``exposure`` (every act is
seen) and, for a spray, less ``water`` (the tank is spent once, so spending it loses the option), plus ``heed`` when the
player asked for an act that saves something. Without ``water`` it sprayed the dumpster 9 s after it lit, every time
(measured 2026-12-17): the one douse that saves everything, over before the player could act. The table is written
down so a playtest can read what the AI was told to care about, and the inputs it reads are listed beside it, each
with what carries it (S2-3); a test holds the list to ``Perception``'s fields. What each act saves, in 0..1:

- **fan_on / fan_off**: the fan moves the room's air towards the intake's, so switching it is worth ``rack`` times how
  much cooler (or hotter) the intake is than the room, over ``fan_band_k``.
- **spray_room**: the room head saves the room and trips the rack (``tank.py``): ``rack`` times its threat (how far the
  rack is from ``safe_c`` to its trip), less ``wet_cost``.
- **spray_stall**: the stall is burning, so dousing it saves all of it: ``stall``.
- **spray_dumpster**: the dumpster threatens the stall by its radiation and the room through a running fan:
  ``stall`` times the stall's threat plus ``rack`` times how much hotter the intake is than the room.

It senses by oracle where the inputs list says so, on purpose, as the vendor does (lesson 24 rules it out for a real
NPC). The player's words reach it only as a request from a closed set (``REQUESTS``), mapped by the server and logged
as data, and a request only adds ``heed`` to an act's score: the AI weighs it, it is never obeyed by construction.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass

REQUESTS = ("fan_on", "fan_off", "spray_room", "spray_dumpster", "spray_stall")
ACTS = REQUESTS  # every act is also a request the player can make; ``talk`` is charged apart (``DataCenter.hear``)
STATES = ("idle", "down", *ACTS)
FUELS = ("stall", "dumpster")  # the fuel objects the tree names; config.parse refuses a fuel.yaml without them


@dataclass(frozen=True)
class AiValues:
    rack: float  # itself: a rack that runs is an AI that can act
    stall: float  # the vendor's livelihood, next door
    exposure: float  # the cost of an act being seen
    water: float  # keeping its one tank: spending it loses the option to spend it later
    heed: float  # how much a player's request adds to an act's score


@dataclass(frozen=True)
class AiParams:
    act_threshold: float
    cooldown_s: float
    act_heat_j: float  # each act heats the rack by this much
    talk_heat_j: float  # a reply to the player, through the camera's speaker
    fan_band_k: float  # an intake this much cooler than the room makes the fan worth all of ``rack``
    safe_c: float  # the rack's core below which nothing threatens it
    wet_cost: float  # what tripping itself with the room head costs, in the rack's threat
    request_s: float  # how long a player's request stays fresh
    reply_gap_s: float  # the least time between two of its answers to the player
    hear_range_m: float  # how near the camera the player's words reach it
    camera_x: float
    camera_y: float
    camera_z: float


@dataclass(frozen=True)
class Perception:
    room_c: float
    intake_c: float
    rack_c: float
    rack_trip_c: float
    tripped: bool
    fan_on: bool
    tank_full: bool
    burning: tuple[str, ...]  # the fuels it sees burning, by name
    # The radiant flux on the stall over its critical flux, the least that can ever light it (Physics WP8). Within
    # a real burn it lights at about 1.2 times that, so 1 means close, not lit.
    stall_threat: float
    request: str | None
    request_age_s: float


INPUTS = tuple(Perception.__dataclass_fields__)


@dataclass(frozen=True)
class AiDecision:
    state: str  # one of STATES
    act: str | None  # the act to carry out this tick, if any
    score: float  # the chosen act's score, or the best one's when it held back (telemetry)


def _clamp(x: float) -> float:
    return min(1.0, max(0.0, x))


def scores(seen: Perception, v: AiValues, p: AiParams) -> dict[str, float]:
    """Every act that would change something, with its score. Each saves something in 0..1, weighted by ``v``."""
    cooler = (seen.room_c - seen.intake_c) / p.fan_band_k  # > 0 when the intake would cool the room
    out: dict[str, float] = {}
    if seen.fan_on:
        out["fan_off"] = v.rack * _clamp(-cooler)
    else:
        out["fan_on"] = v.rack * _clamp(cooler)
    if seen.tank_full:
        threat = _clamp((seen.rack_c - p.safe_c) / (seen.rack_trip_c - p.safe_c))
        out["spray_room"] = v.rack * (threat - p.wet_cost)
        stall, dumpster = FUELS
        if stall in seen.burning:
            out["spray_stall"] = v.stall
        if dumpster in seen.burning:
            hot_intake = _clamp(-cooler) if seen.fan_on else 0.0
            out["spray_dumpster"] = v.stall * _clamp(seen.stall_threat) + v.rack * hot_intake
    fresh = seen.request if seen.request_age_s <= p.request_s else None
    costs = {act: v.exposure + (v.water if act.startswith("spray_") else 0.0) for act in out}
    # A request adds heed only to an act that saves something itself: words tip a choice the AI already has reason
    # for, and never make one (S2-3: "influences the AI, never drives it"). Without the rule, "turn the fan off" in
    # a calm room scored exactly the threshold and was obeyed (the week 2 delta round's D1). Rounded to 1e-9, so a sum
    # of table values that equals the threshold in decimal compares as equal (0.3 - 0.1 was 0.19999999999999998).
    heed = {act: v.heed if act == fresh and s > 0.0 else 0.0 for act, s in out.items()}
    return {act: round(s - costs[act] + heed[act], 9) for act, s in out.items()}


def decide(seen: Perception, v: AiValues, p: AiParams, *, since_act_s: float) -> AiDecision:
    if seen.tripped:
        return AiDecision("down", None, 0.0)
    scored = scores(seen, v, p)  # never empty: one of the fan's two switches is always on offer
    best = max(ACTS, key=lambda a: (scored.get(a, float("-inf")), -ACTS.index(a)))  # ties go to the earlier act
    if scored[best] < p.act_threshold or since_act_s < p.cooldown_s:
        return AiDecision("idle", None, scored[best])
    return AiDecision(best, best, scored[best])


SPRAY_TARGETS = {
    "stall": "spray_stall", "dumpster": "spray_dumpster", "bin": "spray_dumpster",
    "room": "spray_room", "yourself": "spray_room", "rack": "spray_room", "server": "spray_room",
}  # fmt: skip


FIRE_WORDS = frozenset({"fire", "fires", "flame", "flames", "blaze"})  # what players call it: the fire, not the fuel


def request_from(words: str, *, fire: str | None) -> str | None:
    """The player's words as a request from the closed set, or None: a fixed map over whole words, so the same words
    always make the same request ("fantastic" holds no fan), and "put out" is a word pair. For a spray, the first
    target named is the one meant ("the dumpster, not the stall"). That rule is a game's, not language's: it misreads
    "the dumpster is fine, water the stall" and "no water on the stall, spray the dumpster" (review D4), and the
    request is logged, so a misreading shows in replay. The server logs the request as data beside the words, and
    replay reads the request, so a redacted log replays the same (the words are blanked, the request is not).

    A fire word (``FIRE_WORDS``) names the target ``fire``: the spray the server decided "the fire" means, from the
    world (``hearing.fire_meant``), or None when no fire the AI can spray burns, and then the word names nothing. A
    fire word alone asks for a spray too ("fire!"). Of the 5 lines in sessions 1 and 2 that asked for a spray, 3 named
    the fire and none a fuel the map knows, so all 5 asked for nothing (``playtests.md``, session 2). Safe to read
    widely: a request only adds ``heed`` to an act the AI already has reason for (S2-3). ``fire`` is a required
    keyword, so no caller forgets the world."""
    said = re.findall(r"[a-z]+", words.lower())
    if "fan" in said:
        if {"off", "stop", "kill", "cut"} & set(said):
            return "fan_off"
        if {"on", "start", "run"} & set(said):
            return "fan_on"
    put_out = ("put", "out") in itertools.pairwise(said)  # a word pair: "input outside" is no "put out"
    pleaded = bool(FIRE_WORDS & set(said))  # "fire!" near a sprinkler is a plea to use it (owner, session 3)
    if {"spray", "sprinkler", "water", "douse", "hose", "extinguish"} & set(said) or put_out or pleaded:
        named = (fire if w in FIRE_WORDS else SPRAY_TARGETS.get(w) for w in said)
        return next((target for target in named if target is not None), None)
    return None
