"""Stage 2 of the lifecycle lines and the body acts (`bodies.md` §3, §5.2, §6.1, §6.2; `tile_and_client.md` §2.3),
against the tick's drafts as the records before it in key order left them.

Each function checks in the design's order and raises `ActionRefused` at the first check that fails, having changed
nothing; otherwise it changes the drafts. The applier calls them and makes the outcome (`simcore.core.applier`), so it
stays the one writer that decides a hold (§5.2). A body's position moves only in the motion step, so every check here
reads it as of the tick's start (tile §2.3).
"""

from __future__ import annotations

from simcore.core.acts import ActionRefused, Drop, Gaze, Grab, Move, MoveTo, Posture, Regulate
from simcore.core.body.needs.initial import initial_values, joined_heat_j
from simcore.core.body.paths import cylinder, in_reach, plan, stands
from simcore.core.body.spec import Archetype
from simcore.core.body.store import BLOCKED, HELD, IDLE, NO_PATH, PATH, U16, WALKING, Body
from simcore.core.body.world import BodyTick, Event
from simcore.core.geometry import Mask
from simcore.core.items import UNRESTED
from simcore.core.lines import AgentFailed, Join, Leave, Lifecycle
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.stimuli.schema import validate_bindings
from simcore.core.stimuli.wire import BindingTable
from simcore.core.walk import Solids, blocked, open_point
from simcore.core.world import HeatSource

GRAB_MARGIN_MM = 50  # an item's centre within its radius plus 50 mm of the point (bodies.md §5.2)
START_FACING = (1000, 0)  # a joined body faces +x until it moves (tile §2.2: set from movement)


def _refuse(code: RefusalCode, message: str, field: str | None = None) -> ActionRefused:
    return ActionRefused(message, code=code, field=field)


def body_of(t: BodyTick, actor_id: int) -> Body:
    """The actor's body, or ``no_body``: every body act and held act checks it first (bodies.md §6.1)."""
    body = t.body(actor_id)
    if body is None:
        raise _refuse(RefusalCode.NO_BODY, f"actor {actor_id} has no body")
    return body


def join(t: BodyTick, line: Join) -> None:
    """bodies.md §6.2: ``duplicate_id`` (an id, or a ``body_key`` a live body holds: O224 R9), then ``no_spawn``,
    then ``space_taken``, then the body's initial ``body_points`` values (`body.needs.initial`). Past the id's
    check, applied or refused, the join raises ``last_actor_id`` to its id, so a refused join consumes it."""
    if line.actor_id <= t.bodies.last_actor_id:
        raise _refuse(RefusalCode.DUPLICATE_ID, f"actor {line.actor_id} is not above {t.bodies.last_actor_id}")
    t.bodies.last_actor_id = line.actor_id
    if any(b.body_key == line.body_key for b in t.bodies.rows.values()):
        raise _refuse(RefusalCode.DUPLICATE_ID, f"a live body holds {line.body_key}", "body_key")
    spawn = t.content.spawns.get(line.spawn)
    number = t.content.number_of(line.archetype)
    if spawn is None or number is None or spawn.archetype != line.archetype:
        raise _refuse(RefusalCode.NO_SPAWN, f"no spawn {line.spawn} for archetype {line.archetype}", "spawn")
    if line.bindings is not None:
        _check_bindings(t, line.bindings, t.content.archetype(number))
    body = Body(
        actor_id=line.actor_id,
        archetype=number,
        body_key=line.body_key,
        pos_mm=spawn.at_mm,
        facing=START_FACING,
        gaze=(0, 0),
        posture=1,  # a body joins in its archetype's first posture (§3.2)
        motion=IDLE,
        path_state=NO_PATH,
        path_version=0,
        appearance_version=1,
        skin_lab=line.instance.skin_lab,
        clothing_lab=line.instance.clothing_lab,
    )
    if not stands(t, body, t.content.posture(body), spawn.at_mm):
        raise _refuse(RefusalCode.SPACE_TAKEN, f"spawn {spawn.name} has no room for a body", "spawn")
    points = initial_values(t.needs, t.content.archetype(number), line.instance.initial_stores)  # last: it can refuse
    t.bodies.rows[body.actor_id] = body
    t.points.add(body.actor_id, points, joined_j=joined_heat_j(t.needs, t.content.archetype(number), points))
    if spawn.holding is not None:
        kind = t.content.item_type(spawn.holding, "a spawn's holding")
        charge = kind.consumable.capacity if kind.consumable is not None else 0
        t.items.add(kind.number, holder=body.actor_id, pos_mm=spawn.at_mm, charge=charge)


def _check_bindings(t: BodyTick, table: BindingTable, archetype: Archetype) -> None:
    """``bindings_invalid`` (`sem_stimuli.md` §3.2): a table in a world with no producer, which would bind an NPC to
    nothing (`npc_lanes.md` §4), or one its archetype's body can't hold (`stimuli.schema.validate_bindings`)."""
    if not t.binds:
        raise _refuse(RefusalCode.BINDINGS_INVALID, "a binding table in a world with no producer", "bindings")
    try:
        validate_bindings(table, archetype)
    except Refused as refused:
        raise _refuse(RefusalCode.BINDINGS_INVALID, str(refused), "bindings") from None  # an act's refusal type


def lifecycle(t: BodyTick, line: Lifecycle) -> None:
    """O224 R2: ``agent_failed`` halts its actor's body (no path, no held direction, and no ``cause``, since no intent
    drives it, delta Bio-faithful NIT A) and marks it failed, so its acts are refused ``agent_down``; ``agent_ready``
    clears the mark. An actor with no body changes nothing; a line whose
    ``npc`` isn't its body's ``body_key`` is refused ``wrong_target`` (Trust N4(b))."""
    body = t.body(line.actor_id)
    if body is None:
        return
    if line.npc != body.body_key:
        raise _refuse(RefusalCode.WRONG_TARGET, f"actor {line.actor_id}'s body is {body.body_key}", "npc")
    if isinstance(line, AgentFailed):
        t.bodies.set(body, motion=IDLE, held_dir=None, waypoints=(), path_state=NO_PATH, cause=None, failed=True)
    else:
        t.bodies.set(body, failed=False)


def acting(t: BodyTick, actor_id: int) -> Body:
    """The actor's body, for a body or held act: ``no_body``, then ``agent_down`` while its agent is failed."""
    body = body_of(t, actor_id)
    if (refused := down(t, actor_id)) is not None:
        raise refused
    return body


def down(t: BodyTick, actor_id: int) -> ActionRefused | None:
    """``agent_down`` for any act of an actor whose body's agent failed and hasn't readied since (O224 R2): a body
    act, a held act, a strike or an imagine alike. An actor with no body (a host's) is never down."""
    body = t.bodies.rows.get(actor_id)
    if body is None or not body.failed:
        return None
    return _refuse(RefusalCode.AGENT_DOWN, f"actor {actor_id}'s agent failed and hasn't readied since")


def leave(t: BodyTick, line: Leave, sources: dict[str, HeatSource]) -> None:
    """bodies.md §6.2: the body is freed; what it held drops at its feet, to rest in the motion step; its pilot ends."""
    body = body_of(t, line.actor_id)
    held = t.held(body.actor_id)
    if held is not None:
        t.items.set(held, holder=0, pos_mm=body.pos_mm)
        t.items.rested_version = UNRESTED
    ended = t.pilots.end(body.actor_id, t.tick, sources)
    if ended is not None:
        t.events.append(Event("pilot_ended", body.actor_id, (ended.actor_id, ended.seq)))
    del t.bodies.rows[body.actor_id]
    t.points.remove(body.actor_id)


def move(t: BodyTick, actor_id: int, act: Move, cause: tuple[int, int]) -> None:
    """tile §2.3's precedence: a direction cancels a path and is held every tick until replaced; ``dir: null`` clears
    a held direction and leaves a path alone."""
    body = body_of(t, actor_id)
    if act.dir is None:
        if body.motion == HELD:
            t.bodies.set(body, motion=IDLE, held_dir=None, cause=cause)
        return
    path_state = NO_PATH if body.motion == PATH else body.path_state
    t.bodies.set(body, motion=HELD, held_dir=act.dir, waypoints=(), path_state=path_state, cause=cause)


def move_to(t: BodyTick, actor_id: int, act: MoveTo, cause: tuple[int, int]) -> None:
    """A path to ``target_mm`` on the body's posture's grid, replacing any path or held direction (tile §2.3)."""
    body = body_of(t, actor_id)
    found = plan(t, body, t.content.posture(body), act.target_mm)
    if isinstance(found, RefusalCode):
        raise _refuse(found, f"no path to {list(act.target_mm)}", "target_mm")
    _walk(t, body, found, cause)


def _walk(
    t: BodyTick,
    body: Body,
    waypoints: tuple[tuple[int, int], ...],
    cause: tuple[int, int] | None,
    *,
    replanned: bool = False,
) -> None:
    version = (body.path_version + 1) % U16
    t.bodies.set(
        body,
        motion=PATH,
        held_dir=None,
        waypoints=waypoints,
        path_state=WALKING,
        path_version=version,
        cause=cause,
        replanned=replanned,
    )


def replan(t: BodyTick, body: Body, *, blocked: bool = False) -> None:
    """A live path replanned from where the body stands (tile §2.3), bumping ``path_version``; a plan that fails
    leaves it ``blocked``. A replan because the path was ``blocked`` happens once: a second block ends it."""
    if blocked and body.replanned:
        found: tuple[tuple[int, int], ...] | RefusalCode = RefusalCode.NO_PATH
    else:
        found = plan(t, body, t.content.posture(body), body.waypoints[-1])
    if isinstance(found, RefusalCode):
        t.bodies.set(body, motion=IDLE, waypoints=(), path_state=BLOCKED, path_version=(body.path_version + 1) % U16)
        t.events.append(Event("path_blocked", body.actor_id, body.cause))
        return
    _walk(t, body, found, body.cause, replanned=blocked)


def posture(t: BodyTick, actor_id: int, act: Posture) -> None:
    """bodies.md §3.2: a posture of the body's archetype (``out_of_range``) whose cylinder the predicate lets stand
    where the body is (``space_taken``); a live path is replanned on the new posture's grid."""
    body = body_of(t, actor_id)
    postures = list(t.content.archetype(body.archetype).postures)
    if act.name not in postures:
        raise _refuse(RefusalCode.OUT_OF_RANGE, f"the body has no posture {act.name}", "name")
    if not stands(t, body, t.content.archetype(body.archetype).postures[act.name], body.pos_mm):
        raise _refuse(RefusalCode.SPACE_TAKEN, f"no room to {act.name} here", "name")
    changed = t.bodies.set(body, posture=postures.index(act.name) + 1)
    if changed.motion == PATH:
        replan(t, changed)


def gaze(t: BodyTick, actor_id: int, act: Gaze) -> None:
    """bodies.md §3.3: within the archetype's range, never clamped (``out_of_range``)."""
    body = body_of(t, actor_id)
    kind = t.content.archetype(body.archetype)
    for name, value, (lo, hi) in (
        ("yaw_mrad", act.yaw_mrad, kind.gaze_yaw_mrad),
        ("pitch_mrad", act.pitch_mrad, kind.gaze_pitch_mrad),
    ):
        if not lo <= value <= hi:
            raise _refuse(RefusalCode.OUT_OF_RANGE, f"{name} {value} is outside the body's {lo} to {hi}", name)
    t.bodies.set(body, gaze=(act.yaw_mrad, act.pitch_mrad))


def regulate(t: BodyTick, actor_id: int, act: Regulate) -> None:
    """bodies.md §6.1: no 5b body declares agent regulation, so every ``regulate`` with a body is ``no_regulation``."""
    body_of(t, actor_id)
    raise _refuse(RefusalCode.NO_REGULATION, f"the body does not regulate {act.need}.{act.effector}", "effector")


def grab(t: BodyTick, actor_id: int, act: Grab) -> None:
    """bodies.md §5.2: a body, empty hands, the point in reach, then exactly one resting item there."""
    body = body_of(t, actor_id)
    if t.held(actor_id) is not None:
        raise _refuse(RefusalCode.HANDS_FULL, "the body's hands are full")
    check_reach(t, body, act.point_mm)
    near = []
    for item in t.items.rows.values():
        if item.holder:
            continue
        radius = t.content.item_types.types[item.type_number].radius_mm
        centre = (item.pos_mm[0], item.pos_mm[1], item.pos_mm[2] + radius)  # it rests on its rest point
        if sum((a - b) ** 2 for a, b in zip(centre, act.point_mm, strict=True)) <= (radius + GRAB_MARGIN_MM) ** 2:
            near.append(item)
    if not near:
        raise _refuse(RefusalCode.NO_ITEM, "no item there", "point_mm")
    if len(near) > 1:
        raise _refuse(RefusalCode.AMBIGUOUS_POINT, "more than one item there", "point_mm")
    t.items.set(near[0], holder=actor_id)  # its rest point stays: the frame reports a held item at its holder


def drop(t: BodyTick, actor_id: int, act: Drop) -> None:
    """bodies.md §5.2: a body, something held, the point in reach and not in a solid truth cell. The item rests in the
    motion step (the applier writes no outcome)."""
    body = body_of(t, actor_id)
    held = t.held(actor_id)
    if held is None:
        raise _refuse(RefusalCode.EMPTY_HANDED, "the body holds nothing")
    check_reach(t, body, act.point_mm)
    if not open_point(t.solids(), act.point_mm):
        raise _refuse(RefusalCode.SPACE_TAKEN, "the point is not open space", "point_mm")
    t.items.set(held, holder=0, pos_mm=act.point_mm)
    t.items.rested_version = UNRESTED


def check_reach(t: BodyTick, body: Body, point_mm: tuple[int, int, int]) -> None:
    if not in_reach(body, t.content.posture(body), point_mm):
        raise _refuse(RefusalCode.OUT_OF_REACH, f"{list(point_mm)} is out of reach", "point_mm")


def room_for(t: BodyTick, solid: Mask) -> None:
    """O262 (bodies.md §5.2): an edit that would make ``solid`` cells where something stands is refused
    ``space_taken``: a cell holding a resting item's point (a point on a cell face is the cell above's, as resting
    reads it), or cells that would block a body standing free now (tile §2.3's predicate, in its posture). Held items
    go with their bodies. No body or item is pushed aside: there is no displacement rule."""
    now = t.solids()
    d = now.dx_mm
    top = solid.shape[2]
    for item in t.items.rows.values():
        x, y, z = item.pos_mm
        # An item resting on the extent's top face is in the cell above, outside the world: no edit fills it (delta
        # Trust TB2-1: a body can stand on the top layer and drop its item there).
        if item.holder == 0 and z // d < top and solid[x // d, y // d, z // d]:
            raise _refuse(RefusalCode.SPACE_TAKEN, f"item {item.item_id} rests there", "primitives")
    if not t.bodies.rows:
        return  # no body stands anywhere: no need for the world's solids after the edit (Performance N1)
    after = Solids.of(now.solid | solid, d * 1000)
    for body in t.bodies.rows.values():
        shape = cylinder(t.content.archetype(body.archetype), t.content.posture(body))
        if blocked(after, body.pos_mm, shape) and not blocked(now, body.pos_mm, shape):
            raise _refuse(RefusalCode.SPACE_TAKEN, f"actor {body.actor_id}'s body stands there", "primitives")
