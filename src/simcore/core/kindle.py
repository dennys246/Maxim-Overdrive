"""`kindle`'s interim deposit and its pilots (`tile_and_client.md` §3.2; `torch_pilot.md` §2's lifecycle).

TEMPORARY(phase1/torch-pilot): until 6.1b, a kindle deposits by sphere volume overlap: a heat source at its point with
the held torch's radius and power, standing over the pilot's ticks [apply, end). The real deposit is torch_pilot.md
§4 to §5's flux onto the target's face, which 6.1b builds. It removes the sphere sources (`source_key`, a pilot's
source) and replaces the box target rule below with torch_pilot §3's, with `body.held._target`'s refusal of a point in
a fuel object; the pilots table stays (torch_pilot §2).

The target is derived at stage 2 (tile §3.2): the named solid region whose authored box surface lies within 50 mm of
the point, with the point no deeper than 50 mm inside it; two such regions are ``ambiguous_point``, none is
``not_on_surface``. Judged from authored footprints in whole micrometres, never cells, so it doesn't move with the grid.
An object-only region is never a candidate (`fire_solid.md` §2; owner, 2027-01-01): a fuel object's box is not its
shape, and a pilot lights cells until 6.1b's rule judges the object's own face.

A pilot is live while its apply tick ≤ τ < its end tick; one per actor and one per region (``pilot_live``; O224
R6). It ends at its end tick, or when a ``leave`` cuts it (torch_pilot §2), or when a ``douse`` takes its source
(O221 R6, O224 R3); its source goes with it, and its actor may kindle again from its ``ready`` tick (the torch's
``restrike_s``). The pilots and the ready ticks are state that decides later ticks, so both are digested and
checkpointed (sim_core §9 member 6).
"""

from __future__ import annotations

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.regions import Region
from simcore.core.world import HeatSource

SURFACE_UM = 50_000  # tile §3.2's 50 mm, both outside the box and inside it


def source_key(actor_id: int) -> str:
    """The heat source a pilot stands as: one per actor, since one pilot is live per actor."""
    return f"pilot:{actor_id}"


@dataclass(frozen=True)
class Pilot:
    """A live pilot (tile §2.2's row): its intent's id, its target region, its centre and its covered ticks, and the
    tick its actor may kindle again once it ends."""

    actor_id: int
    seq: int
    region_id: int
    centre_mm: tuple[int, int, int]
    apply_tick: int
    end_tick: int
    restrike_ticks: int

    @property
    def object_id(self) -> int:
        return 0  # a cell region's pilot names no fuel object (torch_pilot §2)


class PilotsDraft:
    """The pilots as the open window's writers change them. Only `Pilots.draft` makes one."""

    def __init__(self, live: Mapping[int, Pilot], ready: Mapping[int, int]) -> None:
        self.live, self.ready = dict(live), dict(ready)

    def end(self, actor_id: int, tick: int, sources: dict[str, HeatSource]) -> Pilot | None:
        """End ``actor_id``'s live pilot at ``tick``, if it has one: its source goes, and its actor may kindle again
        ``restrike_ticks`` after."""
        pilot = self.live.pop(actor_id, None)
        if pilot is not None:
            sources.pop(source_key(actor_id), None)
            self.ready[actor_id] = tick + pilot.restrike_ticks
        return pilot

    def expired(self, tick: int, sources: dict[str, HeatSource]) -> list[Pilot]:
        """End every pilot whose covered ticks are over by ``tick``, in ``actor_id`` order."""
        return [p for a in sorted(self.live) if (p := self.live[a]).end_tick <= tick and self.end(a, tick, sources)]


class Pilots:
    """The live pilots by actor, and each actor's ready tick, at rest. ``version`` counts the windows that changed
    them, the key their digest member is rehashed on."""

    def __init__(self, live: Mapping[int, Pilot] | None = None, ready: Mapping[int, int] | None = None) -> None:
        self._live: Mapping[int, Pilot] = MappingProxyType(dict(sorted((live or {}).items())))
        self._ready: Mapping[int, int] = MappingProxyType(dict(sorted((ready or {}).items())))
        self._version = 0

    @property
    def live(self) -> Mapping[int, Pilot]:
        return self._live

    @property
    def ready(self) -> Mapping[int, int]:
        return self._ready

    @property
    def version(self) -> int:
        return self._version

    def due(self, tick: int) -> bool:
        """Whether a pilot's covered ticks end at ``tick``, so the tick must run to end it."""
        return any(p.end_tick <= tick for p in self._live.values())

    def draft(self) -> PilotsDraft:
        return PilotsDraft(self._live, self._ready)

    def commit(self, draft: PilotsDraft) -> None:
        live, ready = dict(sorted(draft.live.items())), dict(sorted(draft.ready.items()))
        if (live, ready) != (dict(self._live), dict(self._ready)):
            self._live, self._ready = MappingProxyType(live), MappingProxyType(ready)
            self._version += 1


def _um(v: float) -> int:
    return round(v * 1_000_000)


def target(regions: Mapping[str, Region], point_mm: tuple[int, int, int], *, object_only: Collection[str]) -> list[str]:
    """The solid regions whose authored box surface lies within 50 mm of ``point_mm``, the point no deeper than 50 mm
    inside, in name order: tile §3.2's candidates, never one of ``object_only`` (``fuel.object_only``)."""
    p = tuple(c * 1000 for c in point_mm)
    found = []
    for name in sorted(regions):
        entry = regions[name]
        if not entry.solid or name in object_only:
            continue
        lo, hi = ([_um(v) for v in corner] for corner in entry.footprint.bounds_m)
        outside = sum(max(a - c, 0, c - b) ** 2 for a, c, b in zip(lo, p, hi, strict=True))
        if outside:
            near = outside <= SURFACE_UM * SURFACE_UM
        else:  # inside: its depth is its distance to the nearest face
            near = min(min(c - a, b - c) for a, c, b in zip(lo, p, hi, strict=True)) <= SURFACE_UM
        if near:
            found.append(name)
    return found
