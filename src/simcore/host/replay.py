"""Tier-1 replay (`docs/design/boundaries.md` §6.2, §6.3; `sim_core.md` §11 bar 4): a log plus the world it was
recorded in reproduces that world bit for bit, digest by digest.

A world's inputs are its documents as their readers read them (``WorldDocuments``): the scene and every data file.
The log header's world part is the documents' digests and the identity of the simulation built from them
(`Simulation.identity`), so a recorder and a replayer write and expect the same header only when they hold the same
documents and built the same simulation, and a replay of any other world is refused before it steps a tick (a
content mismatch). The environment is compared and reported: a replay on another machine runs and says which entries
differ, and only a replay on the recording environment promises equal digests (CLAUDE.md, "Determinism").

Replay calls nothing live: no model, no Maxim, no clock. It steps a simulation the caller builds, from the
documents (`WorldDocuments.simulation`) for a segment that starts at construction, or from a checkpoint
(`Simulation.restore`) for one that starts at a restore.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore import __version__ as ENGINE
from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.config import SimConfig
from simcore.core.digest import digest
from simcore.core.fuel_catalogue import RECIPE
from simcore.core.limits import ACTION_LIMITS, WORLD_LIMITS, ActionLimits
from simcore.core.materials import MATERIAL_TABLE, MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation, scene_identity
from simcore.host.intent_log import EMPTY_SEM, VOCABULARY, Header, Log, TickBatch
from simcore.protocol.messages import PROTOCOL

__all__ = ["Replay", "WorldDocuments", "header", "replay", "world"]


@dataclass(frozen=True)
class WorldDocuments:
    """What a world is built from, each document as its reader reads it (``loaders.read_document``): the scene as
    parsed (``Scene.from_dict`` reads it), and each data file as read. The header digests these documents and the
    simulation is built from them, so the two can't disagree."""

    scene: object
    materials: Mapping[str, object]
    chemistry: Mapping[str, object]
    recipes: tuple[Mapping[str, object], ...]
    world_limits: Mapping[str, object]
    actions: Mapping[str, object]

    def content(self) -> list[dict[str, object]]:
        """Each data file by logical name (its format's), version and digest, and the recipe set as one digest
        (boundaries.md §6.3): the header's ``content``."""
        files = (
            (MATERIAL_TABLE, self.materials),
            (CHEMISTRY, self.chemistry),
            (WORLD_LIMITS, self.world_limits),
            (ACTION_LIMITS, self.actions),
        )
        entries = [{"name": fmt.name, "version": fmt.version, "digest": digest(doc)} for fmt, doc in files]
        return [*entries, {"name": RECIPE.name, "version": RECIPE.version, "digest": digest(list(self.recipes))}]

    def simulation(self, *, dx_m: float, config: SimConfig) -> Simulation:
        """The world these documents describe, voxelized at ``dx_m``, at construction (tick 0), under the shipped
        law tuple."""
        Chemistry.from_document(self.chemistry)  # built, so a document its type refuses can't be logged as content
        limits = ActionLimits.from_document(self.actions)
        materials = MaterialTable.from_document(self.materials)
        return Simulation.from_document(self.scene, materials, dx_m=dx_m, config=config, limits=limits)


def world(documents: WorldDocuments, simulation: Simulation) -> dict[str, object]:
    """The header's world part (``intent_log.WORLD_KEYS``) of ``simulation``, built from ``documents``."""
    return {
        "scene": scene_identity(documents.scene),
        **simulation.identity,
        "content": documents.content(),
        "vocabulary": VOCABULARY,
        "protocol": PROTOCOL,
        "engine": ENGINE,
        "sem": dict(EMPTY_SEM),
    }


def header(
    documents: WorldDocuments,
    simulation: Simulation,
    *,
    root_id: str,
    segment: int,
    first_tick: int,
    environment: Mapping[str, object],
) -> Header:
    """The header of a log of ``simulation``, built from ``documents``: its world part (`world`), then the session
    and the environment. Read back through ``INTENT_LOG``, so a header the recorder writes is one its reader takes."""
    session = {"root_id": root_id, "segment": segment, "first_tick": first_tick, "environment": dict(environment)}
    return Header.read({**world(documents, simulation), **session, "version": 0}, "a new log's header")


@dataclass(frozen=True)
class Replay:
    """What a replay found. ``first_difference`` is the first tick that ended otherwise than its log says (another
    digest, or committed where the log rolled back, or the reverse), and replay stops there. ``unchecked`` are the
    ticks whose publication raised when recorded, which carry no digest. ``environment`` names the environment
    entries that differ from the recording's: when any does, equal digests are not promised (``exact``). ``tail``
    counts the records of a tick the log ends in the middle of, which replay doesn't step."""

    ticks: int
    first_difference: int | None
    unchecked: tuple[int, ...]
    environment: tuple[str, ...]
    tail: int = 0

    @property
    def exact(self) -> bool:
        return self.first_difference is None and not self.environment


def replay(log: Log, simulation: Simulation, documents: WorldDocuments, *, environment: Mapping[str, object]) -> Replay:
    """Step ``simulation`` through ``log``'s ticks and compare each tick with the log. ``documents`` are what
    ``simulation`` was built from: if the world part they and it give isn't the log's, the replay is refused before
    any tick (``content_mismatch``), naming the entries that differ."""
    ours = Header.read({**log.header.document(), **world(documents, simulation)}, "the replay's world").world
    differ = sorted(k for k, v in log.header.world.items() if ours[k] != v)
    if differ:
        raise Refused(f"the replay's inputs are not the log's: {', '.join(differ)}", code=RefusalCode.CONTENT_MISMATCH)
    if simulation.tick != log.header.first_tick:
        raise ValueError(f"a log from tick {log.header.first_tick} on a simulation at tick {simulation.tick}")
    recorded = log.header.environment
    env = tuple(sorted(k for k, v in recorded.items() if environment.get(k) != v))
    ticks, unchecked = 0, list[int]()
    for batch in log.batches:
        ticks += 1
        if batch.status == "rolled_back":
            first = None if _reproduces(simulation, batch) else batch.tick
            return Replay(ticks, first, tuple(unchecked), env, len(log.tail))
        report = simulation.step(batch.records)
        if batch.status == "unpublished":
            unchecked.append(batch.tick)
        elif report.digest != batch.digest:
            return Replay(ticks, batch.tick, tuple(unchecked), env, len(log.tail))
    return Replay(ticks, None, tuple(unchecked), env, len(log.tail))


def _reproduces(simulation: Simulation, batch: TickBatch) -> bool:
    """Whether stepping a rolled-back tick's batch raises what the recorded tick raised, before its window commits:
    the tick reproducing is replay's finding. A step that commits is a difference; a raise of another class is not
    the recorded one and propagates."""
    tick = simulation.tick
    try:
        simulation.step(batch.records)
    except Exception as exc:
        if type(exc).__name__ != batch.raised or simulation.tick != tick:
            raise
        return True
    return False
