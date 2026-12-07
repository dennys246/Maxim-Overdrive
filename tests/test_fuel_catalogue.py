"""Fire's data (step 6.0a; fire_solid §5.1): the chemistry file's own rules, the recipe files', the loaders, and the
catalogue's six cross-file refusals, each tested at its gate. The fixtures are synthetic (tests/fixtures/fire/)."""

from __future__ import annotations

import copy
import functools
import math
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

from maxim_overdrive import data
from simcore.adapters import loaders
from simcore.adapters.loaders import load_chemistry, load_recipes, load_world_limits
from simcore.core import chemistry as chem
from simcore.core.chemistry import (
    CHEMISTRY,
    COMPONENT,
    Amounts,
    Chemistry,
    Component,
    Element,
    Reaction,
    Species,
    checked,
    dangling,
    duplicate_ids,
    sums_to_one,
)
from simcore.core.fuel_catalogue import RECIPE, FuelCatalogue, Interval, Recipe
from simcore.core.limits import WORLD_LIMITS, WorldLimits
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Citation, Field, Real, Schema, Text

FIRE = Path(__file__).parent / "fixtures" / "fire"
DATA = Path(__file__).resolve().parents[1] / "data"


def _doc(rel: str) -> dict[str, Any]:
    loaded: dict[str, Any] = yaml.safe_load((FIRE / rel).read_text())
    return loaded


CHEM_DOC = _doc("chemistry.yaml")
RECIPE_DOCS = (_doc("recipes/a_stick.yaml"), _doc("recipes/b_board.yaml"))


def _chemistry(edit: Callable[[dict[str, Any]], None] | None = None) -> Chemistry:
    doc = copy.deepcopy(CHEM_DOC)
    if edit:
        edit(doc)
    return Chemistry.from_document(CHEMISTRY.read(doc, "chemistry"))


def _recipe(doc: dict[str, Any]) -> Recipe:
    return Recipe.from_document(RECIPE.read(doc, "recipe"))


def _catalogue(
    edit_recipes: Callable[[list[dict[str, Any]]], None] | None = None,
    *,
    chemistry: Chemistry | None = None,
    limits: WorldLimits | None = None,
) -> FuelCatalogue:
    docs = [copy.deepcopy(d) for d in RECIPE_DOCS]
    if edit_recipes:
        edit_recipes(docs)
    recipes = tuple(_recipe(d) for d in docs)
    return FuelCatalogue(data.materials(), chemistry or _chemistry(), recipes, limits or data.world_limits())


def _refused(code: RefusalCode, build: Callable[[], object], match: str | None = None) -> Refused:
    with pytest.raises(Refused, match=match) as caught:
        build()
    assert caught.value.code is code, str(caught.value)
    return caught.value


# -- the shipped data and the fixtures load ----------------------------------------------------------------------------


def test_the_shipped_fuel_data_loads_into_an_empty_catalogue():
    catalogue = data.fuel_catalogue()
    assert catalogue.recipes == ()
    assert not catalogue.chemistry.components
    assert not catalogue.chemistry.reactions
    assert catalogue.limits == load_world_limits(DATA / "world" / "limits.yaml")
    assert catalogue.limits.max_padded_nodes == 480_000  # fire_solid §1.3's table


def test_the_fixture_catalogue_loads_recipes_in_sorted_path_order_with_their_files_ids():
    catalogue = FuelCatalogue(
        data.materials(), load_chemistry(FIRE / "chemistry.yaml"), load_recipes(FIRE / "recipes"), data.world_limits()
    )
    assert [(r.name, r.id) for r in catalogue.recipes] == [("stick_like", 1), ("board_like", 2)]
    assert set(catalogue.by_name) == {"stick_like", "board_like"}
    assert set(catalogue.by_name["board_like"].admitted) == {"slab"}
    assert catalogue.chemistry.components["cellulose_like"].has_composition
    assert not catalogue.chemistry.components["wax_like"].has_composition


def test_recipe_files_load_by_name_whatever_order_the_directory_lists_them(tmp_path, monkeypatch):
    for name in ("b_board.yaml", "a_stick.yaml"):
        (tmp_path / name).write_text((FIRE / "recipes" / name).read_text())
    real = os.listdir
    monkeypatch.setattr("os.listdir", lambda p: sorted(real(p), reverse=True))
    assert [r.name for r in load_recipes(tmp_path)] == ["stick_like", "board_like"]


@pytest.mark.parametrize("name", ["notes.txt", ".DS_Store", "a b.yaml"])
def test_a_recipe_directory_refuses_anything_but_recipe_files(tmp_path, name):
    (tmp_path / name).write_text("version: 0\n")
    _refused(RefusalCode.BAD_NAME, lambda: load_recipes(tmp_path), "not a recipe file")


def test_a_recipe_directory_that_is_missing_or_a_file_is_refused(tmp_path):
    with pytest.raises(FileNotFoundError, match="no such directory"):
        load_recipes(tmp_path / "missing")
    (tmp_path / "file.yaml").write_text("version: 0\n")
    _refused(RefusalCode.BAD_SHAPE, lambda: load_recipes(tmp_path / "file.yaml"), "not a directory")


def test_a_recipe_directory_is_counted_before_any_file_is_read(tmp_path, monkeypatch):
    for name in ("a.yaml", "b.yaml"):
        (tmp_path / name).write_text("not: [valid")  # never read: the count refuses first
    monkeypatch.setattr(loaders, "MAX_RECIPES", 1)
    _refused(RefusalCode.OVER_BUDGET, lambda: load_recipes(tmp_path), "more than 1 entries")


def test_a_recipe_file_that_is_a_directory_is_refused(tmp_path):
    (tmp_path / "x.yaml").mkdir()
    _refused(RefusalCode.BAD_SHAPE, lambda: load_recipes(tmp_path), "not a regular file")


# -- chemistry: the file's own rules (fire_model §9.1, v0's structural part) ----------------------------------------


def test_a_reaction_on_a_name_that_is_no_component_dangles():
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["reactant"] = "volatiles_like"  # a species, not a component

    error = _refused(RefusalCode.DANGLING_REFERENCE, lambda: _chemistry(edit), "reactant names")
    assert error.field == "reactant"


def test_a_yield_that_names_nothing_dangles():
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["yields"] = {"char_like": 0.25, "smoke_like": 0.75}

    assert _refused(RefusalCode.DANGLING_REFERENCE, lambda: _chemistry(edit)).field == "yields"


@pytest.mark.parametrize("order", [("char_like", "volatiles_like"), ("volatiles_like", "char_like")])
def test_yields_that_miss_one_by_more_than_the_tolerance_are_refused_in_either_order(order):
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["yields"] = {order[0]: 0.25, order[1]: 0.75 + 1e-11}

    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(edit), "sum to 1").field == "yields"


@pytest.mark.parametrize("order", [("a", "b", "c"), ("c", "b", "a")])
def test_a_sum_within_the_tolerance_passes_and_is_one_number_in_either_order(order):
    # 0.1 + 0.2 + 0.7 isn't 1.0 in floating point summed left to right, but fsum in key order is one number
    amounts = dict(zip(order, (0.1, 0.2, 0.7), strict=True))
    sums_to_one(amounts, "x", "yields")
    with pytest.raises(Refused, match="sum to 1"):
        sums_to_one({**amounts, "d": 2 * chem.SUM_TOLERANCE}, "x", "yields")


def test_a_reacting_component_needs_a_composition():
    def edit(doc: dict[str, Any]) -> None:
        del doc["components"]["cellulose_like"]["formula"]

    assert _refused(RefusalCode.MISSING_FIELD, lambda: _chemistry(edit), "needs a formula").field == "formula"


def test_a_component_gives_a_formula_or_mass_fractions_never_both():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["cellulose_like"]["mass_fractions"] = {"C": 0.5, "O": 0.5}

    _refused(RefusalCode.BAD_SHAPE, lambda: _chemistry(edit), "not both")


def test_mass_fractions_sum_to_one():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["char_like"]["mass_fractions"] = {"C": 0.9, "O": 0.09}

    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(edit)).field == "mass_fractions"


@pytest.mark.parametrize("table", ["components", "species"])
def test_two_entries_with_one_id_are_refused(table):
    def edit(doc: dict[str, Any]) -> None:
        first, second = list(doc[table])[:2]
        doc[table][second]["id"] = doc[table][first]["id"]

    _refused(RefusalCode.DUPLICATE_ID, lambda: _chemistry(edit), "share id")


def test_a_retired_id_is_never_reused():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["wax_like"]["id"] = 7  # old_resin's

    _refused(RefusalCode.DUPLICATE_ID, lambda: _chemistry(edit), "retired from old_resin")


def test_a_name_that_is_both_a_component_and_a_species_is_refused():
    def edit(doc: dict[str, Any]) -> None:
        doc["species"]["wax_like"] = {"id": 9}

    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _chemistry(edit), "both a component and a species")


@pytest.mark.parametrize("key", ["transitions", "ramps"])
def test_chemistry_v1s_keys_are_reserved_not_unknown(key):
    _refused(RefusalCode.UNKNOWN_FIELD, lambda: _chemistry(lambda d: d.update({key: {}})), "chemistry v1")


def test_a_component_built_by_hand_meets_the_files_rules():
    source = {"tag": "engineering", "source": "x"}
    ok = Component("x", 4, 900.0, {"density_kg_m3": source})
    assert ok.density_kg_m3 == 900.0
    assert ok.formula is None
    _refused(RefusalCode.OUT_OF_RANGE, lambda: Component("x", 4, 0.0, {"density_kg_m3": source}))
    _refused(RefusalCode.MISSING_FIELD, lambda: Component("x", 4, 900.0, {}))
    _refused(RefusalCode.BAD_SHAPE, lambda: Species("x", 4, formula="C6"))  # type: ignore[arg-type]
    good = {k: source for k in ("a_per_s", "e_j_mol", "n", "t_cut_k", "heat_of_reaction_j_kg")}
    _refused(RefusalCode.OUT_OF_RANGE, lambda: Reaction("r", "x", 0.0, 1.0, 1.0, 400.0, 0.0, {"x": 1.0}, good))
    assert Reaction("r", "x", 1.0, 1.0, 1.0, 400.0, 0.0, {"x": 1.0}, good).yields == {"x": 1.0}


# -- provenance on schema.Field (fire_model §9.1; tile §5.1) ----------------------------------------------------------


def test_a_value_from_memory_is_refused():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["wax_like"]["provenance"]["density_kg_m3"]["tag"] = "memory"

    _refused(RefusalCode.UNKNOWN_KIND, lambda: _chemistry(edit), "must be one of")


def test_a_value_without_its_provenance_is_refused():
    def edit(doc: dict[str, Any]) -> None:
        del doc["reactions"]["pyrolysis_like"]["provenance"]["t_cut_k"]

    _refused(RefusalCode.MISSING_FIELD, lambda: _chemistry(edit), "t_cut_k")


def test_provenance_is_the_schemas_own_field_and_only_for_required_fields():
    assert COMPONENT.by_name["provenance"].required
    assert set(COMPONENT.by_name["provenance"].convert.schema.by_name) == {"density_kg_m3"}  # type: ignore[attr-defined]
    with pytest.raises(TypeError, match="required fields only"):
        Schema((Field("x", Real(), required=False, provenance=True),))
    with pytest.raises(TypeError, match="schema's own field"):
        Schema((Field("x", Real(), provenance=True), Field("provenance", Text())))


@pytest.mark.parametrize("value", ["A handbook (2003), Table 3", "Société, Année 2003: §3 [p. 12]"])
def test_a_citation_takes_punctuation_and_any_printable_script(value):
    assert Citation().convert(value, "source") == value


# -- the recipe's own rules -------------------------------------------------------------------------------------------


def test_a_recipes_component_fractions_sum_to_one():
    doc = copy.deepcopy(RECIPE_DOCS[1])
    doc["components"]["char_like"] = 0.3
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _recipe(doc)).field == "components"


def test_a_recipe_is_never_all_void():
    doc = {**copy.deepcopy(RECIPE_DOCS[0]), "void_fraction": 1.0}
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _recipe(doc), "below 1").field == "void_fraction"


def test_a_recipe_admits_a_kind():
    doc = {**copy.deepcopy(RECIPE_DOCS[0]), "kinds": {}}
    assert _refused(RefusalCode.MISSING_FIELD, lambda: _recipe(doc), "admit a rod or a slab").field == "kinds"


# -- the catalogue's six refusals (fire_solid §5.1) -------------------------------------------------------------------


@pytest.mark.parametrize(
    ("where", "name"),
    [("components", "concrete_like"), ("loadings", "paraffin_like")],
)
def test_dangling_reference_a_recipe_naming_no_component(where, name):
    def edit(docs: list[dict[str, Any]]) -> None:
        moved = docs[1][where].pop(next(iter(docs[1][where])))
        docs[1][where] = {**docs[1][where], name: moved}

    assert _refused(RefusalCode.DANGLING_REFERENCE, lambda: _catalogue(edit)).field == where


def test_dangling_reference_a_variant_on_a_loading_the_recipe_lacks():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["variants"]["wax_loading"]["loading"] = "cellulose_like"

    assert _refused(RefusalCode.DANGLING_REFERENCE, lambda: _catalogue(edit)).field == "loading"


@pytest.mark.parametrize("name", ["wood", "WOOD", "cellulose_like", "volatiles_like"])
def test_name_in_two_namespaces_a_recipe_named_like_a_material_component_or_species(name):
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[0]["name"] = name

    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _catalogue(edit), "is both a")


def test_name_in_two_namespaces_a_component_named_like_a_material():
    chemistry = _chemistry(lambda d: d["components"].update({"steel": d["components"].pop("wax_like")}))
    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _catalogue(chemistry=chemistry), "both a material and a")


def test_two_recipes_with_one_name_is_a_taken_name():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["name"] = docs[0]["name"]

    _refused(RefusalCode.NAME_TAKEN, lambda: _catalogue(edit), "two recipes")


def test_duplicate_id_two_recipes_or_a_retired_one():
    def same(docs: list[dict[str, Any]]) -> None:
        docs[1]["id"] = docs[0]["id"]

    def retired(docs: list[dict[str, Any]]) -> None:
        docs[1]["id"] = 9  # old_crate's

    _refused(RefusalCode.DUPLICATE_ID, lambda: _catalogue(same), "share id")
    _refused(RefusalCode.DUPLICATE_ID, lambda: _catalogue(retired), "retired from old_crate")


@pytest.mark.parametrize(
    ("bounds", "match"),
    [((10.0, 5.0, 50.0), "min <= default <= max"), ((0.0, 200.0, 300.0), "min <= default <= max")],
)
def test_variant_bounds_min_above_max_or_a_default_outside(bounds, match):
    lo, hi, default = bounds

    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["variants"]["wax_loading"].update(min_kg_m3=lo, max_kg_m3=hi, default_kg_m3=default)

    _refused(RefusalCode.VARIANT_BOUNDS, lambda: _catalogue(edit), match)


def test_variant_bounds_two_variants_on_one_loading():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["variants"]["more_wax"] = dict(docs[1]["variants"]["wax_loading"])

    _refused(RefusalCode.VARIANT_BOUNDS, lambda: _catalogue(edit), "both set wax_like")


def test_variant_bounds_a_non_finite_bound_is_refused_by_its_fields_rule():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["variants"]["wax_loading"]["max_kg_m3"] = math.inf

    _refused(RefusalCode.NOT_FINITE, lambda: _catalogue(edit))


def _limits(**change: float) -> WorldLimits:
    return WorldLimits(**{**data.world_limits().__dict__, **change})


@pytest.mark.parametrize(
    ("change", "kind"),
    [
        ({"max_segments": 49}, "rod"),  # the stick's longest rod: 1.0 m in 0.02 m strips is 50
        ({"max_padded_nodes": 1199}, "rod"),  # 50 segments x 2 parts x 12 nodes
        ({"max_surface_m2": 0.12}, "rod"),  # 2 pi 0.02 m x 1.0 m is 0.1257 m2
        ({"max_surface_m2": 0.9}, "slab"),  # the board's largest slab: 2.0 m x 0.5 m
    ],
)
def test_range_exceeds_limits_a_recipes_largest_object_past_a_world_limit(change, kind):
    error = _refused(RefusalCode.RANGE_EXCEEDS_LIMITS, lambda: _catalogue(limits=_limits(**change)), f"largest {kind}")
    assert error.field == "kinds"


def test_range_exceeds_limits_holds_at_the_limit_itself():
    # the board's largest slab is the larger: 100 segments, 2,400 padded nodes, 1.0 m2
    _catalogue(limits=_limits(max_segments=100, max_padded_nodes=2400, max_surface_m2=1.0))


def test_range_exceeds_limits_a_slab_recipe_admitting_two_millimetres():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["kinds"]["slab"]["thickness_m"] = [0.002, 0.05]

    _refused(RefusalCode.RANGE_EXCEEDS_LIMITS, lambda: _catalogue(edit), "0.002 m thick or thinner")
    docs = [copy.deepcopy(d) for d in RECIPE_DOCS]
    docs[1]["kinds"]["slab"]["thickness_m"] = [0.0021, 0.05]
    FuelCatalogue(data.materials(), _chemistry(), tuple(_recipe(d) for d in docs), data.world_limits())


def test_a_segment_length_must_be_whole_micrometres():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[0]["segment_class"]["length_m"] = 0.0200004

    _refused(RefusalCode.OUT_OF_RANGE, lambda: _catalogue(edit), "whole number of micrometres")


def test_joint_loading_a_bulk_density_its_parts_dont_give():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["bulk_density_kg_m3"] = 775.8620689655172 * (1 + 2e-6)

    error = _refused(RefusalCode.JOINT_LOADING, lambda: _catalogue(edit), "its parts give")
    assert error.field == "bulk_density_kg_m3"
    docs = [copy.deepcopy(d) for d in RECIPE_DOCS]
    docs[1]["bulk_density_kg_m3"] = 775.862  # six significant figures: within the tolerance
    FuelCatalogue(data.materials(), _chemistry(), tuple(_recipe(d) for d in docs), data.world_limits())


def test_joint_loading_past_the_void_at_a_corner_only():
    # Two variants: each alone fits the 0.5 void at its max, both at their max don't. Only the max-max corner fails.
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["loadings"] = {"wax_like": 50.0, "char_like": 100.0}
        docs[1]["variants"] = {
            "wax_loading": {"loading": "wax_like", "min_kg_m3": 0.0, "max_kg_m3": 300.0, "default_kg_m3": 50.0},
            "char_loading": {"loading": "char_like", "min_kg_m3": 0.0, "max_kg_m3": 360.0, "default_kg_m3": 100.0},
        }

    # wax 300/900 = 0.333, char 360/1800 = 0.2: 0.533 > 0.5 together; with the other at its min, each fits
    error = _refused(RefusalCode.JOINT_LOADING, lambda: _catalogue(edit), "of a 0.5 void")
    assert error.field == "loadings"


def test_joint_loading_fixed_loadings_past_the_void():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["loadings"] = {"wax_like": 460.0}  # 0.511 of the void
        docs[1]["variants"] = {}

    _refused(RefusalCode.JOINT_LOADING, lambda: _catalogue(edit))


# -- the world limits and the converters ------------------------------------------------------------------------------


def test_the_world_limits_reserve_structures_section():
    doc = {**yaml.safe_load((DATA / "world" / "limits.yaml").read_text()), "structure": {}}
    _refused(RefusalCode.UNKNOWN_FIELD, lambda: WORLD_LIMITS.read(doc, "limits"), "S1")


def test_world_limits_built_by_hand_meet_the_files_rules():
    _refused(RefusalCode.NOT_INT, lambda: _limits(max_objects=2.5))
    _refused(RefusalCode.OUT_OF_RANGE, lambda: _limits(max_surface_m2=0.0))


def test_the_converters_refuse_what_they_list_and_return_what_they_read():
    assert Element().convert("Cl", "x") == "Cl"
    amounts = Amounts(Text(), Real(lo=0.0))
    assert list(amounts.convert({"b": 1.0, "a": 2.0}, "x")) == ["a", "b"]  # key-sorted, so one order everywhere
    _refused(RefusalCode.OVER_BUDGET, lambda: Amounts(Text(), Real(), max_items=1).convert({"a": 1, "b": 2}, "x"))
    assert Interval(bound=2.0).convert([0.5, 2.0], "x") == (0.5, 2.0)
    for converter in (Element(), amounts, Interval(), Citation()):
        for value, code in converter.bad:
            _refused(code, functools.partial(converter.convert, value, "x"))


def test_the_shared_helpers_name_what_they_refuse():
    _refused(RefusalCode.DUPLICATE_ID, lambda: duplicate_ids({"a": 1, "b": 1}, {}, "t"), "a and b share id 1")
    assert dangling("r", "yields", "x", "species").field == "yields"

    class _Box:
        def __init__(self) -> None:
            self.x = "2.0"

    with pytest.raises(Refused):
        checked(
            _Box(), Schema((Field("x", Real()),)), "box", {"x": "2.0"}
        )  # a hand-built value meets the schema's rule
