"""Stage 2 of the held acts, `kindle` and `douse` (`bodies.md` §5.3; `tile_and_client.md` §3.2; O221 R6).

Every act a held thing offers is open to whoever holds it; the refusals are capability, in order: nothing held, the
held item doesn't offer the act, its consumable can't pay it, then the act's own checks. `kindle` keeps tile §3.2's
``no_igniter`` for the first two. An applied act spends the item's per-act amount.

`kindle`'s deposit is `simcore.core.kindle`'s interim sphere, the marked band-aid there that 6.1b removes.
"""

from __future__ import annotations

from collections.abc import Mapping

from simcore.core.acts import ActionRefused, Douse, Kindle
from simcore.core.body.stage2 import body_of, check_reach
from simcore.core.body.store import Body
from simcore.core.body.world import BodyTick, Event
from simcore.core.fuel import Tables, object_shapes
from simcore.core.fuel_geometry import holds_um
from simcore.core.items import Item
from simcore.core.kindle import Pilot, source_key, target
from simcore.core.limits import ActionLimits
from simcore.core.refusals import RefusalCode
from simcore.core.world import HeatSource

DOUSE_MARGIN_UM = 50_000  # a douse takes sources whose centre is within their radius plus 50 mm of its point (O221 R6)
U32 = 2**32
M_PER_MM = 1000
UM_PER_MM = 1000


def _offered(t: BodyTick, body: Body, act: str, *, nothing: RefusalCode, not_offered: RefusalCode) -> Item:
    """The held item that offers ``act`` and can pay for it, or the refusal: ``nothing`` when the hands are empty,
    ``not_offered`` when it doesn't offer ``act``, ``item_spent`` when its consumable can't pay one act."""
    held = t.held(body.actor_id)
    if held is None:
        raise ActionRefused("the body holds nothing", code=nothing)
    kind = t.content.item_types.types[held.type_number]
    if act not in kind.acts:
        raise ActionRefused(f"the {kind.name} does not offer {act}", code=not_offered)
    if kind.consumable is not None and held.charge < kind.consumable.per_act:
        raise ActionRefused(f"the {kind.name}'s {kind.consumable.name} is spent", code=RefusalCode.ITEM_SPENT)
    return held


def _spend(t: BodyTick, held: Item) -> None:
    consumable = t.content.item_types.types[held.type_number].consumable
    if consumable is not None:
        t.items.set(held, charge=held.charge - consumable.per_act)


def kindle(
    t: BodyTick,
    intent: tuple[int, int],
    act: Kindle,
    *,
    limits: ActionLimits,
    sources: dict[str, HeatSource],
    fuel: Tables,
) -> str:
    """tile §3.2: the igniter, its charge, the item's maximum and the ceiling, one live pilot, the restrike wait, reach,
    the target, never a fuel object's region (``fuel``'s, fire_solid §2), then one live pilot on its region (O224 R6).
    Returns the target region's name; the pilot's source stands from this tick."""
    actor_id, seq = intent
    body = body_of(t, actor_id)
    held = _offered(t, body, "kindle", nothing=RefusalCode.NO_IGNITER, not_offered=RefusalCode.NO_IGNITER)
    params: Mapping[str, float] = t.content.item_types.types[held.type_number].acts["kindle"]  # type: ignore[assignment]
    _check_kindle_limits(t, act, params, limits)
    if actor_id in t.pilots.live:
        raise ActionRefused("the body's pilot is still lit", code=RefusalCode.PILOT_LIVE)
    if t.tick < t.pilots.ready.get(actor_id, 0):
        raise ActionRefused("the igniter is not ready to strike again", code=RefusalCode.RESTRIKE_WAIT)
    check_reach(t, body, act.point_mm)
    region = _target(t, act.point_mm, fuel)
    region_id = t.grid.regions[region].id
    if any(p.region_id == region_id for p in t.pilots.live.values()):
        raise ActionRefused(f"a pilot is lit on {region}", code=RefusalCode.PILOT_LIVE, field="point_mm")
    _spend(t, held)
    # TEMPORARY(phase1/torch-pilot): the sphere deposit, a heat source at the point with the torch's radius and power
    # (kindle.py's marker); 6.1b replaces it with torch_pilot.md §4 to §5's flux onto the target's face.
    x, y, z = (c / M_PER_MM for c in act.point_mm)
    point_m = (x, y, z)
    sources[source_key(actor_id)] = HeatSource(point_m, params["radius_m"], params["power_w"])
    restrike = -(-round(params["restrike_s"] * 1_000_000) // t.tick_us)
    pilot = Pilot(actor_id, seq, region_id, act.point_mm, t.tick, t.tick + act.duration_ticks, restrike)
    t.pilots.live[actor_id] = pilot
    return region


def _check_kindle_limits(t: BodyTick, act: Kindle, params: Mapping[str, float], limits: ActionLimits) -> None:
    """The item's maximum (``over_item_max``), then the ceiling the item's own values must keep (``out_of_range``),
    then the wire's ``u32`` end tick (TP11)."""
    if act.duration_ticks * t.tick_us > round(params["max_duration_s"] * 1_000_000):
        message = f"duration_ticks {act.duration_ticks} is past the item's {params['max_duration_s']:g} s"
        raise ActionRefused(message, code=RefusalCode.OVER_ITEM_MAX, field="duration_ticks")
    if params["power_w"] > limits.max_power_w or params["radius_m"] < limits.min_radius_m:
        raise ActionRefused("the igniter is past the world's kindle ceiling", code=RefusalCode.OUT_OF_RANGE)
    if t.tick + act.duration_ticks >= U32:
        message = "the pilot would end past the wire's last tick"
        raise ActionRefused(message, code=RefusalCode.OUT_OF_RANGE, field="duration_ticks")


def _target(t: BodyTick, point_mm: tuple[int, int, int], fuel: Tables) -> str:
    """tile §3.2's target among the cell regions. A point a fuel object's shape holds is refused, never passed to the
    region behind it, until 6.1b's rule judges the object's face (fire_solid §2; owner, 2027-01-01)."""
    regions = t.grid.regions
    shapes = object_shapes(fuel, regions)
    # TEMPORARY(phase1/torch-pilot): a point an object's shape holds is refused, since no rule lights an object yet;
    # 6.1b's torch_pilot.md §3 target rule judges the object's own face and removes this refusal (delta 4, NIT 1).
    x, y, z = (c * UM_PER_MM for c in point_mm)  # whole micrometres: exact on an object's curved side (delta 4, SF1)
    for name, shape in shapes.items():
        if holds_um(shape, (x, y, z)):
            message = f"the {name} is a fuel object: a kindle lights cells until 6.1b"
            raise ActionRefused(message, code=RefusalCode.OBJECT_ONLY_REGION, field="point_mm")
    found = target(regions, point_mm, object_only=shapes.keys())
    if not found:
        raise ActionRefused("no surface there", code=RefusalCode.NOT_ON_SURFACE, field="point_mm")
    if len(found) > 1:
        raise ActionRefused("more than one surface there", code=RefusalCode.AMBIGUOUS_POINT, field="point_mm")
    return found[0]


def douse(t: BodyTick, cause: tuple[int, int], act: Douse, *, sources: dict[str, HeatSource]) -> None:
    """bodies.md §5.3, O221 R6: the extinguisher and its charge, then reach; applied, it spends one act and takes every
    source whose centre is within its radius plus 50 mm of the point, ending a pilot whose source it took (O224 R3).
    Each ``pilot_ended`` names the douse, ``cause`` (its actor and seq), as the intent that ended it (O224 R5)."""
    body = body_of(t, cause[0])
    held = _offered(t, body, "douse", nothing=RefusalCode.EMPTY_HANDED, not_offered=RefusalCode.ACT_NOT_OFFERED)
    check_reach(t, body, act.point_mm)
    _spend(t, held)
    p = [c * 1000 for c in act.point_mm]
    for key in sorted(sources):
        s = sources[key]
        reach = round(s.radius_m * 1_000_000) + DOUSE_MARGIN_UM
        if sum((round(v * 1_000_000) - c) ** 2 for v, c in zip(s.point_m, p, strict=True)) <= reach * reach:
            del sources[key]
    for owner in sorted(t.pilots.live):
        if source_key(owner) not in sources:
            t.pilots.end(owner, t.tick, sources)
            t.events.append(Event("pilot_ended", owner, cause))
