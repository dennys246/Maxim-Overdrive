"""Need and coupling files (bodies.md §8.2, §8.4): the test-only need's fixture loads, and every rejection path a
schema can't state is tested here. The generated walk (``tests/test_formats.py``) covers each field's own refusals:
an unknown unit, missing bounds, a margin not above zero. The need registry and its laws join in 5b PR 3."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from simcore.adapters.loaders import load_coupling_file, load_need_file
from simcore.core.body.spec import COUPLING_FILE, NEED_FILE, CouplingFile, NeedFile, Range, Store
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
    assert need.stores["level"] == Store("g", "body", Range(0.0, 100.0), {"human": 10.0, "probe": 10.0}, (1, 1))
    assert (need.plant_inputs, list(need.effectors), list(need.bands)) == (("capacity",), ["draw"], ["low"])
    assert need.params["rate"]["unit"] == "g/s"


def test_a_coupling_file_loads_by_name():
    coupling = load_coupling_file(COUPLING)
    assert coupling == CouplingFile("probe_coupling", coupling.law, coupling.params)
    assert (coupling.law["name"], coupling.params["gain"]["value"]) == ("probe_cap", 0.5)
    assert COUPLING_FILE.read(yaml.safe_load(COUPLING.read_text()), "c")["law"] == coupling.law


@pytest.mark.parametrize("unit", ["grams", "kelvin", "W/m2", ""])
def test_a_unit_outside_the_vocabulary_is_refused_wherever_a_need_file_names_one(unit):
    # sim_core.md §6, O176. Proven by adding "grams" to fields.UNITS: the "grams" case went red.
    for path in (("stores", "level"), ("effectors", "draw"), ("params", "rate")):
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


@pytest.mark.parametrize(
    "initial",
    [
        [{"archetype": "human", "value": 101.0}],
        [{"archetype": "human", "value": 1.0}, {"archetype": "human", "value": 2.0}],
    ],
)
def test_an_initial_value_outside_the_bounds_or_given_twice_is_refused(initial):
    doc = _probe()
    doc["stores"]["level"]["initial"] = initial
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "initial"


def test_a_need_with_no_store_or_a_plant_input_named_twice_is_refused():
    doc = _probe()
    doc["stores"] = {}
    _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))
    doc = _probe()
    doc["plant_inputs"].append({"name": "capacity"})
    _refused(RefusalCode.DUPLICATE_KEY, lambda: _build(doc))


@pytest.mark.parametrize(
    ("band", "code", "field"),
    [
        ({"store": "level", "range": [0.0, 2.0], "margin": 1.0}, RefusalCode.OUT_OF_RANGE, "margin"),  # half: none left
        ({"store": "level", "range": [2.0, 1.0], "margin": 0.1}, RefusalCode.OUT_OF_RANGE, None),
        ({"store": "level", "range": [-1.0, 2.0], "margin": 0.1}, RefusalCode.OUT_OF_RANGE, "range"),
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
    _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc))


def test_a_store_never_sent_has_no_wire_scale():
    doc = _probe()
    doc["stores"]["level"]["wire_scale"] = None
    assert _build(doc).stores["level"].wire_scale is None


@pytest.mark.parametrize("name", ["probe.yml", "a:b.yaml"])
def test_need_and_coupling_files_must_be_yaml_named_by_an_identity_key(tmp_path, name):
    path = tmp_path / name
    path.write_text(PROBE.read_text())
    code = RefusalCode.BAD_NAME if name.endswith(".yml") else RefusalCode.BAD_IDENTITY_KEY
    _refused(code, lambda: load_need_file(path))
    _refused(code, lambda: load_coupling_file(path))
