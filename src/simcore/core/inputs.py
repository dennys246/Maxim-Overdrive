"""A world's inputs (`docs/design/boundaries.md` §6.3): the documents a simulation is built from, each read by its own
format and built into its own type here, and named by digest for an intent log's header.

The documents arrive as parsed (a file gate's ``read_yaml``), with their versions, so every one passes its format's
reader inside the core: a document no reader takes can't be built or named. The digests are of the documents as their
readers read them (`digest.digest`'s c14n-1 form), so a comment or key order in a file changes nothing. The fuel
tables are judged together (`FuelCatalogue`) even before a law consumes them, so the header never names content its
own types would refuse. A simulation keeps its inputs' identity (`Simulation.from_documents`), which is how a log's
header can't name documents other than the ones its world was built from (step 6c review, Executor and
Architecture's BLOCKER).
"""

from __future__ import annotations

from dataclasses import dataclass

from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.digest import digest
from simcore.core.fuel_catalogue import RECIPE, FuelCatalogue, Recipe
from simcore.core.limits import ACTION_LIMITS, WORLD_LIMITS, ActionLimits, WorldLimits
from simcore.core.materials import MATERIAL_TABLE, MaterialTable
from simcore.core.scene import SCENE, Scene
from simcore.core.schema import Format

__all__ = ["Entry", "Identity", "WorldDocuments", "WorldInputs", "build"]


@dataclass(frozen=True)
class WorldDocuments:
    """What a world is built from, each document as parsed, before its reader: the scene and every data file. The
    recipes are a set; their order doesn't name them (they are digested sorted by name)."""

    scene: object
    materials: object
    chemistry: object
    recipes: tuple[object, ...]
    world_limits: object
    actions: object


@dataclass(frozen=True)
class Entry:
    """One document as a log's header names it: its format's logical name and version, and its digest."""

    name: str
    version: int
    digest: str

    def document(self) -> dict[str, object]:
        return {"name": self.name, "version": self.version, "digest": self.digest}


@dataclass(frozen=True)
class Identity:
    """What a world was built from, as a header's ``scene`` and ``content`` (boundaries.md §6.3). Frozen, so nothing
    holding a simulation or its checkpoint can rewrite it; `document` gives a fresh copy each time (step 6c delta
    round, Architecture D2)."""

    scene: Entry
    content: tuple[Entry, ...]

    def document(self) -> dict[str, object]:
        return {"scene": self.scene.document(), "content": [entry.document() for entry in self.content]}

    def differences(self, other: Identity) -> list[str]:
        """The logical names of the documents whose entries differ from ``other``'s, scene first."""
        names = ["scene"] if self.scene != other.scene else []
        theirs = {entry.name: entry for entry in other.content}
        names += [entry.name for entry in self.content if theirs.get(entry.name) != entry]
        return names or (["content"] if self != other else [])


@dataclass(frozen=True)
class WorldInputs:
    """The documents built: the scene, the material table and the action limits a simulation is made from, and the
    identity a log's header records of all of them (``scene`` and ``content``, boundaries.md §6.3)."""

    scene: Scene
    materials: MaterialTable
    limits: ActionLimits
    identity: Identity


def _entry(fmt: Format, read: object) -> Entry:
    return Entry(fmt.name, fmt.version, digest(read))


def build(documents: WorldDocuments) -> WorldInputs:
    """Each document read by its format and built into its type, the fuel tables judged together, and each named by
    logical name (its format's, no path), version and digest, the recipe set by one digest over its documents sorted
    by name. Refused, with its reader's code, at the first document that fails."""
    scene = SCENE.read(documents.scene, "scene")
    materials = MATERIAL_TABLE.read(documents.materials, MATERIAL_TABLE.name)
    chemistry = CHEMISTRY.read(documents.chemistry, CHEMISTRY.name)
    world_limits = WORLD_LIMITS.read(documents.world_limits, WORLD_LIMITS.name)
    actions = ACTION_LIMITS.read(documents.actions, ACTION_LIMITS.name)
    recipes = sorted((RECIPE.read(r, RECIPE.name) for r in documents.recipes), key=lambda r: str(r["name"]))
    table = MaterialTable.from_document(materials)
    FuelCatalogue(
        table,
        Chemistry.from_document(chemistry),
        tuple(Recipe.from_document(r) for r in recipes),
        WorldLimits.from_document(world_limits),
    )  # judged, all or nothing, so the header never names fuel tables their own types refuse
    content = (
        _entry(MATERIAL_TABLE, materials),
        _entry(CHEMISTRY, chemistry),
        _entry(WORLD_LIMITS, world_limits),
        _entry(ACTION_LIMITS, actions),
        _entry(RECIPE, recipes),
    )
    return WorldInputs(
        scene=Scene.from_dict(documents.scene),
        materials=table,
        limits=ActionLimits.from_document(actions),
        identity=Identity(_entry(SCENE, scene), content),
    )
