"""A loaded state (`docs/design/sim_core.md` §2): an in-memory checkpoint, and the parts a simulation is rebuilt from.

A `Checkpoint` is a frozen value holding everything the per-tick digest (§9) and the caches (§7) read at rest between
ticks: the cells, the region table and topology version, the sources, `source_exposure`, the tick and the state
members' digests. It has no file format; step 9's save serializes it (O113). `Simulation.checkpoint` takes one and
`Simulation.restore` adopts one at its own tick. The cells' arrays are read-only, so a checkpoint shares them with the
world it was taken from and copies nothing; the next window copies them, as it copies any owner.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from simcore.core import fields as registry
from simcore.core.exposure import Share, Source, SourceExposure
from simcore.core.grid import MaterialGrid, RegionEntry
from simcore.core.limits import ActionLimits
from simcore.core.materials import MaterialTable
from simcore.core.tick_digest import PER_TICK, Member
from simcore.core.world import HeatSource, World

if TYPE_CHECKING:
    from simcore.core.simulation import SimConfig


@dataclass(frozen=True)
class Checkpoint:
    """A simulation's state at rest after tick ``tick - 1``: what `Simulation.restore` needs to run tick ``tick`` and
    every tick after it as the live run does (sim_core.md §2), with the same digests and work counters."""

    tick: int  # the tick the restored simulation runs next
    config: SimConfig
    limits: ActionLimits
    materials: MaterialTable
    dx_m: float
    shape: tuple[int, int, int]
    fields: Mapping[str, npt.NDArray[np.generic]]  # every registry cell field, read-only
    regions: tuple[tuple[str, RegionEntry], ...]  # in naming order
    topology_version: int
    sources: Mapping[str, HeatSource]
    exposure_start: int  # the current physics step's first tick
    live: tuple[tuple[str, Source, int], ...]  # each live source value and the tick it took effect
    closed: tuple[Share, ...]  # source_exposure's closed segments, by key and then tick
    frame_sequence: int  # the latest published frame's sequence
    frame_tick: int  # and the tick it was published at; no tick after it changed anything (a quiet tick writes nothing)
    members: tuple[Member, ...]  # the state members' digests (§9), in member order

    def world(self) -> World:
        """A new world over a new grid holding this state's cells, regions and sources."""
        grid = MaterialGrid(
            self.dx_m,
            self.shape,
            self.materials,
            channels=self.fields,
            regions=dict(self.regions),
            topology_version=self.topology_version,
        )
        return World(grid, limits=self.limits, sources=self.sources)

    def exposure(self) -> SourceExposure:
        return SourceExposure.restored(start=self.exposure_start, live=self.live, closed=self.closed)


def take(
    world: World,
    exposure: SourceExposure,
    *,
    tick: int,
    config: SimConfig,
    frame_sequence: int,
    frame_tick: int,
    members: tuple[Member, ...],
) -> Checkpoint:
    """The checkpoint of ``world`` and ``exposure`` at rest before ``tick``; ``members`` are the digest's members, of
    which it keeps the state's (§9: the tick's records and pilots don't outlive their tick)."""
    grid = world.grid
    if grid.is_writing:
        raise ValueError("a checkpoint is taken at rest, never while the write window is open")
    regions = tuple((name, RegionEntry(r.id, r.footprint, r.solid)) for name, r in grid.regions.items())
    return Checkpoint(
        tick=tick,
        config=config,
        limits=world.limits,
        materials=grid.materials,
        dx_m=grid.dx,
        shape=grid.shape,
        fields=MappingProxyType({f.name: grid.field(f.name) for f in registry.cell_fields()}),
        regions=regions,
        topology_version=grid.topology_version,
        sources=world.sources,
        exposure_start=exposure.start,
        live=exposure.live(),
        closed=exposure.closed,
        frame_sequence=frame_sequence,
        frame_tick=frame_tick,
        members=tuple(m for m in members if m.name not in PER_TICK),
    )
