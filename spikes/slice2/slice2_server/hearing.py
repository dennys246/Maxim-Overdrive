"""Who hears the player's words, decided by the server when they arrive (plan §3.4), and logged so replay never decides.

The words reach the vendor, or the AI through its camera's microphone: the AI when the player's chest is within
``hear_range_m`` of the camera and nearer the camera than the vendor's chest, the vendor otherwise. The camera's range
covers the vendor's stall, so "in range" alone gave the vendor's talk to the AI (week 2's review, round 1, A1).

The AI hears words as a request from its closed set (``ai.request_from``), and whether it answers: not while its rack
is down, not while its voice is still generating an answer, and not within ``reply_gap_s`` of its last answer, so a
burst of words, or a held Enter with canned lines, is heard and costs one talk (the week 2 delta round's D3). Both go
into the logged ``ask``; ``DataCenter.hear`` charges only an answered one.
"""

from __future__ import annotations

import math

from slice2_server.ai import request_from
from slice2_server.intents import Ask
from slice2_server.sim import CHEST_M, Sim


def ai_hears(sim: Sim) -> bool:
    m = sim.config.ai.mind
    chest = (sim.body.x, sim.body.y, sim.body.feet_z + CHEST_M)
    to_camera = math.dist(chest, (m.camera_x, m.camera_y, m.camera_z))
    to_vendor = math.dist(chest, (sim.vendor.x, sim.vendor.y, sim.vendor.feet_z + CHEST_M))
    return to_camera <= m.hear_range_m and to_camera < to_vendor


def hear(sim: Sim, said: str, *, voice_busy: bool, last_answer_tick: int | None) -> Ask | None:
    """The AI's ``ask`` for words just said, or None when they are the vendor's to hear. ``last_answer_tick`` is the
    tick of its last answered ask, which the caller keeps (the server, or the fixture builder, alike)."""
    if not ai_hears(sim):
        return None
    gap = round(sim.config.ai.mind.reply_gap_s / sim.tick_s)
    rested = last_answer_tick is None or sim.tick - last_answer_tick >= gap
    return Ask(request_from(said), answered=rested and not voice_busy and not sim.dc.rack.tripped)


def record(ask: Ask) -> dict[str, object]:
    """The ask as the log holds it, beside the say it came from."""
    return {"type": "ask", "act": ask.act, "answered": ask.answered}
