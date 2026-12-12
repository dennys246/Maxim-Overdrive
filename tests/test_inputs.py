"""A world's inputs (`simcore.core.inputs`; boundaries.md §6.3): each document read by its format inside the core, the
fuel tables judged together, and the identity a log's header records of them. A gate: every rejection path."""

from __future__ import annotations

import copy
from dataclasses import replace
from typing import Any

import pytest

from simcore.adapters.loaders import read_recipe_documents, read_yaml
from simcore.core.inputs import Entry, Identity, WorldDocuments, WorldInputs, build
from simcore.core.refusals import RefusalCode, Refused
from tests._log import ROOT, documents, start

FIRE = ROOT / "tests" / "fixtures" / "fire"
RECIPES = FIRE / "recipes"


def _with(**changes: object) -> WorldDocuments:
    """The alley's documents with the synthetic fire fixture's chemistry, which its recipes name (the shipped
    chemistry is empty until content arrives)."""
    return replace(documents(), chemistry=read_yaml(FIRE / "chemistry.yaml"), **changes)  # type: ignore[arg-type]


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
        "material table", "chemistry", "world limits", "action limits", "recipe",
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


@pytest.mark.parametrize("field", ["scene", "materials", "chemistry", "world_limits", "actions"])
def test_each_document_is_refused_at_a_version_its_format_does_not_know(field):
    docs = documents()
    changed: dict[str, Any] = {field: _versioned(getattr(docs, field), 99)}
    refused = _refused(replace(docs, **changed))
    assert refused.code is RefusalCode.BAD_VERSION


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
