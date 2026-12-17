"""Fire's data (step 6.0a; fire_solid §5.1): the chemistry file's own rules, the recipe files', the loaders, and the
catalogue's six cross-file refusals, each tested at its gate. The fixtures are synthetic (tests/fixtures/fire/)."""

from __future__ import annotations

import copy
import dataclasses
import functools
import math
import os
from collections.abc import Callable, Mapping
from functools import partial
from pathlib import Path
from typing import Any

import pytest
import yaml

from maxim_overdrive import data
from simcore.adapters import loaders
from simcore.adapters.loaders import load_chemistry, load_recipes, load_world_limits
from simcore.core import chemistry as chem
from simcore.core import fuel_fields
from simcore.core.chemistry import CHEMISTRY, COMPONENT, REACTION, Chemistry, Component, Cutoff, Reaction, Species
from simcore.core.fuel_catalogue import (
    DEPTH,
    KINDS,
    RECIPE,
    TRUNCATION_WINDOW_S,
    FuelCatalogue,
    Interval,
    Recipe,
    Variant,
    bulk_tolerance,
    first_node_m,
    node_reach_m,
)
from simcore.core.fuel_feeds import Feeds
from simcore.core.fuel_fields import (
    PROVENANCE,
    Amounts,
    Citation,
    Element,
    checked,
    dangling,
    duplicate_ids,
    names_once,
    sums_to_one,
)
from simcore.core.limits import WORLD_LIMITS, WorldLimits
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Real, Schema, Text

FIRE = Path(__file__).parent / "fixtures" / "fire"
DATA = Path(__file__).resolve().parents[1] / "data"


# What a hand-built component must carry since chemistry v1 (fire_solid §4.1): constant properties, cited
_SOURCE = {"tag": "engineering", "source": "synthetic test fixture"}
THERMAL: dict[str, Any] = {
    "conductivity": {"value": 0.2, "provenance": {"value": _SOURCE}},
    "specific_heat": {"value": 1500.0, "provenance": {"value": _SOURCE}},
    "emissivity": 0.9,
    "absorption_coefficient_per_m": 5e4,
}
SOLVED: dict[str, Any] = {"composition": {"kind": "solved"}}
# a species' specific heat, as the fixture's species cite theirs
_C: dict[str, Any] = {
    "value": 1500.0,
    "provenance": {"value": {"tag": "engineering", "source": "synthetic test fixture"}},
}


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


def _largest(recipe: Recipe, loadings: Mapping[str, float], chemistry: Chemistry) -> Mapping[str, float]:
    return Feeds.of(chemistry).largest(recipe.components, recipe.bulk_density_kg_m3, loadings)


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
    assert catalogue.chemistry.components["cellulose_like"].composition["kind"] == "formula"
    assert catalogue.chemistry.components["wax_liquid_like"].composition["kind"] == "solved"


def test_recipe_files_load_by_name_whatever_order_the_directory_lists_them(tmp_path, monkeypatch):
    for name in ("b_board.yaml", "a_stick.yaml"):
        (tmp_path / name).write_text((FIRE / "recipes" / name).read_text())
    real = os.scandir

    class _Reversed:  # the directory lists its entries in reverse name order (delta Executor S3)
        def __init__(self, path: Path) -> None:
            with real(path) as listing:
                self.entries = sorted(listing, key=lambda e: e.name, reverse=True)

        def __enter__(self) -> list[os.DirEntry[str]]:
            return self.entries

        def __exit__(self, *_: object) -> None:
            return None

    monkeypatch.setattr("os.scandir", _Reversed)
    assert [r.name for r in load_recipes(tmp_path)] == ["stick_like", "board_like"]


@pytest.mark.parametrize("name", ["notes.txt", ".DS_Store", "a b.yaml"])
def test_a_recipe_directory_refuses_anything_but_recipe_files(tmp_path, name):
    (tmp_path / name).write_text("version: 0\n")
    _refused(RefusalCode.BAD_NAME, lambda: load_recipes(tmp_path), "not a recipe file")


def test_a_recipe_directory_that_is_missing_or_a_file_is_refused(tmp_path):
    with pytest.raises(FileNotFoundError, match="no such directory"):
        load_recipes(tmp_path / "missing")
    (tmp_path / "file.yaml").write_text("version: 0\n")
    _refused(RefusalCode.BAD_SHAPE, lambda: load_recipes(tmp_path / "file.yaml"), "can.t be listed")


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
        doc["reactions"]["pyrolysis_like"]["reactant"] = "vapour_like"  # a species, not a component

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
        sums_to_one({**amounts, "d": 2 * fuel_fields.SUM_TOLERANCE}, "x", "yields")


@pytest.mark.parametrize("table", ["components", "species"])
def test_every_entry_writes_its_composition_even_when_it_is_solved(table):
    def edit(doc: dict[str, Any]) -> None:
        del doc[table][next(iter(doc[table]))]["composition"]

    _refused(RefusalCode.MISSING_FIELD, lambda: _chemistry(edit), "composition")


def test_a_composition_is_a_formula_or_mass_fractions_never_both():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["cellulose_like"]["composition"]["fractions"] = {"C": 0.5, "O": 0.5}

    _refused(RefusalCode.UNKNOWN_FIELD, lambda: _chemistry(edit), "fractions")


@pytest.mark.parametrize("table", ["components", "species"])
def test_mass_fractions_sum_to_one(table):
    def edit(doc: dict[str, Any]) -> None:
        entry = next(iter(doc[table].values()))
        entry["composition"] = {"kind": "mass_fractions", "fractions": {"C": 0.9, "O": 0.09}, "provenance": {}}
        entry["composition"]["provenance"]["fractions"] = {"tag": "engineering", "source": "x"}

    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(edit), "sum to 1").field == "composition"


@pytest.mark.parametrize("table", ["components", "species"])
def test_two_entries_with_one_id_are_refused(table):
    def edit(doc: dict[str, Any]) -> None:
        first, second = list(doc[table])[:2]
        doc[table][second]["id"] = doc[table][first]["id"]

    _refused(RefusalCode.DUPLICATE_ID, lambda: _chemistry(edit), "takes id")


def test_a_retired_id_is_never_reused():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["wax_like"]["id"] = 7  # old_resin's

    _refused(RefusalCode.DUPLICATE_ID, lambda: _chemistry(edit), "retired old_resin")


def test_a_name_that_is_both_a_component_and_a_species_is_refused():
    def edit(doc: dict[str, Any]) -> None:
        doc["species"]["wax_like"] = {"id": 9, "composition": {"kind": "solved"}, "specific_heat": _C}

    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _chemistry(edit), "are one name")


@pytest.mark.parametrize("key", ["transitions", "ramps"])
def test_chemistry_v1s_tables_are_written_even_when_empty(key):
    _refused(RefusalCode.MISSING_FIELD, lambda: _chemistry(lambda d: d.pop(key)))


def test_a_component_built_by_hand_meets_the_files_rules():
    source = {"tag": "engineering", "source": "x"}
    cited = {"density_kg_m3": source, "emissivity": source, "absorption_coefficient_per_m": source}
    ok = Component("x", 4, 900.0, cited, **SOLVED, **THERMAL)
    assert ok.density_kg_m3 == 900.0
    assert ok.composition["kind"] == "solved"
    _refused(RefusalCode.OUT_OF_RANGE, lambda: Component("x", 4, 0.0, cited, **SOLVED, **THERMAL))
    _refused(RefusalCode.MISSING_FIELD, lambda: Component("x", 4, 900.0, {}, **SOLVED, **THERMAL))
    c = THERMAL["specific_heat"]
    _refused(RefusalCode.BAD_SHAPE, lambda: Species("x", 4, composition="C6", specific_heat=c))  # type: ignore[arg-type]
    keys = ("a_per_s", "e_j_mol", "n", "t_cut_k", "heat_of_reaction_j_kg", "heat_reference_k", "yields")
    good = dict.fromkeys(keys, source)
    reaction = partial(Reaction, "r", "x", heat_reference_k=600.0)
    _refused(RefusalCode.OUT_OF_RANGE, lambda: reaction(0.0, 1.0, 1.0, 400.0, 0.0, {"y": 1.0}, good))
    assert reaction(1e-10, 1.0, 1.0, 400.0, 0.0, {"y": 1.0}, good).yields == {"y": 1.0}
    _refused(
        RefusalCode.OUT_OF_RANGE,
        lambda: Reaction("r", "x", 1.0, 1.0, 1.0, 400.0, 0.0, {"y": 1.0}, good, heat_reference_k=0.0),
    )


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
    cited = {"density_kg_m3", "emissivity", "absorption_coefficient_per_m"}
    assert set(COMPONENT.by_name["provenance"].convert.schema.by_name) == cited  # type: ignore[attr-defined]
    with pytest.raises(TypeError, match="must be required"):
        Schema((Field("x", Real(), required=False, provenance=PROVENANCE),))
    with pytest.raises(TypeError, match="schema's own field"):
        Schema((Field("x", Real(), provenance=PROVENANCE), Field("provenance", Text())))
    with pytest.raises(TypeError, match="share one record"):
        Schema((Field("x", Real(), provenance=PROVENANCE), Field("y", Real(), provenance=Schema(()))))


def test_a_schema_rebuilt_from_a_cited_schemas_fields_is_the_same_schema():
    # Architecture S1 and delta D-S1: a rebuilt schema drops the provenance field the old one made and makes it anew
    assert Schema(REACTION.fields) == REACTION
    assert dataclasses.replace(REACTION, reserved={"x": "y"}).by_name["provenance"] == REACTION.by_name["provenance"]
    narrowed = Schema(tuple(f for f in REACTION.fields if f.name != "yields"))
    assert "yields" not in narrowed.by_name["provenance"].convert.schema.by_name  # type: ignore[attr-defined]
    assert Schema(tuple(reversed(REACTION.fields))).by_name["provenance"].required
    flattened = Schema((*COMPONENT.fields, *(f for f in REACTION.fields if f.name != "provenance")))
    cited = flattened.by_name["provenance"].convert.schema.by_name  # type: ignore[attr-defined]
    assert {"density_kg_m3", "t_cut_k", "yields"} <= set(cited)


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

    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _catalogue(edit), "are one name")


def test_name_in_two_namespaces_a_component_named_like_a_material():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["steel"] = doc["components"].pop("wax_like")
        doc["transitions"]["wax_melt_like"]["reactant"] = "steel"

    chemistry = _chemistry(edit)
    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _catalogue(chemistry=chemistry), "material .steel. are one")


def test_two_recipes_with_one_name_is_a_taken_name():
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["name"] = docs[0]["name"]

    _refused(RefusalCode.NAME_TAKEN, lambda: _catalogue(edit), "recipe .* and recipe .* are one name")


def test_duplicate_id_two_recipes_or_a_retired_one():
    def same(docs: list[dict[str, Any]]) -> None:
        docs[1]["id"] = docs[0]["id"]

    def retired(docs: list[dict[str, Any]]) -> None:
        docs[1]["id"] = 9  # old_crate's

    _refused(RefusalCode.DUPLICATE_ID, lambda: _catalogue(same), "takes id")
    _refused(RefusalCode.DUPLICATE_ID, lambda: _catalogue(retired), "retired old_crate")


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

    _refused(RefusalCode.VARIANT_BOUNDS, lambda: _catalogue(edit), "both set 'wax_like'")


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
        docs[1]["bulk_density_kg_m3"] = 775.8620689655172 * (1 + 1e-4)  # past 2e-5, the bound at void 0.5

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
    _refused(RefusalCode.DUPLICATE_ID, lambda: duplicate_ids({"a": 1, "b": 1}, {}, "t"), "'b' takes id 1")
    assert dangling("r", "yields", "x", "species").field == "yields"

    class _Box:
        def __init__(self) -> None:
            self.x = "2.0"

    with pytest.raises(Refused):
        checked(
            _Box(), Schema((Field("x", Real()),)), "box", {"x": "2.0"}
        )  # a hand-built value meets the schema's rule


# -- round 1's folds ----------------------------------------------------------------------------------------------


def test_a_loading_a_variant_sets_is_written_at_its_default():
    # Physics P1, Executor S1: a written value under a variant was replaced at every corner, so it went unchecked
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1]["loadings"]["wax_like"] = 460.0  # 0.511 of the 0.5 void, beside a variant of [0, 200] defaulting to 50

    assert _refused(RefusalCode.VARIANT_BOUNDS, lambda: _catalogue(edit), "written 460.0").field == "loadings"


def test_the_segment_count_rounds_up():
    # Executor S2: a 1.01 m rod in 0.02 m strips needs 51 segments, so 50 is refused (floor would give 50 and pass)
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[0]["kinds"]["rod"]["length_m"] = [0.05, 1.01]

    limits = _limits(max_segments=100)
    _catalogue(edit, limits=limits)
    _refused(RefusalCode.RANGE_EXCEEDS_LIMITS, lambda: _catalogue(edit, limits=_limits(max_segments=50)), "51")


@pytest.mark.parametrize(
    ("void", "written", "accepted"),
    [(0.3, 1086.21, True), (0.9, 155.172, True), (0.3, 1086.21 * (1 + 1e-4), False)],
)
def test_the_bulk_tolerance_grows_with_the_void_as_its_derivation_says(void, written, accepted):
    # Physics P2 and its delta D1: six significant figures are up to 5e-6 off with a leading 1. At void 0.3 the exact
    # 1086.2069 written 1086.21 is 2.9e-6 off, which round 1's 5e-7 constant refused (1.7e-6); the bound is 1.7e-5
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[1].update(void_fraction=void, bulk_density_kg_m3=written, loadings={"wax_like": 50.0})

    if accepted:
        _catalogue(edit)
    else:
        _refused(RefusalCode.JOINT_LOADING, lambda: _catalogue(edit), "its parts give")


@pytest.mark.parametrize(("t_cut", "cap", "ok"), [
    (298.15, 20.0, True),  # T∞,max + δ = 20 °C + 5 K, exactly: a cutoff may sit on it
    (298.14, 20.0, False),
    (252.25, 20.0, False),  # where v0's 1e-9 /s floor put PMMA1's cutoff (planning_3 question 1)
    (300.0, 30.0, False),  # the cap moves the bound with it
])  # fmt: skip
def test_a_cutoff_below_the_ambient_cap_plus_its_margin_is_refused(t_cut, cap, ok):
    # O179 R1: a cooling surface only approaches the ambient, so a cutoff at or below it never fires
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["t_cut_k"] = t_cut
        doc["cutoff"]["ambient_cap_c"] = cap

    if ok:
        assert _chemistry(edit).cutoff.lowest_cut_k == t_cut
    else:
        assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(edit), "below cap plus margin").field == "t_cut_k"


def test_a_cooled_profile_reacts_not_at_all_and_a_cut_rate_is_its_arrhenius_value():
    # fire_solid §4.2 under O179: a profile at the ambient cap is at least δ below every cutoff, so every rate is
    # exactly 0 there; at T_cut the rate is k(T_cut), the largest a cutoff zeroes, which the bound reads
    chemistry_ = _chemistry()
    cap_k = chemistry_.cutoff.ambient_cap_c + chem.ZERO_C_K
    for reaction in chemistry_.reactions.values():
        assert reaction.rate_per_s(cap_k) == 0.0
        expected = reaction.a_per_s * math.exp(-reaction.e_j_mol / (chem.GAS_CONSTANT_J_MOLK * reaction.t_cut_k))
        assert reaction.rate_per_s(reaction.t_cut_k) == expected > 0.0


@pytest.mark.parametrize(("t_cut", "ok"), [(442.0, True), (442.5, False)])
def test_no_recipes_cutoffs_drop_more_than_the_bound(t_cut, ok):
    # O179 R2: Σ w·k(T_cut)·t <= 2.87e-5 over 1,500 s. The stick is all cellulose_like (w = 1), so with the fixture's
    # A = 1e10 /s and E = 1.5e5 J/mol the bound falls at E / (R ln(A t / 2.87e-5)) = 442.20 K; k grows 9% per K there
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["t_cut_k"] = t_cut

    if ok:
        _catalogue(chemistry=_chemistry(edit))
    else:
        found = _refused(RefusalCode.CUTOFF_TRUNCATES, lambda: _catalogue(chemistry=_chemistry(edit)), "stick_like")
        assert found.field == "t_cut_k"


def test_a_product_is_weighted_by_the_most_it_can_become():
    # A cut reaction on char weighs what char can reach, not its share at insertion (none): 0.25 of the stick, through
    # pyrolysis_like's yield; a component on a cycle of reactions may reach anything, so it weighs 1
    stick = _recipe(RECIPE_DOCS[0])
    assert dict(_largest(stick, {}, _chemistry())) == {
        "cellulose_like": 1.0,
        "char_like": 0.25,
        "wax_like": 0.0,
        "wax_liquid_like": 0.0,
    }

    def cycle(doc: dict[str, Any]) -> None:
        back = copy.deepcopy(doc["reactions"]["pyrolysis_like"])
        back.update(reactant="char_like", yields={"cellulose_like": 1.0})
        doc["reactions"]["back_like"] = back
        # char turns back into cellulose, so its atoms are cellulose's (and pyrolysis solves the volatiles as those)
        doc["components"]["char_like"]["composition"] = doc["components"]["cellulose_like"]["composition"]

    looped = _largest(stick, {}, _chemistry(cycle))
    assert looped["cellulose_like"] == looped["char_like"] == 1.0
    assert looped["wax_like"] == 0.0


def _smoke(doc: dict[str, Any], reaction: str, reactant: str, yields: dict[str, float]) -> None:
    """Add ``reaction``, pyrolysis_like's kinetics on ``reactant``, yielding ``yields`` and, for the rest, a smoke of
    its own that it solves; char loses its oxygen, so a reactant without any (wax, C25H52) can make it."""
    doc["components"]["char_like"]["composition"]["fractions"] = {"C": 0.98, "H": 0.02}
    rest = {}
    if (left := 1.0 - math.fsum(yields.values())) > 0.0:
        smoke = f"{reaction}_smoke"
        doc["species"][smoke] = {"id": 4 + len(doc["species"]), "composition": {"kind": "solved"}, "specific_heat": _C}
        rest = {smoke: left}
    added = copy.deepcopy(doc["reactions"]["pyrolysis_like"])
    added.update(reactant=reactant, yields={**yields, **rest})
    doc["reactions"][reaction] = added


def test_a_product_with_two_feeders_waits_for_both_and_sums_what_each_gives():
    # char comes from cellulose (pyrolysis_like, 0.25) and from the wax pool (wax_char_like, 0.2), which cellulose
    # also feeds (cellulose_wax_like, 0.1): so the wax pool is placed after cellulose, and char after both. It weighs
    # its own share plus what each feeder can give it.
    def feeders(doc: dict[str, Any]) -> None:
        _smoke(doc, "cellulose_wax_like", "cellulose_like", {"wax_like": 0.1})
        _smoke(doc, "wax_char_like", "wax_liquid_like", {"char_like": 0.2})

    board = _recipe(RECIPE_DOCS[1])
    loadings = {"wax_like": 50.0}
    total = board.bulk_density_kg_m3 + 50.0
    cellulose, char = (board.components[n] * board.bulk_density_kg_m3 / total for n in ("cellulose_like", "char_like"))
    wax = 50.0 / total + math.fsum([cellulose * 0.1])
    largest = _largest(board, loadings, _chemistry(feeders))
    assert largest["wax_like"] == largest["wax_liquid_like"] == wax
    assert largest["char_like"] == char + math.fsum([cellulose * 0.25, wax * 0.2])


def test_a_melts_solid_can_hold_what_its_liquid_is_fed():
    # a melt runs back when its liquid cools (fire_model §2.3), so the solid shares its liquid's pool: a reaction that
    # feeds the liquid feeds the wax too (Executor E2, Trust T5)
    def into_liquid(doc: dict[str, Any]) -> None:
        _smoke(doc, "cellulose_wax_like", "cellulose_like", {"wax_liquid_like": 0.1})

    chemistry = _chemistry(into_liquid)
    largest = _largest(_recipe(RECIPE_DOCS[0]), {}, chemistry)
    assert largest["wax_like"] == largest["wax_liquid_like"] == 0.1
    feeds = Feeds.of(chemistry)  # and both, and cellulose through them, can become the liquid; char can't
    assert [feeds.liquids_reached(n) for n in ("wax_like", "wax_liquid_like", "cellulose_like", "char_like")] == [
        ("wax_liquid_like",),
        ("wax_liquid_like",),
        ("wax_liquid_like",),
        (),
    ]


@pytest.mark.parametrize("product", ["wax_like", "wax_liquid_like"])
def test_a_skeleton_that_can_become_a_liquid_through_a_reaction_is_refused(product):
    # Executor E3, Physics P5: pyrolysis making wax that melts, or the liquid itself, drips out of the skeleton
    def into(doc: dict[str, Any]) -> None:
        _smoke(doc, "cellulose_wax_like", "cellulose_like", {product: 0.1})

    found = _refused(RefusalCode.RETENTION_CAP, lambda: _catalogue(chemistry=_chemistry(into)), "can become wax_liquid")
    assert found.field == "components"


@pytest.mark.parametrize(("resin", "ok"), [(150.0, True), (250.0, False)])
def test_a_loading_that_reacts_into_a_liquid_is_sized_as_that_liquid(resin, ok):
    # resin (1500 kg/m3) turns into the wax's liquid (780): beside the wax loading at its 200 max, 250 of resin fills
    # (200 + 250) / 780 = 0.577 of the 0.5 void as liquid, though only 0.389 as solids; 150 fills 0.449
    def resin_like(doc: dict[str, Any]) -> None:
        doc["components"]["resin_like"] = {**copy.deepcopy(doc["components"]["wax_like"]), "id": 9}
        doc["components"]["resin_like"]["density_kg_m3"] = 1500.0
        _smoke(doc, "resin_melt_like", "resin_like", {"wax_liquid_like": 1.0})

    def loaded(docs: list[dict[str, Any]]) -> None:
        docs[1]["loadings"]["resin_like"] = resin

    build = partial(_catalogue, loaded, chemistry=_chemistry(resin_like))
    if ok:
        build()
    else:
        assert _refused(RefusalCode.RETENTION_CAP, build, "melted loadings").field == "loadings"


def _constant_rate(doc: dict[str, Any], reaction: str, kt: float, n: float, heat: float) -> None:
    """``reaction`` at a rate that is ``kt`` over the truncation window at its cutoff, of order ``n``, with ``heat``."""
    doc["reactions"][reaction].update(a_per_s=kt / TRUNCATION_WINDOW_S, e_j_mol=0.0, n=n, heat_of_reaction_j_kg=heat)


@pytest.mark.parametrize(("n", "ok"), [(1.0, True), (0.5, False)])
def test_the_mass_bound_weighs_a_reaction_below_first_order_by_its_share_to_the_n(n, ok):
    # Physics P2: char reaches 0.4 of the board without wax (0.2 skeleton + 0.8 x 0.25 by pyrolysis); at k·t = 6e-5
    # first order drops 0.4 x 6e-5 = 2.4e-5, within 2.87e-5, but at n = 0.5 a layer's rate k·rho0·(rho/rho0)^n drops
    # 0.4^0.5 x 6e-5 = 3.8e-5
    def char_burn(doc: dict[str, Any]) -> None:
        _smoke(doc, "char_burn_like", "char_like", {})
        _constant_rate(doc, "char_burn_like", 6e-5, n, 0.0)

    build = partial(_catalogue, chemistry=_chemistry(char_burn))
    if ok:
        build()
    else:
        _refused(RefusalCode.CUTOFF_TRUNCATES, build, "of its mass")


def test_the_temperature_bound_is_per_kilogram_of_the_object():
    # O190 R5 (Physics P3, a known gap): at k·t = 1e-6 char's heat of 6e7 J/kg would be 0.06 K on a burnt-out node of
    # pure char (c 1000), past 0.05 K, but weighed by char's largest share of the board, 0.4, it is 0.024 K and admitted
    def char_burn(doc: dict[str, Any]) -> None:
        _smoke(doc, "char_burn_like", "char_like", {})
        _constant_rate(doc, "char_burn_like", 1e-6, 1.0, -6e7)

    _catalogue(chemistry=_chemistry(char_burn))


@pytest.mark.parametrize(("most", "ok"), [(50.0, True), (200.0, False)])
def test_the_mass_bound_holds_at_every_corner_of_the_variant_box(most, ok):
    # Executor E4: a reaction on the board's wax loading, k·t = 2e-4: at its default 50 kg/m3 the wax is 0.0606 of the
    # object (1.2e-5 dropped), at the variant's 200 maximum 0.205 (4.1e-5, past 2.87e-5); only the max corner refuses
    def wax_burn(doc: dict[str, Any]) -> None:
        _smoke(doc, "wax_burn_like", "wax_like", {})
        _constant_rate(doc, "wax_burn_like", 2e-4, 1.0, 0.0)

    def variant(docs: list[dict[str, Any]]) -> None:
        docs[1]["variants"]["wax_loading"]["max_kg_m3"] = most

    build = partial(_catalogue, variant, chemistry=_chemistry(wax_burn))
    if ok:
        build()
    else:
        _refused(RefusalCode.CUTOFF_TRUNCATES, build, "board_like")


def test_every_kind_says_how_deep_its_nodes_reach():
    # Wire W4: a kind added to KINDS without a DEPTH row would fail with a bare KeyError, not a refusal
    assert set(DEPTH) == {f.name for f in KINDS.fields}
    for f in KINDS.fields:
        assert DEPTH[f.name] in {g.name for g in f.convert.schema.fields}  # type: ignore[attr-defined]


def test_leaving_retired_out_and_writing_it_empty_read_alike():
    # Wire S1: the two spellings read, build and digest as one value
    bare = {k: v for k, v in CHEM_DOC.items() if k != "retired"}
    spellings: list[dict[str, Any]] = [
        {},
        {"retired": {}},
        {"retired": {"components": {}, "species": {}, "recipes": {}}},
    ]
    for spelling in spellings:
        assert CHEMISTRY.read({**bare, **spelling}, "c")["retired"] == CHEMISTRY.read(bare, "c")["retired"]
    assert Chemistry.from_document(CHEMISTRY.read({**bare, "retired": {}}, "c")) == Chemistry.from_document(
        CHEMISTRY.read(bare, "c")
    )


@pytest.mark.parametrize(
    "retired",
    [
        {"components": {"wax_like": 3}},
        {"components": {"wax_like": 99}},  # live, on a free id: only the never-live rule refuses it (delta Executor S1)
        {"components": {"Wax_like": 99}},  # one name with a live one under Maxim's rule (delta Wire D-N2)
        {"components": {"old_a": 7, "old_b": 7}},
    ],
)
def test_a_retired_name_is_never_live_and_never_shares_an_id(retired):
    _refused(RefusalCode.DUPLICATE_ID, lambda: _chemistry(lambda d: d.update(retired=retired)))


def test_a_hand_built_chemistry_meets_the_files_rules():
    # Trust S1: names, retired ids and table keys were unchecked when built by hand
    chem_ = _chemistry()
    cut = chem_.cutoff
    v1: dict[str, Any] = {"cutoff": cut, "transitions": chem_.transitions, "ramps": chem_.ramps}
    bads: list[tuple[Any, RefusalCode]] = [
        ({"compnents": {"gone": 1}}, RefusalCode.UNKNOWN_FIELD),  # misspelt: was silently dropped (delta Trust D1)
        (None, RefusalCode.BAD_SHAPE),
        ({"recipes": {"x": math.inf}}, RefusalCode.NOT_INT),
        ({"recipes": [1]}, RefusalCode.BAD_SHAPE),
    ]
    for bad, code in bads:
        _refused(code, functools.partial(Chemistry, chem_.components, chem_.species, chem_.reactions, bad, **v1))
    swapped = {"pine": chem_.components["wax_like"], **{k: v for k, v in chem_.components.items() if k != "wax_like"}}
    _refused(RefusalCode.BAD_NAME, lambda: Chemistry(swapped, chem_.species, chem_.reactions, **v1), "holds the")
    _refused(RefusalCode.MISSING_FIELD, lambda: Cutoff(20.0, 5.0, {}))  # a hand-built cutoff is cited, as the file's
    cited = {key: {"tag": "engineering", "source": "x"} for key in ("ambient_cap_c", "margin_k")}
    _refused(RefusalCode.OUT_OF_RANGE, lambda: Cutoff(20.0, 0.0, cited))  # a margin of 0 is no margin
    looses: list[Any] = [{"ambient_cap_c": 20.0, "margin_k": 5.0}, None]
    for loose in looses:  # the cutoff as the file spells it is not a Cutoff
        made = functools.partial(
            Chemistry, chem_.components, chem_.species, chem_.reactions, **(v1 | {"cutoff": loose})
        )
        assert _refused(RefusalCode.BAD_SHAPE, made).field == "cutoff"
    source = {"density_kg_m3": {"tag": "engineering", "source": "x"}}
    names: list[Any] = ["a\u202eb", 7, "x" * 10**6]
    for name in names:
        error = _refused(
            RefusalCode.BAD_NAME, functools.partial(Component, name, 4, 900.0, source, **SOLVED, **THERMAL)
        )
        assert len(str(error)) < 2000  # the echo is bounded


def test_two_components_that_are_one_name_under_maxims_rule_are_refused():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["Wax_like"] = {**doc["components"]["wax_like"], "id": 9}

    _refused(RefusalCode.NAME_TAKEN, lambda: _chemistry(edit), "are one name")  # one namespace (delta D-S2)


@pytest.mark.parametrize("name", [".yaml", "x.yaml.txt"])
def test_a_recipe_file_name_needs_a_stem_and_the_suffix(tmp_path, name):
    (tmp_path / name).write_text("version: 0\n")
    _refused(RefusalCode.BAD_NAME, lambda: load_recipes(tmp_path), "not a recipe file")


def test_a_recipe_directory_that_cant_be_listed_or_holds_a_broken_link_is_refused(tmp_path):
    # Trust S3: these escaped as PermissionError, a bare ValueError and FileNotFoundError
    _refused(RefusalCode.BAD_NAME, lambda: load_recipes(str(tmp_path) + "\0x"), "not a directory name")
    (tmp_path / "x.yaml").symlink_to(tmp_path / "missing.yaml")
    _refused(RefusalCode.BAD_SHAPE, lambda: load_recipes(tmp_path), "can.t be read")
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0)
    try:
        _refused(RefusalCode.BAD_SHAPE, lambda: load_recipes(locked), "can.t be listed")
    finally:
        locked.chmod(0o700)


def test_a_recipe_set_is_held_to_one_data_files_budget_before_any_file_is_read(tmp_path, monkeypatch):
    # Trust S2: 65,536 files of 16 MiB each passed every per-file budget
    for name in ("a.yaml", "b.yaml"):
        (tmp_path / name).write_text("x" * 600)  # never parsed: the budget refuses first
    monkeypatch.setattr(loaders, "MAX_FILE_BYTES", 1000)
    _refused(RefusalCode.OVER_BUDGET, lambda: load_recipes(tmp_path), "1200 bytes")


def test_the_recipes_typed_accessors_read_its_validated_mappings():
    board = _catalogue().by_name["board_like"]
    assert board.variant_specs == {"wax_loading": Variant("wax_like", 0.0, 200.0, 50.0)}
    assert (board.strip_length_m, board.max_nodes_per_part) == (0.02, 12)
    assert bulk_tolerance(0.5) == pytest.approx(2e-5)
    assert bulk_tolerance(0.9) == pytest.approx(6e-5)


def test_the_one_name_rule_codes_by_namespace():
    # delta D-S2: one helper for chemistry and the catalogue; one namespace is name_taken, two are the other
    _refused(RefusalCode.NAME_TAKEN, lambda: names_once((("a", ["Wood", "wood"]),), "t"), "are one name")
    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: names_once((("a", ["Wood"]), ("b", ["wood"])), "t"))
    names_once((("a", ["wood"]), ("b", ["steel"])), "t")


def test_a_hand_built_variant_holds_its_own_bounds():
    # delta Trust D5: Variant was a public constructor that checked nothing
    _refused(RefusalCode.VARIANT_BOUNDS, lambda: Variant("wax_like", 10.0, 5.0, 7.0), "min <= default <= max")
    assert Variant("wax_like", 0.0, 10.0, 0.0).default_kg_m3 == 0.0


# -- the node count (fire_solid §1.2) ----------------------------------------------------------------------------------


def _stretch(index: int, stretch: float) -> Callable[[list[dict[str, Any]]], None]:
    def edit(docs: list[dict[str, Any]]) -> None:
        docs[index]["node_rule"]["stretch"] = stretch

    return edit


@pytest.mark.parametrize(("index", "kind"), [(0, "rod"), (1, "slab")])
def test_node_count_a_node_rule_short_of_its_thickest_part(index, kind):
    # Physics P6's case: at stretch 1.2, 12 nodes reach 12.7 mm of the stick's 20 mm radius, 9.3 mm of a 50 mm board
    _refused(RefusalCode.NODE_COUNT, lambda: _catalogue(_stretch(index, 1.2)), f"deepest {kind}")


@pytest.mark.parametrize(("index", "kind", "dimension"), [(0, "rod", "radius_m"), (1, "slab", "thickness_m")])
def test_node_count_holds_at_the_reach_itself_and_not_one_ulp_past(index, kind, dimension):
    # a rod reaches its radius, a slab its whole thickness: the depth is that dimension's maximum and no other
    recipe = _catalogue().recipes[index]
    reach = node_reach_m(first_node_m(recipe, _chemistry()), recipe.stretch, recipe.max_nodes_per_part)

    def deepest(depth: float) -> Callable[[list[dict[str, Any]]], None]:
        def edit(docs: list[dict[str, Any]]) -> None:
            docs[index]["kinds"][kind][dimension][1] = depth

        return edit

    assert _catalogue(deepest(reach)).recipes[index].deepest_m == {kind: reach}
    past = math.nextafter(reach, math.inf)
    _refused(RefusalCode.NODE_COUNT, lambda: _catalogue(deepest(past)), f"deepest {kind}")


def test_the_first_node_is_set_by_the_least_diffusivity_the_recipe_holds():
    # the board holds cellulose (alpha 1.03e-7), char (5.56e-8) and a wax loading (1.32e-7): char sets it
    board = _catalogue().by_name["board_like"]
    assert first_node_m(board, _chemistry()) == math.sqrt(0.1 / (1800.0 * 1000.0))


def test_a_loading_counts_toward_the_first_node():
    def char_loading(docs: list[dict[str, Any]]) -> None:
        docs[0]["loadings"] = {"char_like": 10.0}

    stick = _catalogue(char_loading).by_name["stick_like"]
    assert first_node_m(stick, _chemistry()) == math.sqrt(0.1 / (1800.0 * 1000.0))


def test_the_first_node_reads_each_ramp_at_the_ambient_cap_plus_its_margin():
    # cellulose's c is a RAMP; at T∞,max + δ = 298.15 K on [[200, 1000], [400, 3000]] it is 1,981.5 J/(kg K)
    def ramp(doc: dict[str, Any]) -> None:
        doc["ramps"]["cellulose_like_c"]["points"] = [[200.0, 1000.0], [400.0, 3000.0]]

    chemistry_ = _chemistry(ramp)
    assert chemistry_.cutoff.lowest_cut_k == 298.15
    c = chemistry_.property_at("cellulose_like", "specific_heat", 298.15)
    assert c == pytest.approx(1981.5, rel=1e-12)
    stick = _catalogue(chemistry=chemistry_).by_name["stick_like"]
    assert first_node_m(stick, chemistry_) == math.sqrt(0.2 / (1500.0 * c))


@pytest.mark.parametrize(
    ("first", "stretch", "count", "reach"),
    [(0.5, 1.0, 7, 3.5), (0.25, 2.0, 10, 0.25 * (2**10 - 1)), (1.0, 1.5, 0, 0.0), (1.0, 1.5, 3, 4.75)],
)
def test_node_reach_is_the_geometric_sum(first, stretch, count, reach):
    assert node_reach_m(first, stretch, count) == reach


def test_the_v0_recipe_goldens_load_but_no_catalogue_admits_them():
    # Wire W2: the recipe format stays at v0, but its goldens' 12 nodes at stretch 1.2 reach 9.3 mm of the slab's 50 mm
    # under the v1 node rule, so they are refused node_count; no recipe ships, so no world is lost
    golden = Path(__file__).parent / "fixtures" / "formats" / "v0"
    recipes = tuple(_recipe(yaml.safe_load((golden / n).read_text())) for n in ("recipe.yaml", "recipe_rod.yaml"))
    build = partial(FuelCatalogue, data.materials(), _chemistry(), recipes, data.world_limits())
    _refused(RefusalCode.NODE_COUNT, build, "deepest")


# -- the safe-side mechanisms, each held to an exact value (delta round, Executor DE3) --------------------------------


def test_a_share_fed_past_the_whole_object_is_held_to_one():
    # three reactions each turning 0.4 of cellulose into wax could give the wax pool 1.2 of the stick; a share is at
    # most the whole object
    def three(doc: dict[str, Any]) -> None:
        for i in range(3):
            _smoke(doc, f"cellulose_wax_{i}", "cellulose_like", {"wax_like": 0.4})

    assert _largest(_recipe(RECIPE_DOCS[0]), {}, _chemistry(three))["wax_like"] == 1.0


def test_a_reaction_within_one_pool_moves_no_mass_into_it():
    # a reaction freezing the liquid back to its wax (at the melt's 330 K, giving its latent heat back) stays in the
    # wax's pool: the board's wax share stays its loading's, 50 of 825.86 kg per m3, not 1 for a cycle
    def freeze(doc: dict[str, Any]) -> None:
        _smoke(doc, "freeze_like", "wax_liquid_like", {"wax_like": 1.0})
        doc["reactions"]["freeze_like"].update(heat_of_reaction_j_kg=-2e5, heat_reference_k=330.0)

    board = _recipe(RECIPE_DOCS[1])
    largest = _largest(board, {"wax_like": 50.0}, _chemistry(freeze))
    assert largest["wax_like"] == 50.0 / (board.bulk_density_kg_m3 + 50.0)


def test_the_heat_bound_reads_only_what_the_object_can_hold():
    # a component no recipe holds, at the 100 J/(kg K) floor, would take c-bar to 100 and refuse the stick's 1.2e8
    # J/kg pyrolysis (0.47 K); it is not the stick's, so c-bar stays char's 1000 and the stick loads (0.047 K)
    def dust(doc: dict[str, Any]) -> None:
        doc["components"]["dust_like"] = {**copy.deepcopy(doc["components"]["char_like"]), "id": 9}
        doc["components"]["dust_like"]["specific_heat"]["value"] = 100.0
        doc["reactions"]["pyrolysis_like"]["heat_of_reaction_j_kg"] = 1.2e8

    _catalogue(chemistry=_chemistry(dust))
