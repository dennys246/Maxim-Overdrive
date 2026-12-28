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

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType

from simcore.core.body.need_files import NEED_FILE, NeedFile
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.needs.shipped import SHIPPED
from simcore.core.body.reservoir import TISSUE, Reservoir
from simcore.core.body.spec import ARCHETYPE, Archetype
from simcore.core.body.world import BodyContent
from simcore.core.checks import shown
from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.digest import digest
from simcore.core.fuel_catalogue import RECIPE, FuelCatalogue, Recipe
from simcore.core.item_types import ITEM_TYPE, ITEM_TYPE_INDEX, ItemTypes, type_numbers
from simcore.core.limits import ACTION_LIMITS, ActionLimits
from simcore.core.materials import MATERIAL_TABLE, MaterialTable
from simcore.core.provenance import uncited
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import SCENE, Scene
from simcore.core.scene_fuel import check_ambient, requests
from simcore.core.schema import Format
from simcore.core.world_limits import WORLD_LIMITS, WorldLimits

__all__ = ["SHIPPED_NEEDS", "Entry", "Identity", "NeedRegistry", "WorldDocuments", "WorldInputs", "build", "needs"]

SHIPPED_NEEDS = tuple(m.name for m in SHIPPED)  # each one's file is ``data/needs/<name>.yaml`` (bodies.md §8.4)


@dataclass(frozen=True)
class WorldDocuments:
    """What a world is built from, each document as parsed, before its reader: the scene and every data file. The
    recipes are a set; their order doesn't name them (they are digested sorted by name). The body archetypes and the
    item types are each a set keyed by name (their file's stem, bodies.md §3.1, §5.1), with the item type index that
    numbers the types; a world with none has no body and no item."""

    scene: object
    materials: object
    chemistry: object
    recipes: tuple[object, ...]
    world_limits: object
    actions: object
    archetypes: Mapping[str, object] = field(default_factory=lambda: MappingProxyType({}))
    item_types: Mapping[str, object] = field(default_factory=lambda: MappingProxyType({}))
    type_index: object = field(
        default_factory=lambda: MappingProxyType({"version": ITEM_TYPE_INDEX.version, "types": ()})
    )
    tissue: object | None = None  # the tissue reservoir (bodies.md §8.2), which a world with an archetype needs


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
    """The documents built: the scene, the material table, the action limits and the fuel catalogue a simulation is
    made from, and the identity a log's header records of all of them (``scene`` and ``content``, boundaries.md
    §6.3)."""

    scene: Scene
    materials: MaterialTable
    limits: ActionLimits
    identity: Identity
    body: BodyContent
    catalogue: FuelCatalogue


def _entry(fmt: Format, read: Mapping[str, object]) -> Entry:
    """A document's entry: its digest is over the document `uncited`, so a citation edit moves no identity (O286)."""
    return Entry(fmt.name, fmt.version, digest(uncited(fmt.schema, read)))


def _set_entry(fmt: Format, read: Mapping[str, Mapping[str, object]] | Sequence[Mapping[str, object]]) -> Entry:
    """One entry over a set of documents of one format, by name or in order, each `uncited`."""
    if isinstance(read, Mapping):
        return Entry(fmt.name, fmt.version, digest({n: uncited(fmt.schema, d) for n, d in read.items()}))
    return Entry(fmt.name, fmt.version, digest([uncited(fmt.schema, d) for d in read]))


def _no_case_twins(names: list[str], what: str) -> None:
    """Refuse two names that differ only in case (O214's checklist item): a file system that folds case would load
    one of them for both, so a world would differ by machine."""
    folded: dict[str, str] = {}
    for name in names:
        twin = folded.setdefault(name.casefold(), name)
        if twin != name:
            message = f"{what} {shown(name)} and {shown(twin)} differ only in case"
            raise Refused(message, code=RefusalCode.NAME_TAKEN, field="name")


def _body(documents: WorldDocuments, scene: Scene, *, tick_us: int) -> tuple[BodyContent, tuple[Entry, ...]]:
    """The body archetypes, item types and type index read and built, and their entries: one digest per set, over
    its documents by name."""
    archetypes = {n: ARCHETYPE.read(d, f"body archetype {n}") for n, d in sorted(documents.archetypes.items())}
    kinds = {n: ITEM_TYPE.read(d, f"item type {n}") for n, d in sorted(documents.item_types.items())}
    index = ITEM_TYPE_INDEX.read(documents.type_index, ITEM_TYPE_INDEX.name)
    numbers = type_numbers(index)
    _no_case_twins(list(archetypes), "body archetype")
    _no_case_twins(list(numbers), "item type")
    built: dict[str, Archetype] = {
        n: Archetype.from_document(d, name=n, tick_us=tick_us) for n, d in archetypes.items()
    }
    tissue = None if documents.tissue is None else TISSUE.read(documents.tissue, TISSUE.name)
    content = BodyContent(
        archetypes=built,
        item_types=ItemTypes.build(numbers, kinds),
        spawns={spawn.name: spawn for spawn in scene.spawns},
        items=scene.items,
        reservoir=None if tissue is None else Reservoir.from_document(tissue),
    )
    entries = (_set_entry(ARCHETYPE, archetypes), _set_entry(ITEM_TYPE, kinds), _entry(ITEM_TYPE_INDEX, index))
    return content, entries if tissue is None else (*entries, _entry(TISSUE, tissue))


def build(documents: WorldDocuments, *, tick_us: int) -> WorldInputs:
    """Each document read by its format and built into its type, the fuel tables judged together, and each named by
    logical name (its format's, no path), version and digest, the recipe set by one digest over its documents sorted
    by name, the archetypes and item types likewise. ``tick_us`` is the world's tick, which a posture's step per tick
    is loaded at (bodies.md §3.2). Refused, with its reader's code, at the first document that fails."""
    scene = SCENE.read(documents.scene, "scene")
    materials = MATERIAL_TABLE.read(documents.materials, MATERIAL_TABLE.name)
    chemistry = CHEMISTRY.read(documents.chemistry, CHEMISTRY.name)
    world_limits = WORLD_LIMITS.read(documents.world_limits, WORLD_LIMITS.name)
    actions = ACTION_LIMITS.read(documents.actions, ACTION_LIMITS.name)
    recipes = sorted((RECIPE.read(r, RECIPE.name) for r in documents.recipes), key=lambda r: str(r["name"]))
    table = MaterialTable.from_document(materials)
    catalogue = FuelCatalogue(
        table,
        Chemistry.from_document(chemistry),
        tuple(Recipe.from_document(r) for r in recipes),
        WorldLimits.from_document(world_limits),
    )  # judged, all or nothing, so the header never names fuel tables their own types refuse
    built = Scene.from_dict(documents.scene)
    check_ambient(built.ambient_c, catalogue.chemistry)
    requests(built.fuel, catalogue, ambient_c=built.ambient_c)  # each entry against its recipe, before any grid is
    # built; `Scene.from_dict` has judged the extent and overlap with solid primitives; fuel against fuel and the
    # store's limits are judged at construction. A header names only a built simulation's world
    # (`recorder.header_of`), so it never names a scene the build refuses
    body, bodies = _body(documents, built, tick_us=tick_us)
    content = (
        _entry(MATERIAL_TABLE, materials),
        _entry(CHEMISTRY, chemistry),
        _entry(WORLD_LIMITS, world_limits),
        _entry(ACTION_LIMITS, actions),
        _set_entry(RECIPE, recipes),
        *bodies,
    )
    return WorldInputs(
        scene=built,
        materials=table,
        limits=ActionLimits.from_document(actions),
        identity=Identity(_entry(SCENE, scene), content),
        body=body,
        catalogue=catalogue,
    )


def needs(documents: Mapping[str, object], *, tick_us: int) -> NeedRegistry:
    """The shipped needs (bodies.md §8.4): each module with its file's document as parsed, read by the need file's
    format here and registered at the world's tick, which judges each cadence. A document for every shipped need and
    no other, or refused."""
    if missing := sorted(set(SHIPPED_NEEDS) - set(documents)):
        raise Refused(f"no need file for {missing}", code=RefusalCode.MISSING_FIELD, field="needs")
    if unknown := sorted(set(documents) - set(SHIPPED_NEEDS)):
        raise Refused(
            f"need files for {unknown}, which the engine doesn't ship", code=RefusalCode.UNKNOWN_KIND, field="needs"
        )
    files = (
        NeedFile.from_document(NEED_FILE.read(documents[m.name], f"need file {m.name}"), name=m.name) for m in SHIPPED
    )
    return NeedRegistry(tuple(zip(files, SHIPPED, strict=True)), tick_us=tick_us)
