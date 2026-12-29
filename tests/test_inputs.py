"""A world's inputs (`simcore.core.inputs`; boundaries.md §6.3): each document read by its format inside the core, the
fuel tables judged together, the bodies' content built and checked against the scene, and the identity a log's header
records of them. A gate: every rejection path."""

from __future__ import annotations

import copy
from dataclasses import replace
from typing import Any, cast

import pytest

from simcore.adapters.loaders import read_recipe_documents, read_yaml
from simcore.core.config import T3
from simcore.core.inputs import Entry, Identity, WorldDocuments, WorldInputs
from simcore.core.inputs import build as build_at
from simcore.core.refusals import RefusalCode, Refused
from tests._log import ROOT, documents, start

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
