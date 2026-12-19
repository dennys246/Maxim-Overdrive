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

from slice2_server.sim import Sim


@dataclass(frozen=True)
class VendorNow:
    """The vendor as its rules hold it: its state and what the state is about, its water, the fires, the player."""

    state: str
    target: str | None  # the fire it douses or warns about
    refuge: str | None  # while fleeing: "mouth" or "end" (``npc.REFUGES``)
    charges: int  # small fires it can still put out
    burning: tuple[str, ...]
    player_core_c: float
    player_warn_c: float


@dataclass(frozen=True)
class AiNow:
    """The AI as its rules hold it: its state, its fan, its tank, the fires, and how often it has been seen to act."""

    state: str
    fan_on: bool
    tank_full: bool
    burning: tuple[str, ...]
    exposure: int


def vendor_now(sim: Sim) -> VendorNow:
    return VendorNow(
        sim.vendor_state, sim.vendor_target, sim.vendor_refuge, sim.charges, _burning(sim), sim.heat.core_c,
        sim.config.heat.warn_c,
    )  # fmt: skip


def ai_now(sim: Sim) -> AiNow:
    dc = sim.dc
    return AiNow(dc.ai_state, dc.fan_on, dc.tank.full, _burning(sim), dc.exposure)


def _burning(sim: Sim) -> tuple[str, ...]:
    return tuple(sorted(name for name, fuel in sim.fire.fuels.items() if fuel.burning))


def _fires(burning: tuple[str, ...]) -> str:
    return "burning now: " + ", ".join(f"the {name}" for name in burning) if burning else "nothing is burning"


_REFUGE_WORDS = {"mouth": "the alley's mouth", "end": "the far end of the alley"}


def facts(now: VendorNow) -> str:
    """What the vendor's voice is told, in plain words, from ``now`` alone."""
    doing = {
        "flee": f"the fire's heat is on you and you are running for {_REFUGE_WORDS.get(now.refuge or '', 'safety')}",
        "douse": f"a fire has started on the {now.target} near your stall and you go to put it out",
        "doused": f"you just put out the fire on the {now.target}",
        "warn": f"the {now.target} is burning and you can't put it out",
        "comment": "you are watching the customer",
        "idle": "you are at your stall",
    }[now.state]
    water = (
        "you have water for one small fire"
        if now.charges == 1
        else (f"you have water for {now.charges} small fires" if now.charges > 1 else "you have no water left")
    )
    parts = [doing, _fires(now.burning), water]
    if now.player_core_c >= now.player_warn_c:
        parts.append(f"the customer's cyberware is overheating, at {now.player_core_c:.0f} C")
    return "; ".join(parts)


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
