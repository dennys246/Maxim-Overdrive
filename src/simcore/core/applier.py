"""The intent applier: stage 2 of every action, and the only code that changes the world for one (boundaries §3, §6.4).

Stage 1 (``simcore.core.intents.parse_action``) made a typed action inside the limits without reading the world.
Here it is checked against the world as it is now (the region exists and is solid, it has cells left, a strike's
point is on it, something is burning) and then applied, inside the tick's write window, which `Simulation.step` opens
(sim_core.md §13): an ignite or a douse edits the window's sources, and a strike puts a `Load` in, which the per-record
laws resolve right after (§5.1). A refusal at either stage is an ``Outcome`` that changes nothing. Nothing outside the
simulation holds an applier: every input reaches the world as a record through `Simulation.step` (§4).

The reach and centroid checks are judged from authored footprints in metres, never from cells: a region's cells move
with the grid spacing, so a reach built from them would accept a strike at one spacing and refuse it at another.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, replace
from types import MappingProxyType
from typing import Protocol

from simcore.core import acts, imagination
from simcore.core.acts import ActionRefused
from simcore.core.body import held, stage2
from simcore.core.body.world import BodyTick
from simcore.core.checks import shown
from simcore.core.fuel import Tables, object_holds, object_only
from simcore.core.geometry import Point
from simcore.core.imagination import Imagine, Requests
from simcore.core.intents import AFFORDANCE_OF, Action, Extinguish, Ignite, LogRecord, Record, Strike
from simcore.core.law import Load, LoadEffect
from simcore.core.limits import ActionLimits
from simcore.core.lines import Join, Leave, Line
from simcore.core.refusals import RefusalCode, Refused, agent_text
from simcore.core.world import HeatSource, World

# Each region-aimed action's name in its outcome: the affordances, `imagine`, which has no tool yet
# (`intents.AFFORDANCE_OF`), and v0's region fire and douse, which only unlogged hosts submit (O221 R4).
_NAME_OF: Mapping[type, str] = MappingProxyType(
    {**AFFORDANCE_OF, Imagine: "imagine", Ignite: "ignite", Extinguish: "extinguish"}
)


@dataclass(frozen=True)
class Outcome:
    """What applying one action did. ``params`` are the action's values as applied (finite, JSON-shaped). A refusal
    carries its ``code`` (and the schema ``field`` at fault, if one is), which is all an agent is told, and ``error``,
    the words, for logs and tests. ``effects`` are what its loads did (a strike's destroyed volume and absorbed
    energy): host-side effects in the tick's report, never a stimulus (sim_core.md §4). ``intent`` is the receipt's id,
    its record's ``(actor_id, seq)`` (boundaries.md §6.1), which `Simulation.step` sets on every outcome a tick reports;
    an applier called outside a tick, as a test calls it, leaves it None."""

    affordance: str
    params: Mapping[str, object]
    success: bool
    error: str | None = None
    effects: tuple[LoadEffect, ...] = ()
    code: RefusalCode | None = None
    field: str | None = None
    intent: tuple[int, int] | None = None
    region: str | None = None  # the target stage 2 derived from a point (a kindle's, tile §3.2): recomputed on replay

    def __post_init__(self) -> None:
        if (self.code is None) != self.success:  # a refusal the agent can't be told is a programming error
            raise TypeError(f"an outcome carries a code exactly when it is refused: {self.success}, {self.code}")

    @property
    def agent_text(self) -> str | None:
        """The refusal in the closed vocabulary (boundaries §5.4), or None when the action was applied."""
        return None if self.code is None else agent_text(self.code, self.field)


def _params(action: object) -> Mapping[str, object]:
    """An action's parameters as its outcome carries them: a tuple as a list."""
    return MappingProxyType({k: list(v) if isinstance(v, tuple) else v for k, v in asdict(action).items()})  # type: ignore[call-overload]


def _refused(affordance: str, params: Mapping[str, object], exc: Refused) -> Outcome:
    return Outcome(affordance, params, False, str(exc), code=exc.code, field=exc.field)


class Resolve(Protocol):
    """One record's batch (sim_core.md §5.1): its loads resolved by the per-record laws, then its stage 2's world-edit
    requests and the laws' applied by Topology as one batch (`Physics.resolve_loads`)."""

    def __call__(self, loads: Sequence[Load], requests: Requests = ()) -> tuple[LoadEffect, ...]: ...


class Applier:
    """Applies typed actions to one world's regions, inside the tick's window (`Simulation.step`'s)."""

    def __init__(self, world: World, *, tick_us: int) -> None:
        self._world, self._tick_us = world, tick_us

    def apply_record(self, record: Record, t: BodyTick, *, sources: dict[str, HeatSource], resolve: Resolve) -> Outcome:
        """Stage 2 of one record of a tick's batch: a line or a v1 act against the tick's body drafts ``t``, any other
        action against its target region. Each intent's outcome carries its id (boundaries.md §6.1)."""
        if isinstance(record, Join | Leave) or not isinstance(record, LogRecord):
            return self._line(record, t, sources)
        if isinstance(record.params, acts.V1_ACTS):
            outcome = self._body_act(record, t, sources)
        elif (refused := stage2.down(t, record.actor_id)) is not None:  # O224 R2: a failed agent's every act
            outcome = _refused(_NAME_OF[type(record.params)], _params(record.params), refused)
        elif isinstance(record.params, Imagine):  # its region doesn't exist yet: the target is the name it would take
            outcome = self._imagine(record.params, _params(record.params), t, resolve)
        else:
            outcome = self._region_act(record.target, record.params, sources=sources, resolve=resolve)  # type: ignore[arg-type]
        return replace(outcome, intent=(record.actor_id, record.seq))

    def _line(self, line: Line, t: BodyTick, sources: dict[str, HeatSource]) -> Outcome:
        params = MappingProxyType({k: v for k, v in line.document().items() if k not in ("kind", "apply_tick")})
        try:
            if isinstance(line, Join):
                stage2.join(t, line)
            elif isinstance(line, Leave):
                stage2.leave(t, line, sources)
            else:
                stage2.lifecycle(t, line)
        except ActionRefused as exc:
            return _refused(line.kind, params, exc)
        return Outcome(line.kind, params, True)

    def _body_act(self, record: LogRecord, t: BodyTick, sources: dict[str, HeatSource]) -> Outcome:
        act, params = record.params, _params(record.params)
        try:
            act.check(self._world.limits, tick_us=self._tick_us)
            stage2.acting(t, record.actor_id)
            region = _body_stage2(t, record, act, self._world.limits, sources, fuel=self._world.fuel.tables)
        except ActionRefused as exc:
            return _refused(record.kind, params, exc)
        return Outcome(record.kind, params, True, region=region)

    def _region_act(self, region: str, action: Action, *, sources: dict[str, HeatSource], resolve: Resolve) -> Outcome:
        """A v0 action against ``region``: re-checked against this world's limits, then against the world now.
        ``sources`` is the open window's sources table, and ``resolve`` the per-record laws (sim_core.md §5.1).
        `apply_record` is the one way in (Architecture N2, 5b PR (2)): its tests reach this path directly only for
        a region no record can carry."""
        if type(action) not in _NAME_OF or isinstance(action, Imagine):  # imagine's stage 2 needs the body drafts
            raise TypeError(f"not a region action: {type(action).__name__}")  # a programming error, not untrusted input
        affordance = _NAME_OF[type(action)]
        params = _params(action)
        try:
            action.check(self._world.limits, tick_us=self._tick_us)
            self._check_region(region)
        except ActionRefused as exc:
            return _refused(affordance, params, exc)
        if isinstance(action, Strike):
            return self._strike(region, action, params, resolve)
        if isinstance(action, Ignite):
            return self._ignite(region, action, params, sources)
        return self._extinguish(region, params, sources)

    def _imagine(self, action: Imagine, params: Mapping[str, object], t: BodyTick, resolve: Resolve) -> Outcome:
        """Stage 2 of ``imagine``: the world's one judgement (`imagination.judge`) against the world as it is now and
        its budget (`ActionLimits.imagine`), then room for what stands there (O262: no resting item's point and no
        body's place made solid, `stage2.room_for`, which needs the tick's body drafts that `judge`, grid-only so the
        spec generator's scorer can call it, never sees), then the object's paints and name as its record's Topology
        batch. A refusal changes nothing."""
        grid = self._world.grid
        try:
            judged = imagination.judge(grid, action, self._world.limits.imagine)
            stage2.room_for(t, imagination.solid_cells(judged))
        except (imagination.SpecRejected, ActionRefused) as exc:
            return _refused("imagine", params, exc)
        resolve((), imagination.requests(grid, judged))
        return Outcome("imagine", params, True)

    def _centroid_m(self, region: str) -> Point:
        """Where a fire or an aimless strike lands: the authored centroid, so it doesn't move with the grid spacing."""
        return self._world.grid.regions[region].footprint.centroid_m

    def _check_region(self, region: str) -> None:
        regions = self._world.grid.regions
        if not isinstance(region, str) or region not in regions:
            raise ActionRefused(f"there is no {shown(region)} in this world", code=RefusalCode.NO_REGION)
        if not regions[region].solid:  # a name in the table
            raise ActionRefused(f"the {region} is air: there is no structure to act on", code=RefusalCode.NOT_SOLID)
        if region in object_only(self._world.fuel.tables, regions):  # no cells to act on before S3 (fire_solid §2)
            message = f"the {region} is a fuel object: acts stay on cells until sub-cell solids"
            raise ActionRefused(message, code=RefusalCode.OBJECT_ONLY_REGION)
        # Gone: authored geometry (a later paint) took every cell. Not destruction: whether any cell survives a strike
        # depends on the grid spacing, so deciding on it would refuse at one spacing and accept at another (PR 4a
        # review, Exec S2; owner, 2026-11-22). A strike on a destroyed region applies and destroys nothing.
        if not regions[region].cells.any():
            raise ActionRefused(f"the {region} is gone", code=RefusalCode.REGION_GONE)

    def _on_region(self, region: str, point: Point, sigma_m: float) -> bool:
        """Whether a strike at ``point`` is a strike on ``region``, judged from authored footprints in metres.

        Reach is the region's footprint plus the strike's width, except that a point outside this footprint but
        inside another solid region's belongs to that region: a strike just past the crate's face, into the wall
        beside it, is a strike on the wall. A fuel object owns by its actual shape, not its footprint's box
        (``fuel.object_holds``, O299). Solids can't overlap (``scene._check_no_solid_overlaps``), and air regions such
        as rooms never own a point.
        """
        regions, tables = self._world.grid.regions, self._world.fuel.tables

        def inside(name: str, margin: float) -> bool:
            lo, hi = regions[name].footprint.bounds_m
            return all(a - margin <= p <= b + margin for a, p, b in zip(lo, point, hi, strict=True))

        def owns(name: str) -> bool:  # an object's shape lies in its box: test the box first, and only then the rows
            return inside(name, 0.0) and object_holds(tables, regions[name].id, point) is not False

        if not inside(region, sigma_m):
            return False
        others = (r for r, other in regions.items() if r != region and other.solid)
        return inside(region, 0.0) or not any(owns(r) for r in others)

    def _strike(self, region: str, action: Strike, params: Mapping[str, object], resolve: Resolve) -> Outcome:
        point = action.point_m if action.point_m is not None else self._centroid_m(region)
        if not self._on_region(region, point, action.sigma_m):
            refusal = ActionRefused(f"point_m is not on the {region}", code=RefusalCode.NOT_ON_REGION, field="point_m")
            return _refused("strike", params, refusal)
        # The strike is a load: damage resolves it right after this stage 2, and Topology destroys (§5.1).
        effects = resolve((Load("strike", point, action.energy_j, action.sigma_m),))
        return Outcome("strike", params, True, effects=effects)

    # TEMPORARY(phase1/torch-pilot): vocabulary v0's region-aimed `ignite` and `douse`, applied for unlogged hosts
    # (O221 R4; intents.py's marker); 6.1b removes sphere sources, and these two paths with them.
    def _ignite(
        self, region: str, action: Ignite, params: Mapping[str, object], sources: dict[str, HeatSource]
    ) -> Outcome:
        # A region carved hollow (a wall with a doorway through its middle) can have its centroid in air, so this fire
        # may heat only air: a known gap, held by a strict red gate. Refusing it here would mean deciding from the
        # region's cells, which move with the grid spacing; the fix is per-cell ownership with authored geometry
        # (design v2).
        sources[f"fire:{region}"] = HeatSource(self._centroid_m(region), action.radius_m, action.power_w)
        return Outcome("ignite", params, True)  # a fire changes no cell until the next physics step

    def _extinguish(self, region: str, params: Mapping[str, object], sources: dict[str, HeatSource]) -> Outcome:
        if f"fire:{region}" not in sources:  # the window's table: an earlier record this tick may have lit it
            refusal = ActionRefused(f"nothing is burning on the {region}", code=RefusalCode.NOT_BURNING)
            return _refused("extinguish", params, refusal)
        del sources[f"fire:{region}"]
        return Outcome("extinguish", params, True)


def _body_stage2(
    t: BodyTick,
    record: LogRecord,
    act: Action,
    limits: ActionLimits,
    sources: dict[str, HeatSource],
    *,
    fuel: Tables,
) -> str | None:
    """Each v1 act's stage 2 against the tick's body drafts (bodies.md §3, §5.2, §5.3, §6.1), one dispatch for all
    (Architecture N3, 5b PR (2)). A kindle returns the region its pilot lights; the rest, None."""
    intent = (record.actor_id, record.seq)
    match act:
        case acts.Kindle():
            return held.kindle(t, intent, act, limits=limits, sources=sources, fuel=fuel)
        case acts.Douse():
            held.douse(t, intent, act, sources=sources)
        case acts.Move():
            stage2.move(t, record.actor_id, act, intent)
        case acts.MoveTo():
            stage2.move_to(t, record.actor_id, act, intent)
        case acts.Posture():
            stage2.posture(t, record.actor_id, act)
        case acts.Gaze():
            stage2.gaze(t, record.actor_id, act)
        case acts.Regulate():
            stage2.regulate(t, record.actor_id, act)
        case acts.Grab():
            stage2.grab(t, record.actor_id, act)
        case acts.Drop():
            stage2.drop(t, record.actor_id, act)
        case _:
            raise TypeError(f"not a v1 act: {type(act).__name__}")  # apply_record routes only acts.V1_ACTS here
    return None
