"""What each voice is told: a typed snapshot of its speaker as the world stands when the line is asked for, and the
plain words made from it, so a voice is told only what its speaker's rules hold (lesson 46).

Session 5 (``docs/design/reviews/slice2_build/session5.md``) found three ways the vendor's voice was told something
untrue: a persona that said it was tired (it has no tiredness, and the model spoke of its "energy"), a flight always
"for the alley's mouth" (``npc.refuge`` may pick the far end), and answers built from its last change of state, which
can be minutes old. Here every fact comes from the simulation at the moment of asking, and each snapshot holds only
what its speaker's rules hold.

Server side, like ``voice``: it reads the simulation and never writes it, and nothing the simulation runs imports it.
"""

from __future__ import annotations

from dataclasses import dataclass

from slice2_server import npc
from slice2_server.sim import Sim


@dataclass(frozen=True)
class VendorNow:
    """The vendor as its rules hold it: what it is doing and what about, its water, the fires, the player's heat."""

    doing: npc.Doing
    charges: int  # small fires it can still put out
    burning: tuple[str, ...]
    player_core_c: float
    player_warn_c: float


@dataclass(frozen=True)
class AiNow:
    """The AI as its rules hold it: its state and its inputs (``ai.INPUTS``: the fan, the tank, the fires), and one
    count its data center keeps that its choice doesn't read: how often it has acted where it could be seen
    (``DataCenter.exposure``, plan §3.5), told because it is true of the AI and the persona is about being seen."""

    state: str
    fan_on: bool
    tank_full: bool
    burning: tuple[str, ...]
    exposure: int


def vendor_now(sim: Sim) -> VendorNow:
    return VendorNow(
        doing=sim.vendor_doing, charges=sim.charges, burning=_burning(sim), player_core_c=sim.heat.core_c,
        player_warn_c=sim.config.heat.warn_c,
    )  # fmt: skip


def ai_now(sim: Sim) -> AiNow:
    dc = sim.dc
    return AiNow(
        state=dc.ai_state, fan_on=dc.fan_on, tank_full=dc.tank.full, burning=_burning(sim), exposure=dc.exposure
    )


def _burning(sim: Sim) -> tuple[str, ...]:
    return tuple(sorted(name for name, fuel in sim.fire.fuels.items() if fuel.burning))


def _fires(burning: tuple[str, ...]) -> str:
    return "burning now: " + ", ".join(f"the {name}" for name in burning) if burning else "nothing is burning"


REFUGE_WORDS = {"mouth": "the alley's mouth", "end": "the far end of the alley"}  # one per ``npc.REFUGES``


def facts(now: VendorNow) -> str:
    """What the vendor's voice is told, in plain words, from ``now`` alone."""
    water = (
        "you have no water left" if now.charges < 1
        else "you have water for one small fire" if now.charges == 1
        else f"you have water for {now.charges} small fires"
    )  # fmt: skip
    parts = [_doing(now.doing), _fires(now.burning), water]
    if now.player_core_c >= now.player_warn_c:
        parts.append(f"the customer's cyberware is overheating, at {now.player_core_c:.0f} C")
    return "; ".join(parts)


def _doing(doing: npc.Doing) -> str:
    """The vendor's state in words; ``npc.Doing`` guarantees each state's target or refuge is there."""
    match doing.state:
        case "flee":
            return f"the fire's heat is on you and you are running for {REFUGE_WORDS[str(doing.refuge)]}"
        case "douse":
            return f"a fire has started on the {doing.target} near your stall and you go to put it out"
        case "doused":
            return f"you just put out the fire on the {doing.target}"
        case "warn":
            return f"the {doing.target} is burning and you can't put it out"
        case "comment":
            return "you are watching the customer"
        case "idle":
            return "you are at your stall"
    raise ValueError(f"no words for the vendor's state {doing.state!r}")  # a state config.NPC_STATES lacks


def ai_facts(now: AiNow) -> str:
    """What the AI's voice is told, in plain words, from ``now`` alone."""
    doing = {
        "idle": "you are watching the alley through your camera",
        "down": "your rack has tripped from the heat; you can't act until it cools",
        "fan_on": "you just switched on the fan that pulls the alley's air into your room",
        "fan_off": "you just switched off the fan, so the alley's hot air stays out of your room",
        "spray_room": "you just emptied your one water tank onto your own room, to save your rack",
        "spray_dumpster": "you just emptied your one water tank onto the burning dumpster in the alley",
        "spray_stall": "you just emptied your one water tank onto the vendor's burning stall",
    }[now.state]
    fan = "your fan is on" if now.fan_on else "your fan is off"
    tank = "your water tank is full" if now.tank_full else "your water tank is empty"
    seen = f"you have acted {now.exposure} times where people could notice"
    return "; ".join((doing, _fires(now.burning), fan, tank, seen))
