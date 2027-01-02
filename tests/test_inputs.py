"""A world's inputs (`simcore.core.inputs`; boundaries.md §6.3): each document read by its format inside the core, the
fuel tables judged together, the bodies' content built and checked against the scene, and the identity a log's header
records of them. A gate: every rejection path."""

from __future__ import annotations

import copy
from collections.abc import Callable
from dataclasses import fields, replace
from typing import Any, cast

import numpy as np
import pytest

from simcore.adapters.loaders import read_recipe_documents, read_yaml
from simcore.core.checkpoint import Checkpoint
from simcore.core.config import T3
from simcore.core.fuel import FuelSnapshot, Tables
from simcore.core.fuel_rows import frozen_columns
from simcore.core.inputs import Entry, Identity, WorldDocuments, WorldInputs
from simcore.core.inputs import build as build_at
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.core.tick_digest import Member
from simcore.core.world_limits import WorldLimits
from tests._fuel import SIX_STICKS, fuelled_documents
from tests._log import ROOT, documents, start
from tests._sim import no_needs, world_of

FIRE = ROOT / "tests" / "fixtures" / "fire"
RECIPES = FIRE / "recipes"


def _with(**changes: object) -> WorldDocuments:
    """The alley's documents with the synthetic fire fixture's chemistry, which its recipes name (the shipped
    chemistry is empty until content arrives)."""
    return replace(documents(), chemistry=read_yaml(FIRE / "chemistry.yaml"), **changes)  # type: ignore[arg-type]


def build(docs: WorldDocuments) -> WorldInputs:
    return build_at(docs, tick_us=T3.tick_us)


def _versioned(doc: object, version: object) -> dict[str, Any]:
    assert isinstance(doc, dict)
    return {**copy.deepcopy(doc), "version": version}


def _refused(docs: WorldDocuments) -> Refused:
    with pytest.raises(Refused) as caught:
        build(docs)
    return caught.value


def test_a_worlds_identity_names_its_scene_and_each_data_file_by_logical_name():
    built = build(documents())
    assert isinstance(built, WorldInputs)
    identity = built.identity
    assert identity.scene.name == "scene"
    assert [entry.name for entry in identity.content] == [
        "material table", "chemistry", "world limits", "action limits", "recipe", "body archetype", "item type",
        "item type index", "tissue reservoir",
    ]  # fmt: skip


def test_an_identity_cannot_be_rewritten_through_its_document():
    """Architecture's delta D2: the identity a simulation keeps is frozen, and each document is a fresh copy."""
    identity = build(documents()).identity
    doc: Any = identity.document()
    doc["content"][0]["digest"] = "sha256/c14n-1:" + "f" * 64
    assert identity.document() != doc
    sim = start()
    named: Any = sim.identity
    named["content"][0]["digest"] = "sha256/c14n-1:" + "f" * 64
    assert sim.identity["content"] == identity.document()["content"]


def test_an_identity_names_each_document_that_differs():
    ours, theirs = build(documents()).identity, build(_with()).identity
    assert ours.differences(theirs) == ["chemistry"]
    assert ours.differences(ours) == []
    fueled = build(_with(recipes=read_recipe_documents(RECIPES))).identity
    assert theirs.differences(fueled) == ["recipe"]


def test_an_identity_names_the_scene_first_and_an_entry_only_the_other_has_as_content():
    """Every branch of ``Identity.differences``: the scene, a shared document, and one ``other`` holds alone."""
    scene, table = (
        Entry("scene", 0, "sha256/c14n-1:" + "a" * 64),
        Entry("material_table", 0, "sha256/c14n-1:" + "b" * 64),
    )
    ours = Identity(scene=scene, content=(table,))
    moved = Identity(scene=replace(scene, version=1), content=(replace(table, digest="sha256/c14n-1:" + "c" * 64),))
    assert ours.differences(moved) == ["scene", "material_table"]
    assert ours.differences(Identity(scene=scene, content=(table, replace(table, name="recipe")))) == ["content"]
    assert ours.document() == {"scene": scene.document(), "content": [table.document()]}


@pytest.mark.parametrize(
    "field", ["scene", "materials", "chemistry", "world_limits", "actions", "type_index", "tissue"]
)
def test_each_document_is_refused_at_a_version_its_format_does_not_know(field):
    docs = documents()
    changed: dict[str, Any] = {field: _versioned(getattr(docs, field), 99)}
    refused = _refused(replace(docs, **changed))
    assert refused.code is RefusalCode.BAD_VERSION


@pytest.mark.parametrize(("field", "name"), [("archetypes", "human"), ("item_types", "torch")])
def test_each_body_document_is_refused_at_a_version_its_format_does_not_know(field, name):
    docs = documents()
    listed = dict(getattr(docs, field))
    listed[name] = _versioned(listed[name], 99)
    changed: dict[str, Any] = {field: listed}
    assert _refused(replace(docs, **changed)).code is RefusalCode.BAD_VERSION


def test_the_bodies_content_is_built_from_the_documents_and_the_scene():
    body = build(documents()).body
    assert list(body.archetypes) == ["human"]
    assert dict(body.item_types.numbers) == {"torch": 1, "extinguisher": 2}
    assert list(body.spawns) == ["runner"]
    assert [(i.type, i.at_mm) for i in body.items] == [("extinguisher", (3000, 1200, 400))]


def test_a_world_with_a_body_archetype_and_no_tissue_reservoir_is_refused():
    """bodies.md §8.2: every skin point exchanges with the reservoir, so a world that can hold a body needs one."""
    refused = _refused(replace(documents(), tissue=None))
    assert (refused.code, refused.field) == (RefusalCode.MISSING_FIELD, "tissue")


def test_an_edited_tissue_reservoir_names_a_different_world_by_its_logical_name():
    """Wire W-1: a log recorded against one reservoir is refused against another, by name, not at tick 1's digest."""
    docs = documents()
    edited: Any = {**copy.deepcopy(cast(dict[str, Any], docs.tissue)), "h_c_w_m2_k": 3.5}
    ours, theirs = build(docs).identity, build(replace(docs, tissue=edited)).identity
    assert ours.differences(theirs) == ["tissue reservoir"]
    assert build(replace(docs, tissue=edited)).body.reservoir.h_c_w_m2_k == 3.5  # type: ignore[union-attr]


def test_a_world_with_no_body_documents_has_no_archetype_and_no_item_type():
    docs = replace(documents(), archetypes={}, item_types={}, type_index={"version": 1, "types": []})
    scene: Any = copy.deepcopy(docs.scene)
    scene["spawns"], scene["items"] = [{**scene["spawns"][0], "holding": None}], []
    body = build(replace(docs, scene=scene)).body
    assert (dict(body.archetypes), dict(body.item_types.types)) == ({}, {})
    bare = build(replace(docs, scene=scene, tissue=None))  # no archetype, so no reservoir is needed or named
    assert "tissue reservoir" not in [entry.name for entry in bare.identity.content]
    assert bare.body.reservoir is None


@pytest.mark.parametrize(
    ("field", "twin"),
    [("archetypes", "Human"), ("item_types", "Torch")],
)
def test_two_names_that_differ_only_in_case_are_refused(field, twin):
    """A file system that folds case would load one file for both names, so the world would differ by machine."""
    docs = documents()
    listed = dict(getattr(docs, field))
    original = "human" if field == "archetypes" else "torch"
    listed[twin] = listed[original]
    changed: dict[str, Any] = {field: listed}
    if field == "item_types":
        index: Any = copy.deepcopy(docs.type_index)
        index["types"] = [*index["types"], {"name": twin}]
        changed["type_index"] = index
    refused = _refused(replace(docs, **changed))
    assert (refused.code, refused.field) == (RefusalCode.NAME_TAKEN, "name")
    assert twin in str(refused)


def test_an_item_type_the_index_lacks_refuses_the_world():
    docs = documents()
    assert _refused(replace(docs, item_types={**docs.item_types, "lamp": docs.item_types["torch"]})).code is (
        RefusalCode.UNKNOWN_KIND
    )


@pytest.mark.parametrize("where", ["holding", "item"])
def test_a_spawns_holding_or_a_scene_items_type_must_be_an_item_type_of_the_world(where):
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    if where == "holding":
        scene["spawns"][0]["holding"] = "lamp"
    else:
        scene["items"][0]["type"] = "lamp"
    refused = _refused(replace(docs, scene=scene))
    assert refused.code is RefusalCode.UNKNOWN_KIND
    assert "lamp" in str(refused)


def test_a_type_listed_in_the_index_without_a_file_is_not_an_item_type_of_the_world():
    """A retired type keeps its line in the index (bodies.md §5.1) but has no file, so nothing may hold or place it."""
    docs = documents()
    index: Any = copy.deepcopy(docs.type_index)
    index["types"] = [*index["types"], {"name": "lamp"}]
    scene: Any = copy.deepcopy(docs.scene)
    scene["items"][0]["type"] = "lamp"
    assert build(replace(docs, type_index=index)).body.item_types.numbers["lamp"] == 3
    assert _refused(replace(docs, type_index=index, scene=scene)).code is RefusalCode.UNKNOWN_KIND


def test_the_body_sets_are_named_by_their_content_not_their_order():
    docs = documents()
    forward = build(docs).identity
    reversed_types = dict(reversed(list(docs.item_types.items())))
    assert build(replace(docs, item_types=reversed_types)).identity == forward
    other: Any = copy.deepcopy(docs.item_types["torch"])
    other["mass_kg"] = 0.6
    assert build(replace(docs, item_types={**docs.item_types, "torch": other})).identity.differences(forward) == [
        "item type"
    ]


def test_a_recipe_is_read_by_its_format_and_a_bad_one_refuses_the_world():
    recipes = read_recipe_documents(RECIPES)
    assert build(_with(recipes=recipes)).identity != build(_with()).identity
    assert _refused(_with(recipes=(_versioned(recipes[0], 99),))).code is RefusalCode.BAD_VERSION


def test_the_recipe_set_is_named_by_its_content_not_its_order():
    recipes = read_recipe_documents(RECIPES)
    forward = build(_with(recipes=recipes)).identity
    assert build(_with(recipes=tuple(reversed(recipes)))).identity == forward


def test_fuel_tables_their_own_types_refuse_are_refused_before_a_world_is_named():
    """The catalogue judges the recipes against the chemistry even before a law consumes them: a recipe naming a
    component the chemistry lacks refuses the world, so no header names content its own types would refuse."""
    recipe = copy.deepcopy(read_recipe_documents(RECIPES)[0])
    assert isinstance(recipe, dict)
    recipe["components"] = {"no_such_component": 1.0}
    assert _refused(_with(recipes=(recipe,))).code is RefusalCode.DANGLING_REFERENCE


def test_a_scene_warmer_than_the_chemistrys_ambient_cap_refuses_the_world_fuel_or_none():
    """O179 R1: the scene loader refuses an ambient above the declared cap, here judged with the chemistry it is
    built beside, so the alley (which places no fuel) is refused as well as a scene that does."""
    docs = _with()
    cap = build(docs).catalogue.chemistry.cutoff.ambient_cap_c
    assert isinstance(docs.scene, dict)
    assert build(replace(docs, scene={**docs.scene, "ambient_c": cap})).scene.ambient_c == cap
    refused = _refused(replace(docs, scene={**docs.scene, "ambient_c": cap + 0.5}))
    assert (refused.code, refused.field) == (RefusalCode.OUT_OF_RANGE, "ambient_c")


def test_a_document_formatted_differently_names_the_same_world():
    docs = documents()
    assert isinstance(docs.materials, dict)
    reordered = dict(reversed(list(docs.materials.items())))
    assert build(replace(docs, materials=reordered)).identity == build(docs).identity


def test_recipe_files_are_read_as_parsed_in_file_name_order_under_load_recipes_rules(tmp_path):
    docs = read_recipe_documents(RECIPES)
    assert [d["name"] for d in docs] == ["stick_like", "board_like"]  # type: ignore[index]
    assert all("version" in d for d in docs)  # type: ignore[operator]  # as parsed: the core reads the version
    (tmp_path / "notes.txt").write_text("x")
    with pytest.raises(Refused) as caught:
        read_recipe_documents(tmp_path)
    assert caught.value.code is RefusalCode.BAD_NAME


def _fuelled(**entry: object) -> WorldDocuments:
    """The alley with the fire fixture's recipes and one stick lying on its floor, clear of every primitive."""
    rod = {"kind": "rod", "recipe": "stick_like", "region": "kindling", "origin_m": [2.0, 2.0, 0.45], "axis": [1, 0, 0]}
    docs = _with(recipes=tuple(read_recipe_documents(RECIPES)))
    assert isinstance(docs.scene, dict)
    return replace(docs, scene={**docs.scene, "fuel": [{**rod, "length_m": 0.3, "radius_m": 0.01, **entry}]})


@pytest.mark.parametrize(
    ("entry", "code"),
    [({"recipe": "no_such_recipe"}, RefusalCode.UNKNOWN_RECIPE), ({"radius_m": 0.03}, RefusalCode.OUT_OF_RANGE)],
    ids=["unknown recipe", "out of range"],
)
def test_a_fuel_entry_its_catalogue_refuses_refuses_the_world(entry: dict[str, object], code: RefusalCode) -> None:
    """Each entry is judged against its recipe before any grid is built (review T1); the scene's read has judged the
    extent and overlap with solid primitives, and fuel against fuel and the store's limits are construction's (review
    Ad1, delta 2 Ee1)."""
    assert _refused(_fuelled(**entry)).code is code


def _world(docs: WorldDocuments) -> Simulation:
    return Simulation.from_documents(docs, dx_m=0.2, config=T3, needs=no_needs(T3))


def test_a_world_with_fuel_runs_with_its_fuel_in_the_store() -> None:
    """The red gate of ruling (c) (O265; owner, 2026-12-24), flipped: the world's store holds the scene's stick, in
    the region its entry names, and a checkpoint and its restore carry the store as it was (review Wd6)."""
    sim = _world(_fuelled())
    taken = sim.checkpoint().fuel
    assert taken.version == 1
    objects = taken.tables.objects
    assert objects["object_id"].tolist() == [1]
    assert objects["region_id"].tolist() == [world_of(sim).grid.regions["kindling"].id]
    assert taken.tables.nodes["density"].shape[1] == len(taken.components) > 0
    sim.step(())  # no tick writes fuel before `imagine` does (6.0b PR (4))
    after = Simulation.restore(sim.checkpoint(), documents=_fuelled(), tables={}).checkpoint().fuel
    assert after.tables is taken.tables  # shared, read-only: the checkpoint holds the store's own columns
    assert after.version == 1


def test_a_world_whose_scene_has_no_fuel_holds_an_empty_store() -> None:
    fuel = _world(_with(recipes=tuple(read_recipe_documents(RECIPES)))).checkpoint().fuel
    assert (fuel.version, fuel.tables.objects_count) == (0, 0)


def test_a_world_built_twice_holds_the_same_fuel_tables() -> None:
    """Two builds in one process: what the hash-seed test can't see. Six sticks: an unseeded draw orders them alike
    in both builds once in 720, so it is caught all but surely; an order by ``id`` comes out the same in both builds
    about half the time (17 of 30 in-process builds alike, review Dd1), so it is caught only by chance."""
    one, two = (_world(fuelled_documents(SIX_STICKS)).checkpoint().fuel for _ in range(2))
    for table in ("objects", "segments", "nodes"):
        a, b = getattr(one.tables, table), getattr(two.tables, table)
        assert a.keys() == b.keys(), table
        same = [(a[k].shape, a[k].dtype, a[k].tobytes()) == (b[k].shape, b[k].dtype, b[k].tobytes()) for k in a]
        assert all(same), table  # shape too: an empty (0,) and (0, 0) column hold the same bytes (review Eo4)


def test_fuel_overlapping_fuel_refuses_the_world_at_construction() -> None:
    """Fuel against fuel is construction's (§1.3, §1.4), so the shipped path reaches it now that the world owns a
    store: a second stick through the first is refused, and nothing is built."""
    docs = _fuelled()
    assert isinstance(docs.scene, dict)
    first = docs.scene["fuel"][0]
    second = {**first, "region": "kindling_2", "origin_m": [2.1, 1.9, 0.45], "axis": [0, 1, 0]}
    with pytest.raises(Refused) as caught:
        _world(replace(docs, scene={**docs.scene, "fuel": [first, second]}))
    assert caught.value.code is RefusalCode.SPACE_TAKEN
    assert "overlaps fuel object 1" in str(caught.value)  # the stick, not a solid (review To3)


def _forged(fuel: object) -> Checkpoint:
    return replace(_world(_fuelled()).checkpoint(), fuel=cast(FuelSnapshot, fuel))


@pytest.mark.parametrize(
    "forge",
    [
        pytest.param(lambda s: None, id="no store"),
        pytest.param(lambda s: replace(s, limits=replace(s.limits, max_objects=1)), id="limits"),
        pytest.param(lambda s: replace(s, components=s.components[::-1]), id="components"),
    ],
)
def test_a_restore_refuses_a_fuel_store_its_documents_do_not_build(
    forge: Callable[[FuelSnapshot], FuelSnapshot | None],
) -> None:
    """Restore checks the store's shape against the documents' catalogue: present, its world limits, its density
    columns (reviews Wo1, To2, Eo1, Do2). Its tables, counter and version are member 10's (below)."""
    taken = _world(_fuelled()).checkpoint().fuel
    assert len(set(taken.components)) > 1  # so reversing them changes them
    with pytest.raises(Refused, match="fuel store") as caught:
        Simulation.restore(_forged(forge(taken)), documents=_fuelled(), tables={})
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


class _RaisingEq:
    def __eq__(self, other: object) -> bool:
        raise RuntimeError("an __eq__ that raises")

    __hash__ = None  # type: ignore[assignment]


def _raises(self: object, other: object) -> bool:
    raise RuntimeError("a subclass's __eq__ that raises")


# Subclasses of the exact types, each with an __eq__ that raises: `type(x) is` refuses them before any comparison,
# where isinstance would let them through to raise (review Te2).
_HostileLimits = type("_HostileLimits", (WorldLimits,), {"__eq__": _raises, "__hash__": None})
_HostileStr = type("_HostileStr", (str,), {"__eq__": _raises, "__hash__": None})
_HostileTuple = type("_HostileTuple", (tuple,), {"__eq__": _raises, "__hash__": None})


def _limits_raise(self: object) -> WorldLimits:
    raise RuntimeError("a snapshot subclass whose limits raise")


# The property is the class's from the start, so no call changes the class (review Ef1); the dataclass __init__ can't
# set a field a read-only property shadows, so the instance's other fields go in through its __dict__.
_HostileSnapshot = type("_HostileSnapshot", (FuelSnapshot,), {"limits": property(_limits_raise)})


def _hostile_snapshot(snapshot: FuelSnapshot) -> FuelSnapshot:
    """A snapshot subclass whose ``limits`` raise when read, past the snapshot's own fields."""
    out: FuelSnapshot = object.__new__(_HostileSnapshot)
    out.__dict__.update(tables=snapshot.tables, components=snapshot.components, version=snapshot.version)
    return out


def _hostile_limits(limits: WorldLimits) -> WorldLimits:
    return _HostileLimits(**{f.name: getattr(limits, f.name) for f in fields(limits)})  # type: ignore[no-any-return]


@pytest.mark.parametrize(
    "forge",
    [
        pytest.param(lambda s: {"limits": s.limits}, id="a dict"),
        pytest.param(lambda s: object(), id="an object"),
        pytest.param(lambda s: 7, id="an int"),
        pytest.param(lambda s: replace(s, limits=np.zeros(3)), id="limits an array"),
        pytest.param(lambda s: replace(s, limits=_RaisingEq()), id="limits whose eq raises"),
        pytest.param(lambda s: replace(s, components=np.array(s.components)), id="components an array"),
        pytest.param(lambda s: replace(s, components=(np.zeros(2), *s.components[1:])), id="a component an array"),
        pytest.param(lambda s: replace(s, components=list(s.components)), id="components a list"),
        pytest.param(lambda s: replace(s, components=None), id="components None"),
        pytest.param(
            lambda s: replace(s, components=np.array(list(s.components), dtype=object)), id="components an object array"
        ),
        pytest.param(_hostile_snapshot, id="a snapshot subclass"),
        pytest.param(lambda s: replace(s, limits=_hostile_limits(s.limits)), id="a limits subclass"),
        pytest.param(lambda s: replace(s, components=_HostileTuple(s.components)), id="a components subclass"),
        pytest.param(
            lambda s: replace(s, components=(_HostileStr(s.components[0]), *s.components[1:])), id="a str subclass"
        ),
    ],
)
def test_a_restore_refuses_a_fuel_store_of_the_wrong_type_and_never_crashes(
    forge: Callable[[FuelSnapshot], object],
) -> None:
    """Review Td1: a forged snapshot of the wrong type, or with a field of the wrong type, is refused as
    content_mismatch before anything compares it, never an AttributeError or an ambiguous array truth."""
    taken = _world(_fuelled()).checkpoint().fuel
    with pytest.raises(Refused, match="fuel store") as caught:
        Simulation.restore(_forged(forge(taken)), documents=_fuelled(), tables={})
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_the_hostile_snapshot_can_be_built_twice_and_each_reaches_the_check() -> None:
    """Review Ef1: the helper changes no class, so a second build in one process is refused by restore's type check as
    the first is, never by the dataclass's own __init__ before it gets there."""
    taken = _world(_fuelled()).checkpoint().fuel
    for _ in range(2):
        hostile = _hostile_snapshot(taken)
        with pytest.raises(RuntimeError, match="limits raise"):
            _ = hostile.limits
        with pytest.raises(Refused, match="fuel store") as caught:
            Simulation.restore(_forged(hostile), documents=_fuelled(), tables={})
        assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def _column(snapshot: FuelSnapshot, table: str, name: str, edit: Callable[[np.ndarray], None]) -> FuelSnapshot:
    """``snapshot`` with one column of one table changed by ``edit``, on a writable copy."""
    tables = snapshot.tables
    columns = dict(getattr(tables, table))
    column = columns[name].copy()
    edit(column)
    columns[name] = column
    changed: dict[str, Any] = {table: frozen_columns(columns)}
    return replace(snapshot, tables=replace(tables, **changed))


def _bump(column: np.ndarray) -> None:
    column.flat[0] += 1


@pytest.mark.parametrize(
    "forge",
    [
        pytest.param(lambda s: _column(s, "objects", "removed_kg", _bump), id="an object's column"),
        pytest.param(lambda s: _column(s, "objects", "region_id", _bump), id="an object's region"),  # delta DW-1
        pytest.param(lambda s: _column(s, "segments", "area", _bump), id="a segment's column"),
        pytest.param(lambda s: _column(s, "nodes", "t_k", _bump), id="a node's temperature"),
        pytest.param(lambda s: _column(s, "nodes", "density", _bump), id="a node's density"),
        pytest.param(lambda s: replace(s, tables=replace(s.tables, next_object_id=9)), id="the counter"),
        pytest.param(lambda s: replace(s, tables=replace(s.tables, area_m2=s.tables.area_m2 * 2)), id="the surface"),
        pytest.param(lambda s: replace(s, version=s.version + 1), id="the version"),
    ],
)
@pytest.mark.parametrize("with_documents", [False, True], ids=["alone", "with its documents"])
def test_a_restore_refuses_a_fuel_store_its_digests_do_not_hold(
    forge: Callable[[FuelSnapshot], FuelSnapshot], with_documents: bool
) -> None:
    """The digest commit (6.0b; reviews Wd1, Ad3, Wo1): member 10 holds every fuel column, the object counter, the
    fuel surface and the store's version, so a checkpoint whose store was changed after its digests were taken is
    refused, with or without its documents, before anything is adopted. Each forge here passed restore before raw-4.
    """
    taken = _world(_fuelled()).checkpoint().fuel
    assert (taken.version, taken.tables.objects_count) == (1, 1)  # construction's one commit, one stick
    checkpoint = _forged(forge(taken))
    with pytest.raises(ValueError, match="does not match its digests"):
        Simulation.restore(checkpoint, documents=_fuelled() if with_documents else None, tables={})
    # the same checkpoint, unforged, restores
    assert Simulation.restore(_forged(taken), tables={}).tick == checkpoint.tick


@pytest.mark.parametrize("fuel", [None, {"tables": None}], ids=["none", "a dict"])
def test_a_restore_without_documents_refuses_a_checkpoint_with_no_fuel_store(fuel: object) -> None:
    """Every world holds a store (O290), so a checkpoint without one is no world's (review Wd2), refused before
    anything reads it even when no documents are given to check it against."""
    with pytest.raises(TypeError, match="a FuelSnapshot"):
        Simulation.restore(_forged(fuel), tables={})


@pytest.mark.parametrize("members", [None, []], ids=["none", "a list"])
def test_a_restore_refuses_a_checkpoint_whose_digests_are_not_a_tuple(members: object) -> None:
    """Review Tx2: with no digests, restore adopted any state as an authored world, unchecked, so every forge member 10
    refuses passed; a checkpoint's digests are a tuple, or it is refused before anything is built."""
    forged = replace(_world(_fuelled()).checkpoint(), members=cast(tuple[Member, ...], members))
    with pytest.raises(TypeError, match="members are a tuple of digests"):
        Simulation.restore(forged, tables={})


@pytest.mark.parametrize("tables", [None, {}], ids=["none", "a dict"])
@pytest.mark.parametrize("with_documents", [False, True], ids=["alone", "with its documents"])
def test_a_restore_refuses_a_fuel_snapshot_whose_tables_are_not_tables(tables: object, with_documents: bool) -> None:
    """Review Tr4: member 10 can check only columns it can read, so a snapshot whose tables are of another type is
    refused as a TypeError before the store is built. Tables of the right type with malformed columns wait for step
    9's loader, which builds them through their schema (delta review, Tr4)."""
    forged = replace(_world(_fuelled()).checkpoint().fuel, tables=cast(Tables, tables))
    with pytest.raises(TypeError, match="a FuelSnapshot of Tables, got a FuelSnapshot of"):
        Simulation.restore(_forged(forged), documents=_fuelled() if with_documents else None, tables={})


@pytest.mark.parametrize(
    ("surface", "refusal", "match"),
    [
        pytest.param(str, ValueError, "does not match its digests", id="as text"),
        pytest.param(np.float64, TypeError, "no form for a float64", id="a numpy float"),
    ],
)
def test_a_restore_refuses_a_fuel_surface_of_another_type_that_holds_the_same_value(
    surface: Callable[[float], object], refusal: type[Exception], match: str
) -> None:
    """Review Tr2: member 10 hashes the surface as held, so one of another type that converts to the same float is
    no longer taken for it: text hashes as text, and a numpy scalar has no form in a record row."""
    taken = _world(_fuelled()).checkpoint().fuel
    forged = replace(taken, tables=replace(taken.tables, area_m2=cast(float, surface(taken.tables.area_m2))))
    with pytest.raises(refusal, match=match):
        Simulation.restore(_forged(forged), tables={})


# -- O286 (owner, 2026-12-24): a citation is no part of a world's identity, a value is -------------------------------


def _cite(path: tuple[Any, ...]) -> Any:
    def edit(doc: dict[str, Any]) -> None:
        *parents, last = path
        for key in parents:
            doc = doc[key]
        doc[last] = "a corrected citation (O286)"

    return edit


_CITATIONS = {
    "archetypes": (lambda d: d.archetypes["human"], _cite(("provenance", "mass_kg", "source")), ("mass_kg",), 80.0),
    "tissue": (lambda d: d.tissue, _cite(("provenance", "air_k", "source")), ("air_k",), 290.0),
    "depths": (lambda d: d.archetypes["human"], _cite(("sites", "provenance", "skin[*].depths_m", "source")),
               ("sites", "skin", 0, "depths_m"), [0.0001, 0.0021, 0.0122]),
    "chemistry": (lambda d: d.chemistry, _cite(("cutoff", "provenance", "margin_k", "source")),
                  ("cutoff", "margin_k"), 4.0),
}  # fmt: skip
_ENTRY = {
    "archetypes": "body archetype",
    "depths": "body archetype",
    "tissue": "tissue reservoir",
    "chemistry": "chemistry",
}


def _edited(name: str, edit: Any) -> WorldDocuments:
    docs = copy.deepcopy(documents())
    edit(_CITATIONS[name][0](docs))
    return docs


@pytest.mark.parametrize("name", sorted(_CITATIONS))
def test_a_citation_edit_leaves_a_worlds_identity_unchanged(name):
    """O286: a source string corrected names the same world, so no recorded log is refused for it (boundaries.md
    §6.3), at the top level, in a nested record, in a per-value one and in a path-keyed one (O287). Plant: digest
    the documents as read, with their provenance (red: each case names its document)."""
    assert build(_edited(name, _CITATIONS[name][1])).identity == build(documents()).identity


@pytest.mark.parametrize("name", sorted(_CITATIONS))
def test_a_value_edit_names_a_different_world(name):
    """O286's other half: the value the citation is for still names its world, by its document's logical name."""
    *parents, last = _CITATIONS[name][2]

    def edit(doc: Any) -> None:
        for key in parents:
            doc = doc[key]
        doc[last] = _CITATIONS[name][3]

    edited = build(_edited(name, edit)).identity
    assert edited.differences(build(documents()).identity) == [_ENTRY[name]]


def test_a_citation_edit_in_a_recipe_leaves_the_set_s_identity_unchanged_and_a_value_edit_moves_it():
    """O286 for a set read in order (``_set_entry``'s list branch, delta 1 Executor SF-1): a recipe's corrected source
    names the same world, its value a different one. Plant: digest the list as read (red: the citation moves it)."""
    recipes = read_recipe_documents(RECIPES)
    forward = build(_with(recipes=recipes)).identity
    cited = copy.deepcopy(recipes[0])
    assert isinstance(cited, dict)
    cited["provenance"]["void_fraction"]["source"] = "a corrected citation (O286)"
    assert build(_with(recipes=(cited, *recipes[1:]))).identity == forward
    valued = copy.deepcopy(recipes[0])
    assert isinstance(valued, dict)
    valued["void_fraction"], valued["bulk_density_kg_m3"] = 0.5, 750.0  # from 0.6 and 600: its parts' density 1500
    assert build(_with(recipes=(valued, *recipes[1:]))).identity.differences(forward) == ["recipe"]


def test_a_citation_edit_leaves_the_need_registry_unchanged_and_a_value_edit_moves_it():
    """O286 for the need files: the header's registry digest is over `NeedRegistry.document`, which carries no
    provenance (`need_files._values`)."""
    from simcore.core import inputs  # noqa: PLC0415  # the registry is the needs gate's, not the world build's

    shipped: Any = read_yaml(ROOT / "data" / "needs" / "warmth.yaml")
    cited, valued = copy.deepcopy(shipped), copy.deepcopy(shipped)
    cited["params"]["passive_conductance"]["provenance"]["value"]["source"] = "a corrected citation (O286)"
    valued["params"]["passive_conductance"]["value"] = 5.0
    document = inputs.needs({"warmth": shipped}, tick_us=T3.tick_us).document()
    assert inputs.needs({"warmth": cited}, tick_us=T3.tick_us).document() == document
    assert inputs.needs({"warmth": valued}, tick_us=T3.tick_us).document() != document
