"""Whether the player's words reach the listener they were said to, decided by the server when they arrive (plan §3.4,
O199), and logged so replay never decides.

The player names the listener (``Say.to``): the vendor, or the AI through its camera's microphone. Each listener hears
within its own range of the player's chest: the vendor's chest within the vendor's ``hear_range_m`` (``npc.yaml``), the
camera within the AI's (``ai.yaml``). No one else hears them, and no rule picks a listener for the player. That is a
slice simplification, not Overdrive's design: there, speech reaches every listener in earshot as sound, and each decides
whether it was addressed (``npcs_and_sem.md`` §5.2, ``boundaries.md`` §4.4 B-13), which nothing in the design or in
Maxim decides yet (fix pass review, BF1; ``playtests.md``). Session 1 showed why: the rule this replaces gave the words
to whichever listener was nearer, and under the camera the vendor at its stall was nearer, so eight lines meant for the
AI reached the vendor (``playtests.md``, session 1; lesson 78).

The AI hears words as a request from its closed set (``ai.request_from``), "the fire" as the burning fuel it can spray
nearest its camera (``fire_meant``, after session 2), and whether it answers: not while its rack
is down, not while its voice is still generating an answer, and not within ``reply_gap_s`` of its last answer, so a
burst of words, or a held Enter with canned lines, is heard and costs one talk (the week 2 delta round's D3). Both go
into the logged ``ask``; ``DataCenter.hear`` charges only an answered one.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from slice2_server import ai
from slice2_server.intents import Ask, Say
from slice2_server.sim import CHEST_M, Sim


@dataclass(frozen=True)
class Heard:
    """What the server decided about words said to a listener: whether they reached it, and the AI's ask if they
    reached the AI."""

    heard: bool
    ask: Ask | None = None


def in_range(sim: Sim, to: str) -> bool:
    """Whether the player's chest is within the named listener's own range of it."""
    chest = (sim.body.x, sim.body.y, sim.body.feet_z + CHEST_M)
    if to == "ai":
        m = sim.config.ai.mind
        return math.dist(chest, (m.camera_x, m.camera_y, m.camera_z)) <= m.hear_range_m
    if to == "vendor":
        v = sim.vendor
        return math.dist(chest, (v.x, v.y, v.feet_z + CHEST_M)) <= sim.config.npc.vendor.hear_range_m
    raise ValueError(f"no listener called {to!r}")  # a programming error: a say's listener is parsed first


def hear(sim: Sim, said: Say, *, voice_busy: bool, last_answer_tick: int | None) -> Heard:
    """Whether ``said`` reached its listener and, for the AI, its ``ask``. ``last_answer_tick`` is the tick of the
    AI's last answered ask, which the caller keeps (the server, or the fixture builder, alike)."""
    if not in_range(sim, said.to):
        return Heard(False)
    if said.to == "vendor":
        return Heard(True)
    gap = round(sim.config.ai.mind.reply_gap_s / sim.tick_s)
    rested = last_answer_tick is None or sim.tick - last_answer_tick >= gap
    act = ai.request_from(said.text, fire=fire_meant(sim))
    return Heard(True, Ask(act, answered=rested and not voice_busy and not sim.dc.rack.tripped))


def fire_meant(sim: Sim) -> str | None:
    """The spray "the fire" means to the AI: of the fuels it can spray (``ai.FUELS``), the burning one nearest its
    camera, centroid to lens, or None when neither burns. Ties go to ``ai.FUELS``'s order. The server decides it with
    the request, and the log keeps the request, so replay never asks the world again."""
    m = sim.config.ai.mind
    lens = (m.camera_x, m.camera_y, m.camera_z)
    burning = [name for name in ai.FUELS if sim.fire.fuels[name].burning]
    if not burning:
        return None
    return ai.SPRAY_TARGETS[min(burning, key=lambda name: math.dist(lens, sim.fire.fuels[name].centroid))]


def record(said: dict[str, object], heard: Heard) -> list[dict[str, object]]:
    """The log's records for a client's say: the say with whether it was heard, and the AI's ask beside it."""
    out: list[dict[str, object]] = [{**said, "heard": heard.heard}]
    if heard.ask is not None:
        out.append({"type": "ask", "act": heard.ask.act, "answered": heard.ask.answered})
    return out
