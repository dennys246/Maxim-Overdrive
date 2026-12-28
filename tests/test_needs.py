"""Need and coupling files (bodies.md §8.2, §8.4): the test-only need's fixture loads, and every rejection path a
schema can't state is tested here. The generated walk (``tests/test_formats.py``) covers each field's own refusals:
an unknown unit, missing bounds, a margin not above zero. The need registry and its laws join in 5b PR 3."""

from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any

import pytest
import yaml

from simcore.adapters.loaders import load_coupling_file, load_need_file
from simcore.core.body.need_files import (
    COUPLING_FILE,
    NEED_FILE,
    Band,
    CouplingFile,
    Effector,
    Exchange,
    NeedFile,
    Range,
    Store,
    coupling_document,
    need_document,
)
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.config import T3
from simcore.core.refusals import RefusalCode, Refused

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tests" / "fixtures" / "needs" / "probe.yaml"
COUPLING = ROOT / "tests" / "fixtures" / "needs" / "couplings" / "probe_coupling.yaml"


def _probe() -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(PROBE.read_text())
    return doc


def _build(doc: dict[str, Any]) -> NeedFile:
    return NeedFile.from_document(NEED_FILE.read(doc, "probe"), name="probe")


def _refused(code: RefusalCode, call: Any) -> Refused:
    with pytest.raises(Refused) as caught:
        call()
    assert caught.value.code is code, caught.value
    return caught.value


def test_the_test_only_need_s_file_loads_by_name():
    need = load_need_file(PROBE)
    assert (need.name, dict(need.law)) == ("probe", {"name": "linear", "version": 1, "cadence_s": 1.0})
    level = need.stores["level"]
    assert level == Store("g", "body", Range(0.0, 100.0), {"human": 10.0, "probe": 10.0}, (1, 1), level.params)
    assert level.params["rate"]["unit"] == "g/s"  # a store's own law parameters (Architecture A9)
    assert need.effectors["draw"] == Effector("g/min", Range(0.0, 6.0), {"human": 1.0, "probe": 0.0}, (100, 1))
    assert need.bands["low"] == Band("level", Range(0.0, 2.0), 0.5)
    assert need.plant_inputs == ("capacity",)
    assert (dict(need.params), dict(need.stand_in)) == (  # each value's provenance is checked at read, then dropped
        {"ambient_draw": {"value": 0.0, "unit": "g/s"}},
        {"set_point": {"value": 50.0, "unit": "g"}},
    )


@pytest.mark.parametrize(
    ("path", "cited"),
    [
        (("stores", "level"), "initial"),
        (("stores", "level", "params", "rate"), "value"),
        (("effectors", "draw"), "range"),
        (("effectors", "draw"), "initial"),
        (("exchanges", "heat"), "initial"),
        (("params", "ambient_draw"), "value"),
        (("stand_in", "set_point"), "value"),
    ],
)
def test_every_value_a_need_file_holds_says_where_it_came_from(path, cited):
    """world_model §1.1 (O281): each initial, range and parameter value carries a tag and a source; one dropped is
    refused by name, and a tag outside the five is refused."""
    doc = yaml.safe_load(PROBE.read_text())
    entry = doc
    for key in path:
        entry = entry[key]
    del entry["provenance"][cited]
    _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))
    doc = yaml.safe_load(PROBE.read_text())
    entry = doc
    for key in path:
        entry = entry[key]
    entry["provenance"][cited]["tag"] = "folklore"
    _refused(RefusalCode.UNKNOWN_KIND, lambda: _build(doc))


def test_a_coupling_file_loads_by_name():
    coupling = load_coupling_file(COUPLING)
    assert coupling == CouplingFile("probe_coupling", coupling.law, coupling.params)
    assert (coupling.law["name"], coupling.params["gain"]["value"]) == ("probe_cap", 0.5)
    assert COUPLING_FILE.read(yaml.safe_load(COUPLING.read_text()), "c")["law"] == coupling.law


@pytest.mark.parametrize("unit", ["grams", "kelvin", "W/m2", ""])
def test_a_unit_outside_the_vocabulary_is_refused_wherever_a_need_file_names_one(unit):
    # sim_core.md §6, O176. Proven by adding "grams" to fields.UNITS: the "grams" case went red.
    for path in (("stores", "level"), ("effectors", "draw"), ("params", "ambient_draw"), ("stand_in", "set_point")):
        doc = _probe()
        doc[path[0]][path[1]]["unit"] = unit
        _refused(RefusalCode.UNKNOWN_KIND, lambda doc=doc: _build(doc))


def test_a_store_without_bounds_or_with_bounds_upside_down_is_refused():
    doc = _probe()
    del doc["stores"]["level"]["bounds"]
    _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))
    doc = _probe()
    doc["stores"]["level"]["bounds"] = [5.0, 5.0]
    _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc))


@pytest.mark.parametrize("kind", ["stores", "effectors"])
@pytest.mark.parametrize(
    ("initial", "code"),
    [
        ([{"archetype": "human", "value": 101.0}], RefusalCode.OUT_OF_RANGE),  # above both
        ([{"archetype": "human", "value": -0.5}], RefusalCode.OUT_OF_RANGE),  # below both (Executor S3)
        ([{"archetype": "human", "value": 1.0}, {"archetype": "human", "value": 2.0}], RefusalCode.DUPLICATE_KEY),
    ],
)
def test_an_initial_value_outside_its_bounds_or_given_twice_is_refused(kind, initial, code):
    # A repeat is a duplicate, as every other repeat is (Trust S5); an effector's initials are its range's (O214 R2).
    doc = _probe()
    doc[kind][{"stores": "level", "effectors": "draw"}[kind]]["initial"] = initial
    assert _refused(code, lambda: _build(doc)).field == "initial"


def test_an_initial_value_at_either_end_of_its_bounds_is_kept():
    doc = _probe()
    doc["stores"]["level"]["initial"] = [{"archetype": "human", "value": 0.0}, {"archetype": "probe", "value": 100.0}]
    assert dict(_build(doc).stores["level"].initial) == {"human": 0.0, "probe": 100.0}


def test_initial_values_are_held_in_archetype_order_whatever_the_file_s_order():
    # Executor N2: sorted, so a reordered file builds the same need. Proven by dropping the sort: this went red.
    doc = _probe()
    doc["stores"]["level"]["initial"].reverse()
    assert list(_build(doc).stores["level"].initial) == ["human", "probe"]


def test_an_effector_needs_an_initial_value_list():
    # O214 R2: an effector holds a value from join on. Proven by making `initial` optional: this went red.
    doc = _probe()
    del doc["effectors"]["draw"]["initial"]
    _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))


@pytest.mark.parametrize(("kind", "name"), [("stores", "level"), ("effectors", "draw")])
def test_an_initial_value_list_naming_no_archetype_is_refused(kind, name):
    # Executor delta X2: `initial: []` would let a body join holding nothing. Proven by dropping the check: this went
    # red. Which archetypes a need must cover is the join's check (checklist "Step 5b", Bio-faithful SF-B).
    doc = _probe()
    doc[kind][name]["initial"] = []
    assert _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc)).field == "initial"


@pytest.mark.parametrize(
    ("kind", "name", "span"),
    [("stores", "level", "bounds"), ("effectors", "draw", "range")],
)
def test_a_wire_scale_that_takes_a_value_past_the_wire_s_i32_is_refused(kind, name, span):
    # Trust S3: a needs row's value is an i32 at its scale (bodies.md §7.1). 2**31 - 1 fits; 2**31 doesn't.
    doc = _probe()
    doc[kind][name][span] = [0.0, 2.0**31 - 1]
    doc[kind][name]["initial"] = [{"archetype": "human", "value": 0.0}]  # inside both spans below
    doc[kind][name]["wire_scale"] = {"num": 1, "den": 1}
    assert _build(doc)
    doc[kind][name]["wire_scale"] = {"num": 2, "den": 1}
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "wire_scale"
    doc[kind][name][span] = [-(2.0**31), 0.0]  # the low end counts too
    doc[kind][name]["wire_scale"] = {"num": 1, "den": 1}
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "wire_scale"


def test_a_need_with_no_store_or_a_plant_input_named_twice_is_refused():
    doc = _probe()
    doc["stores"] = {}
    _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))
    doc = _probe()
    doc["plant_inputs"].append({"name": "capacity"})
    assert _refused(RefusalCode.DUPLICATE_KEY, lambda: _build(doc)).field == "plant_inputs"


@pytest.mark.parametrize(
    ("band", "code", "field"),
    [
        ({"store": "level", "range": [0.0, 2.0], "margin": 1.0}, RefusalCode.OUT_OF_RANGE, "margin"),  # half: none left
        ({"store": "level", "range": [2.0, 1.0], "margin": 0.1}, RefusalCode.OUT_OF_RANGE, "range"),
        ({"store": "level", "range": [-1.0, 2.0], "margin": 0.1}, RefusalCode.OUT_OF_RANGE, "range"),
        ({"store": "level", "range": [0.0, 101.0], "margin": 0.1}, RefusalCode.OUT_OF_RANGE, "range"),  # Exec S2
        ({"store": "missing", "range": [0.0, 2.0], "margin": 0.1}, RefusalCode.DANGLING_REFERENCE, "store"),
    ],
)
def test_a_band_needs_a_hysteresis_margin_inside_its_store_s_bounds(band, code, field):
    doc = _probe()
    doc["bands"]["low"] = band
    assert _refused(code, lambda: _build(doc)).field == field


def test_an_effector_range_upside_down_is_refused():
    doc = _probe()
    doc["effectors"]["draw"]["range"] = [6.0, 0.0]
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "range"


def test_a_store_never_sent_has_no_wire_scale():
    doc = _probe()
    doc["stores"]["level"]["wire_scale"] = None
    assert _build(doc).stores["level"].wire_scale is None


@pytest.mark.parametrize("name", ["probe.yml", "a:b.yaml", "..yaml", "-x.yaml", "a b.yaml", "caf\u00e9.yaml"])
def test_need_and_coupling_files_are_named_by_the_rule_a_directory_s_files_are(tmp_path, name):
    # Trust N2: one name rule for a single file and a directory's. Proven by restoring the suffix-only check: the
    # "..yaml", "-x.yaml", "a b.yaml" and "café" cases went red.
    path = tmp_path / name
    path.write_text(PROBE.read_text())
    _refused(RefusalCode.BAD_NAME, lambda: load_need_file(path))
    _refused(RefusalCode.BAD_NAME, lambda: load_coupling_file(path))


def test_the_stand_in_s_and_the_plant_s_parameters_are_kept_apart():
    # Bio-faithful SF-2: the stand-in's set points (ANALOG, moving into Maxim at M20) never share the plant's map.
    need = _build(_probe())
    assert ("set_point" in need.stand_in, "set_point" in need.params) == (True, False)
    # Bio-faithful delta NIT-2: one name in both maps is refused. Proven by dropping the check: this went red.
    doc = _probe()
    doc["stand_in"]["ambient_draw"] = doc["params"]["ambient_draw"]
    assert _refused(RefusalCode.DUPLICATE_KEY, lambda: _build(doc)).field == "stand_in"


def test_need_document_and_coupling_document_spell_out_every_field_of_their_files():
    """The header's registry digest reads these documents (boundaries.md §6.3): a field one of them leaves out is a
    parameter a replay would not compare, so each document's keys are its type's fields, nested types included."""
    need = need_document(load_need_file(PROBE))
    assert list(need) == [f.name for f in dataclasses.fields(NeedFile)]
    assert list(need["stores"]["level"]) == [f.name for f in dataclasses.fields(Store)]  # type: ignore[index]
    assert list(need["effectors"]["draw"]) == [f.name for f in dataclasses.fields(Effector)]  # type: ignore[index]
    assert list(need["bands"]["low"]) == [f.name for f in dataclasses.fields(Band)]  # type: ignore[index]
    assert need["stores"]["level"]["params"] == {"rate": {"value": 0.1, "unit": "g/s"}}  # type: ignore[index]
    coupling = coupling_document(load_coupling_file(COUPLING))
    assert list(coupling) == [f.name for f in dataclasses.fields(CouplingFile)]
    assert coupling["params"] == {"gain": {"value": 0.5, "unit": "1"}}


def test_a_store_over_a_site_set_takes_no_wire_scale():
    doc = _probe()
    doc["stores"]["level"]["site_set"] = "skin"
    refusal = _refused(RefusalCode.BAD_SHAPE, lambda: _build(doc))
    assert refusal.field == "wire_scale"
    doc["stores"]["level"]["wire_scale"] = None
    assert _build(doc).stores["level"].site_set == "skin"


# -- exchanges (need file v2; bodies.md §8.2) --------------------------------------------------------------------------


def test_a_need_file_s_exchange_reads_with_its_target_site_set_and_initial_per_m2():
    need = load_need_file(PROBE)
    assert need.exchanges["heat"] == Exchange("tissue.skin", "skin", {"human": 2.0, "probe": 0.0})


def test_a_version_1_need_file_is_refused_never_migrated():
    doc = _probe()
    doc["version"] = 1
    _refused(RefusalCode.BAD_VERSION, lambda: _build(doc))


def _registry_with(**exchange: Any) -> NeedRegistry:
    doc = _probe()
    doc["exchanges"]["heat"].update(exchange)
    return NeedRegistry(((_build(doc), None),), tick_us=T3.tick_us)


@pytest.mark.parametrize(
    ("exchange", "code"),
    [
        ({"target": "tissue.core"}, RefusalCode.DANGLING_REFERENCE),  # no body law registers it
        ({"target": "probe.level"}, RefusalCode.DANGLING_REFERENCE),  # a need's store is no body law's field
        ({"site_set": "body"}, RefusalCode.OUT_OF_RANGE),  # an initial is per m2 of skin area
    ],
    ids=["unknown-target", "need-field", "not-skin"],
)
def test_an_exchange_into_anything_but_a_body_law_s_skin_field_is_refused_at_registration(exchange, code):
    refused = _refused(code, lambda: _registry_with(**exchange))
    assert refused.field == "exchanges"


def test_a_body_law_lands_its_exchanges_in_code_point_order_of_their_fields():
    doc = _probe()
    doc["exchanges"] = {name: doc["exchanges"]["heat"] for name in ("heat", "Zap", "cool")}
    registry = NeedRegistry(((_build(doc), None),), tick_us=T3.tick_us)
    into = registry.exchanges_into("tissue.skin")
    assert list(into) == ["probe.Zap", "probe.cool", "probe.heat"]  # "Z" < "c" < "h"
    assert set(into.values()) == {registry.needs[0].every}  # each with its need's ticks between writes
    assert registry.exchanges_into("probe.level") == {}
