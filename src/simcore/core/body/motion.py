"""The motion step, `sem_stimuli.md` §4.1's step 2 (`tile_and_client.md` §2.3; `bodies.md` §5.2): every body moves,
in ``actor_id`` order, then every resting item and every body rests, then the pilots whose covered ticks are over
end.

A held direction steps every tick, sliding along what blocks it; a path steps toward its next waypoint, landing on it
exactly when the remainder is at most one step, and replans once when its step is blocked or off a ledge.
``facing`` follows the step actually taken and is kept when the body doesn't move; gaze, held relative to it, turns
with it (§3.3). A body stands on the highest support under its disc after every step and when the world moves (O237
R1).
"""

from __future__ import annotations

import math

from simcore.core.body.paths import cylinder
from simcore.core.body.stage2 import replan
from simcore.core.body.store import ARRIVED, FACING_SCALE, HELD, IDLE, PATH, Body
from simcore.core.body.world import BodyTick, Event
from simcore.core.walk import Cylinder, rest_z, slide, step_of, support_z, walkable
from simcore.core.world import HeatSource


def step(t: BodyTick, sources: dict[str, HeatSource]) -> None:
    """Step 2 of the tick, after its records applied: the bodies move, items and bodies rest, expired pilots end."""
    for actor_id in sorted(t.bodies.rows):
        body = t.bodies.rows[actor_id]
        if body.motion == HELD:
            _hold(t, body)
        elif body.motion == PATH:
            _follow(t, body)
    _rest(t)
    for pilot in t.pilots.expired(t.tick, sources):
        t.events.append(Event("pilot_ended", pilot.actor_id, (pilot.actor_id, pilot.seq)))


def _size(t: BodyTick, body: Body) -> tuple[Cylinder, int]:
    posture = t.content.posture(body)
    return cylinder(t.content.archetype(body.archetype), posture), posture.step_mm


def _moved(t: BodyTick, body: Body, to: tuple[int, int, int], c: Cylinder, **changes: object) -> Body:
    (x, y, z), (dx, dy) = to, (to[0] - body.pos_mm[0], to[1] - body.pos_mm[1])
    facing = step_of(dx, dy, FACING_SCALE) if (dx, dy) != (0, 0) else body.facing
    return t.bodies.set(body, pos_mm=(x, y, support_z(t.solids(), x, y, z, c.radius)), facing=facing, **changes)


def _hold(t: BodyTick, body: Body) -> None:
    c, stride = _size(t, body)
    if body.held_dir is None:  # stage 2's move sets HELD only with a direction: a programming error
        raise ValueError(f"actor {body.actor_id} holds no direction")
    to = slide(t.solids(), body.pos_mm, step_of(*body.held_dir, stride), c)
    if to != body.pos_mm:
        _moved(t, body, to, c)


def _follow(t: BodyTick, body: Body) -> None:
    c, stride = _size(t, body)
    (wx, wy), (x, y, z) = body.waypoints[0], body.pos_mm
    dx, dy = wx - x, wy - y
    lands = math.isqrt(dx * dx + dy * dy) <= stride
    if lands:
        to = (wx, wy, z)
    else:
        sx, sy = step_of(dx, dy, stride)
        to = (x + sx, y + sy, z)
    if to != body.pos_mm and not walkable(t.solids(), to, c):  # a path never steps off a ledge (delta 2 Physics S2)
        replan(t, body, blocked=True)
        return
    rest = body.waypoints[1:] if lands else body.waypoints
    if rest:
        _moved(t, body, to, c, waypoints=rest)
        return
    _moved(t, body, to, c, waypoints=(), motion=IDLE, path_state=ARRIVED)
    t.events.append(Event("arrived", body.actor_id, body.cause))


def _rest(t: BodyTick) -> None:
    """Rest every resting item and every body when the world's topology moved since they last rested, or an item was
    let go (§5.2). A body rests on the highest support under its disc (O224 R10, O237 R1): over a crater wider than
    it, it drops, unharmed; over a narrower pit it stands on the rim."""
    version = t.grid.topology_version
    resting = [item for item in t.items.rows.values() if item.holder == 0]
    if not (resting or t.bodies.rows) or t.items.rested_version == version:
        return  # BodyState.busy's condition, so a tick that runs and a quiet one leave the same state
    s = t.solids()
    for item in resting:
        x, y, z = item.pos_mm
        settled = rest_z(s, x, y, z)
        if settled != z:
            t.items.set(item, pos_mm=(x, y, settled))
    for actor_id in sorted(t.bodies.rows):
        body = t.bodies.rows[actor_id]
        x, y, z = body.pos_mm
        settled = support_z(s, x, y, z, _size(t, body)[0].radius)
        if settled != z:
            t.bodies.set(body, pos_mm=(x, y, settled))
    t.items.rested_version = version
