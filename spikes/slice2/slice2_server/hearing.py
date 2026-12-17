"""Who hears the player's words, decided by the server when they arrive (plan §3.4), and logged so replay never decides.

The words reach the vendor, or the AI through its camera's microphone: the AI when the player's chest is within
``hear_range_m`` of the camera and nearer the camera than the vendor's chest, the vendor otherwise. The camera's range
covers the vendor's stall, so "in range" alone gave the vendor's talk to the AI (week 2's review, round 1, A1).

The AI hears words as a request from its closed set (``ai.request_from``), and whether it answers: not while its rack
is down, and at most one answer at a time (the server knows when its voice is still busy), so a burst of words is
heard and costs nothing. Both go into the logged ``ask``; ``DataCenter.hear`` charges only an answered one.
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


def hear(sim: Sim, said: str, *, voice_free: bool) -> Ask | None:
    """The AI's ``ask`` for words just said, or None when they are the vendor's to hear."""
    if not ai_hears(sim):
        return None
    return Ask(request_from(said), answered=voice_free and not sim.dc.rack.tripped)


def record(ask: Ask) -> dict[str, object]:
    """The ask as the log holds it, beside the say it came from."""
    return {"type": "ask", "act": ask.act, "answered": ask.answered}
