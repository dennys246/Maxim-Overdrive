"""What a body can reach and where it can walk (`bodies.md` §3.2; `tile_and_client.md` §2.3), in integers.

Reach is within the posture's ``reach_m`` of either shoulder site, the sites turned by ``facing`` about the feet: a
fixed envelope, not a moving arm (ANALOG, a Known gap; O221 R1). A plan is tile §2.3's: the exact target if a body can
stand there, else the free walk node nearest it within 0.3 m, else ``unreachable``; A\\* between nodes on the body's
posture's grid, else ``no_path``; then the first leg from the exact position, pruned.
"""

from __future__ import annotations

from simcore.core.body.spec import SHOULDERS, Archetype, Posture
from simcore.core.body.store import FACING_SCALE, Body
from simcore.core.body.world import MM, BodyContent, BodyTick
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.walk import Cylinder, Solids, blocked, centre, pruned, walkable

Point2 = tuple[int, int]


def shoulders_um(body: Body, posture: Posture) -> list[tuple[int, int, int]]:
    """Each shoulder site in world micrometres: body-local x along ``facing``, y to its left, turned and added to the
    feet. Floor division, so the same body gives the same point on every machine."""
    fx, fy = body.facing
    x, y, z = (c * MM for c in body.pos_mm)
    found = []
    for name in SHOULDERS:
        ax, ay, az = posture.poses["joints"][name].at_um
        found.append((x + (fx * ax - fy * ay) // FACING_SCALE, y + (fy * ax + fx * ay) // FACING_SCALE, z + az))
    return found


def in_reach(body: Body, posture: Posture, point_mm: tuple[int, int, int]) -> bool:
    """Whether ``point_mm`` is within the posture's reach of either shoulder (bodies.md §3.2, O194)."""
    p = tuple(c * MM for c in point_mm)
    r2 = posture.reach_um * posture.reach_um
    return any(sum((a - b) ** 2 for a, b in zip(s, p, strict=True)) <= r2 for s in shoulders_um(body, posture))


def cylinder(archetype: Archetype, posture: Posture) -> Cylinder:
    """The posture's cylinder in whole mm: the archetype's radius and the posture's height (floored from micrometres,
    so a cylinder is never larger than authored)."""
    return Cylinder(archetype.radius_um // MM, posture.height_um // MM)


def check_placements(content: BodyContent, solids: Solids) -> None:
    """Construction's check of the scene's spawns (tile §1.3; Trust S1): every spawn has room for its archetype's
    first posture, so a spawn inside a solid fails at load (``space_taken``), not at every join. Scene items are
    judged on the authored shapes, by `Scene.build` (O237 R2)."""
    for spawn in content.spawns.values():
        archetype = content.archetypes.get(spawn.archetype)
        if archetype is None and content.archetypes:  # a world with no body documents has no archetypes at all
            raise Refused(
                f"spawn {spawn.name} names no archetype the world has: {spawn.archetype}",
                code=RefusalCode.DANGLING_REFERENCE,
                field="spawns",
            )
        if archetype is not None and blocked(solids, spawn.at_mm, cylinder(archetype, _first(archetype))):
            raise Refused(f"spawn {spawn.name} has no room for a body", code=RefusalCode.SPACE_TAKEN, field="spawns")


def _first(archetype: Archetype) -> Posture:
    return next(iter(archetype.postures.values()))


def stands(t: BodyTick, body: Body, posture: Posture, at: tuple[int, int, int]) -> bool:
    """Whether ``body`` in ``posture`` can stand at ``at``: tile §2.3's one predicate is false there."""
    return not blocked(t.solids(), at, cylinder(t.content.archetype(body.archetype), posture))


def plan(t: BodyTick, body: Body, posture: Posture, target: Point2) -> tuple[Point2, ...] | RefusalCode:
    """The waypoints from ``body``'s position to ``target`` on its posture's walk grid (tile §2.3), or the code that
    refuses the plan: ``unreachable`` (no place to stand at or near the target) or ``no_path``."""
    x, y, z = body.pos_mm
    tally = t.navigation.tally
    tally.plans += 1
    c = cylinder(t.content.archetype(body.archetype), posture)
    grid = t.navigation.walk_grid(t.grid, z=z, cylinder=c, stride=posture.step_mm)
    solids = t.solids()
    if walkable(solids, (*target, z), c):
        goal_node, last = grid.node_of(*target), target
    else:
        near = grid.nearest_free(*target)
        if near is None:
            return RefusalCode.UNREACHABLE
        goal_node, last = near, centre(near)
    nodes = grid.astar(grid.node_of(x, y), goal_node, tally=tally)
    if nodes is None:
        return RefusalCode.NO_PATH
    waypoints = [centre(n) for n in nodes[1:-1]] + [last]
    return pruned(solids, (x, y), waypoints, z, c, stride=posture.step_mm, tally=tally)
