"""The vendor: a behaviour tree that decides, and nothing else (plan §3.5, VS2).

A behaviour tree is a fixed priority list of branches, each a condition and an action, evaluated every tick; the
first branch whose condition holds runs. It is the usual way games give an NPC readable, debuggable behaviour that
always does something sensible. This one, in priority order:

1. **flee** once the radiant flux on the vendor is over ``flee_flux_w_m2`` (2 kW/m^2 is painful within 45 s,
   ``fire_model.md`` §5), and keep fleeing until it falls under ``flee_exit_flux_w_m2``: run to whichever safe spot,
   the alley's mouth or its far end, is farther from the burning fires, by a route around obstacles and fires;
2. **douse** a small fire (still growing, under ``small_fire_w``) within ``douse_range_m`` of the stall, while the
   extinguisher has a charge: walk to it and put it out from ``douse_reach_m``;
3. **warn** while any fire burns within ``warn_range_m``, or, once fleeing or warning, within ``warn_hold_range_m``:
   stay put, facing it;
4. **comment** while the player is overheating within ``comment_range_m``: face them;
5. **idle**: go back to the stall and face the player.

Two thresholds per state, one to enter and a looser one to leave, are *hysteresis*: without it a vendor at the edge
of a threshold flips state every tick, or flees to safety, sees the flux drop, walks back into it and flees again
(O199). Every move goes through ``nav``'s flow field, so no obstacle pins it: session 1's straight-line steering held
it against the dumpster for over 100 s while the fire burned.

It senses by oracle, on purpose (plan §3.5): it reads the fires, the flux and the player's core temperature
straight from the simulation, which lesson 24 rules out for real NPCs. Its movement knows more still, by the same
oracle: the whole floor's map (``nav``), every burning fire's footprint, and which refuge is farther from them, none
of which it perceives (fix pass review, BF4). ``decide`` returns a command for the vendor's
body and, when dousing, the fire to put out; the simulation applies both, the fire through the applier.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass, replace

from slice2_server.body import Body, Command
from slice2_server.fire import Bounds, Point
from slice2_server.nav import Danger, Goal, Nav, Rect


@dataclass(frozen=True)
class NpcParams:
    stall_x: float
    stall_y: float
    safe_x: float
    safe_y: float
    safe_end_x: float
    safe_end_y: float
    effort: float
    flee_flux_w_m2: float
    flee_exit_flux_w_m2: float
    danger_m: float
    danger_steps: float  # a whole number: a square near a fire costs this many straight steps more (``nav``)
    douse_range_m: float
    douse_reach_m: float
    small_fire_w: float
    charges: int
    warn_range_m: float
    warn_hold_range_m: float
    comment_range_m: float
    hear_range_m: float  # how near its chest the player's words reach it (``hearing``)


@dataclass(frozen=True)
class SeenFire:
    region: str
    centroid: Point
    bounds: Bounds
    power_w: float


@dataclass(frozen=True)
class Perception:
    flux_w_m2: float
    fires: Sequence[SeenFire]  # the burning ones
    player_x: float
    player_y: float
    player_core_c: float
    player_warn_c: float
    charges: int
    state: str  # its own state last tick, the tree's memory and not a sense: each exit threshold needs it


@dataclass(frozen=True)
class Doing:
    """What the vendor is doing and what about, as one value, so they can't disagree: the fire it douses, has doused
    or warns about, and the refuge it flees to. Its voice is told this (``grounding``)."""

    state: str
    target: str | None = None  # the fire, for "douse", "doused" and "warn", and only for them
    refuge: str | None = None  # the safe spot in ``REFUGES``, for "flee", and only for it

    def __post_init__(self) -> None:
        if (self.target is not None) != (self.state in ("douse", "doused", "warn")):
            raise ValueError(f"{self.state!r} with target {self.target!r}: a fire for douse, doused and warn only")
        if (self.refuge is not None) != (self.state == "flee") or self.refuge not in (None, *REFUGES):
            raise ValueError(f"{self.state!r} with refuge {self.refuge!r}: one of {REFUGES} for flee only")


@dataclass(frozen=True)
class NpcDecision:
    state: str
    command: Command
    douse: str | None = None
    target: str | None = None  # the fire it is dousing or warning about, for its lines
    refuge: str | None = None  # while fleeing, the safe spot it runs for, "mouth" or "end" (``REFUGES``)


def _toward(me: Body, x: float, y: float, effort: float, arrive_m: float = 0.15) -> Command:
    dx, dy = x - me.x, y - me.y
    dist = math.hypot(dx, dy)
    return Command() if dist <= arrive_m else Command(dx / dist, dy / dist, effort)


def _rect(bounds: Bounds) -> Rect:
    (x0, y0, _), (x1, y1, _) = bounds
    return x0, y0, x1, y1


def _go(me: Body, goal: Goal, way: Way, effort: float, arrive_m: float = 0.15) -> Command:
    """A step toward ``goal`` along the flow field, keeping off the burning fires; still once at its point."""
    if goal.point is not None and math.dist((me.x, me.y), goal.point) <= arrive_m:
        return Command()
    x, y = way.nav.waypoint(me.x, me.y, goal, way.danger)
    return _toward(me, x, y, effort, arrive_m=0.0)


@dataclass(frozen=True)
class Way:
    """What a move needs besides its goal: the floor's field, and the fires to keep off."""

    nav: Nav
    danger: Danger


def _near(me: Body, bounds: Bounds) -> float:
    return _gap((me.x, me.y), bounds)


REFUGES = ("mouth", "end")  # the two safe spots by name: the alley's mouth (``safe_x``), its far end (``safe_end_x``)


def _refuge(fires: Sequence[SeenFire], p: NpcParams) -> tuple[float, float]:
    """The safe spot farther from the nearest burning fire; the alley's mouth on a tie."""
    return _spots(p)[refuge(fires, p)]


def refuge(fires: Sequence[SeenFire], p: NpcParams) -> str:
    """Which safe spot ``_refuge`` picks, by its name in ``REFUGES``: the one the vendor runs for, and is told."""
    spots = _spots(p)
    return max(REFUGES, key=lambda name: min((_gap(spots[name], f.bounds) for f in fires), default=0.0))


def _spots(p: NpcParams) -> dict[str, tuple[float, float]]:
    return {"mouth": (p.safe_x, p.safe_y), "end": (p.safe_end_x, p.safe_end_y)}


def _gap(at: tuple[float, float], bounds: Bounds) -> float:
    (x0, y0, _), (x1, y1, _) = bounds
    return math.hypot(min(max(at[0], x0), x1) - at[0], min(max(at[1], y0), y1) - at[1])


def decide(me: Body, seen: Perception, p: NpcParams, nav: Nav) -> NpcDecision:
    way = Way(nav, Danger(tuple(_rect(f.bounds) for f in seen.fires), p.danger_m, int(p.danger_steps)))
    exit_flux = p.flee_exit_flux_w_m2 if seen.state == "flee" else p.flee_flux_w_m2
    if seen.flux_w_m2 > exit_flux:
        to = refuge(seen.fires, p)
        return NpcDecision("flee", _go(me, Goal(point=_spots(p)[to]), way, 1.0), refuge=to)
    douse = _douse(me, seen, p, way)
    if douse is not None:
        return douse
    watch = p.warn_hold_range_m if seen.state in ("flee", "warn") else p.warn_range_m
    near = [f for f in seen.fires if math.dist((me.x, me.y), f.centroid[:2]) <= watch]
    if near:
        return NpcDecision(
            "warn", Command(), target=min(near, key=lambda f: math.dist((me.x, me.y), f.centroid[:2])).region
        )
    if (
        seen.player_core_c >= seen.player_warn_c
        and math.hypot(seen.player_x - me.x, seen.player_y - me.y) <= p.comment_range_m
    ):
        return NpcDecision("comment", Command())
    return NpcDecision("idle", _go(me, Goal(point=(p.stall_x, p.stall_y)), way, p.effort))


def _douse(me: Body, seen: Perception, p: NpcParams, way: Way) -> NpcDecision | None:
    if seen.charges <= 0:
        return None
    small = [
        f for f in seen.fires
        if f.power_w <= p.small_fire_w and _near_stall(f, p) <= p.douse_range_m
    ]  # fmt: skip
    if not small:
        return None
    fire = min(small, key=lambda f: (_near(me, f.bounds), f.region))
    if _near(me, fire.bounds) <= p.douse_reach_m:
        return NpcDecision("douse", Command(), douse=fire.region, target=fire.region)
    # The fire it walks to is no danger to it: it is small, and it is going to put it out.
    toward = Way(way.nav, replace(way.danger, fires=tuple(r for r in way.danger.fires if r != _rect(fire.bounds))))
    goal = Goal(rect=_rect(fire.bounds), within_m=p.douse_reach_m)
    return NpcDecision("douse", _go(me, goal, toward, p.effort, arrive_m=0.0), target=fire.region)


def _near_stall(fire: SeenFire, p: NpcParams) -> float:
    (x0, y0, _), (x1, y1, _) = fire.bounds
    return math.hypot(min(max(p.stall_x, x0), x1) - p.stall_x, min(max(p.stall_y, y0), y1) - p.stall_y)


def face(me: Body, x: float, y: float) -> None:
    """Turn the vendor to face a point (standing still, its yaw would otherwise keep its last heading)."""
    if math.hypot(x - me.x, y - me.y) > 1e-9:
        me.yaw = math.atan2(y - me.y, x - me.x)
