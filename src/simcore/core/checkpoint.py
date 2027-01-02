"""A loaded state (`docs/design/sim_core.md` §2): an in-memory checkpoint, and the parts a simulation is rebuilt from.

A `Checkpoint` is a frozen value holding everything the per-tick digest (§9) and the caches (§7) read at rest between
ticks: the cells, the region table and topology version, the debris pool and its air fill, the sources, the fuel store
(the digest's member 10), `source_exposure`, the tick and the state members' digests, and
the frame the run last published. It has no file format; step 9's save serializes it (O113). `Simulation.checkpoint`
takes one and `Simulation.restore` adopts one at its own tick. The cells' arrays are read-only, so a checkpoint shares
them with the world it was taken from rather than copying them; the next window copies them, as it copies any owner.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

import numpy as np
import numpy.typing as npt

from simcore.core import fields as registry
from simcore.core.config import SimConfig
from simcore.core.debris import Debris
from simcore.core.exposure import Share, Source, SourceExposure
from simcore.core.frames import Frame
from simcore.core.fuel import FuelSnapshot, FuelStore, Tables
from simcore.core.grid import MaterialGrid
from simcore.core.inputs import Identity
from simcore.core.limits import ActionLimits
from simcore.core.materials import MaterialTable
from simcore.core.regions import RegionEntry
from simcore.core.tick_digest import Member
from simcore.core.world import HeatSource, World


@dataclass(frozen=True)
class Checkpoint:
    """A simulation's state at rest after tick ``tick - 1``: what `Simulation.restore` needs to run tick ``tick`` and
    every tick after it as the live run does (sim_core.md §2), with the same digests, work counters and frames."""

    tick: int  # the tick the restored simulation runs next
    config: SimConfig
    limits: ActionLimits
    materials: MaterialTable
    dx_m: float
    shape: tuple[int, int, int]
    fields: Mapping[str, npt.NDArray[np.generic]]  # every registry cell field, read-only
    regions: tuple[tuple[str, RegionEntry], ...]  # in naming order
    topology_version: int
    debris: Debris  # the debris pool and its air fill (world_model §2, O249)
    sources: Mapping[str, HeatSource]
    exposure_start: int  # the current physics step's first tick
    live: tuple[tuple[str, Source, int], ...]  # each live source value and the tick it took effect
    closed: tuple[Share, ...]  # source_exposure's closed segments, by key and then tick
    frame: Frame  # the frame the run last published: immutable, republished as the restored run's first
    members: tuple[Member, ...]  # the state members' digests (§9), in member order, taken from this state
    # The fuel store at rest (fire_solid §1.1). Restore given documents checks its shape against them (its world
    # limits and density columns); its tables, counter and version are member 10's, so a forged one fails the digests.
    fuel: FuelSnapshot
    # What the run's world was built from (`inputs.Identity`), or None for a world built without its documents: a
    # restored world inherits it, so a later segment's header names its run's documents (O152; step 6c delta, D1).
    named: Identity | None = None
    # The bodies, items, pilots and need stores at rest (§9 members 6 to 9's state, with the need registry), a
    # `body.world.BodySnapshot`: carried, never read here, since only layer 6 imports the body (sem_stimuli.md §7.3);
    # `Simulation.restore` checks its type.
    # TEMPORARY(phase1/bodies): typed `object` because the body's types are protected. Step 5b's wire PR (4) places
    # them for readers outside the core (the save at step 9, the encoder in `simcore.protocol`), and this field with
    # them (PR (2) review, Architecture S4).
    bodies: object = None

    def check(self) -> None:
        """Refuse a checkpoint whose parts disagree with each other where the member digests can't see it (the
        digests then hold the state itself, `Simulation.restore`): a ValueError, before anything is built. Its
        digests are a tuple, or restore would adopt it unchecked (a TypeError; review Tx2). Its fuel store's type is
        `check_fuel`'s, and its frame's object-only regions are `Simulation._adopt`'s, after the digests (delta N3)."""
        if type(self.members) is not tuple:
            raise TypeError(f"a checkpoint's members are a tuple of digests, got a {type(self.members).__name__}")
        last, cells = self.tick - 1, self.frame.cells
        if self.tick < 1 or not 0 <= self.frame.tick <= last:
            raise ValueError(f"a checkpoint for tick {self.tick} holds a frame from tick {self.frame.tick}")
        if (cells.shape, cells.dx_m) != (self.shape, self.dx_m) or cells.time_us != cells.tick * self.config.tick_us:
            raise ValueError("a checkpoint's frame is not of its grid and clock")
        if cells.sequence > cells.tick:  # at most one frame per tick, from frame 0 at tick 0
            raise ValueError("a checkpoint's frame has more frames before it than ticks")
        if not 1 <= self.exposure_start <= self.tick or any(since > self.tick for _, _, since in self.live):
            raise ValueError("a checkpoint's source_exposure starts after its tick")
        if {key: value for key, value, _ in self.live} != dict(self.sources):
            raise ValueError("a checkpoint's sources are not its live source values")
        if [entry.id for _, entry in self.regions] != list(range(1, len(self.regions) + 1)):
            raise ValueError("a checkpoint's region ids are not 1 to n in naming order")

    def check_fuel(self) -> None:
        """Refuse a fuel store that isn't a snapshot of tables (a TypeError: member 10 checks the columns of Tables
        alone, review Tr4). Its frame's object-only regions are held to the store once the digests hold the store
        (`Simulation._adopt`, delta DW-1)."""
        fuel, want = self.fuel, "a checkpoint's fuel is a FuelSnapshot of Tables"  # every world has one (O290)
        if type(fuel) is not FuelSnapshot:
            raise TypeError(f"{want}, got a {type(fuel).__name__}")
        if type(fuel.tables) is not Tables:
            raise TypeError(f"{want}, got a FuelSnapshot of {type(fuel.tables).__name__}")

    def world(self) -> World:
        """A new world over a new grid holding this state's cells, regions and sources. Not authored: it starts a
        simulation only through `Simulation.restore`."""
        grid = MaterialGrid(
            self.dx_m,
            self.shape,
            self.materials,
            channels=self.fields,
            regions=dict(self.regions),
            topology_version=self.topology_version,
            debris=self.debris,
        )
        return World(grid, limits=self.limits, sources=self.sources, fuel=FuelStore.restored(self.fuel))

    def exposure(self) -> SourceExposure:
        return SourceExposure.restored(start=self.exposure_start, live=self.live, closed=self.closed)


def take(
    world: World,
    exposure: SourceExposure,
    *,
    tick: int,
    config: SimConfig,
    frame: Frame,
    members: tuple[Member, ...],
    named: Identity | None,
    bodies: object,
) -> Checkpoint:
    """The checkpoint of ``world`` and ``exposure`` at rest before ``tick``, with ``frame``, the last one published,
    ``members``, the state members' digests of exactly this state (§9), and ``named``, what its run was built from."""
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
        debris=grid.debris,
        sources=world.sources,
        exposure_start=exposure.start,
        live=exposure.live(),
        closed=exposure.closed,
        frame=frame,
        members=members,
        named=named,
        bodies=bodies,
        fuel=world.fuel,
    )
