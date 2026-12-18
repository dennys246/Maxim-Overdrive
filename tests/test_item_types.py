"""Item types and their numbers (bodies.md §5.1, O176): the shipped files load, every refusal the item-type loader
owes is tested, and the type index only ever grows at its end.

The generated walk in ``tests/test_formats.py`` feeds every field each value its converter refuses; this module holds
the rules a schema can't state (an act offered twice, a cost past the capacity, a type the index lacks)."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml

from simcore.adapters.loaders import load_item_types
from simcore.core.item_types import (
    ITEM_TYPE,
    ITEM_TYPE_INDEX,
    MAX_ITEM_TYPES,
    Consumable,
    ItemType,
    ItemTypes,
    type_numbers,
)
from simcore.core.refusals import RefusalCode, Refused

ROOT = Path(__file__).resolve().parents[1]
ITEMS = ROOT / "content" / "items"
GOLDEN = ROOT / "tests" / "fixtures" / "items" / "type_index_golden.txt"


def _doc(name: str) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load((ITEMS / f"{name}.yaml").read_text())
    return doc


def _type(doc: dict[str, Any], name: str = "probe") -> ItemType:
    return ItemType.from_document(ITEM_TYPE.read(doc, name), name=name, number=1)


def _refused(code: RefusalCode, call: Any) -> Refused:
    with pytest.raises(Refused) as caught:
        call()
    assert caught.value.code is code, caught.value
    return caught.value


def test_the_shipped_item_types_load_with_their_numbers_acts_and_consumables():
    types = load_item_types(ITEMS)
    assert dict(types.numbers) == {"torch": 1, "extinguisher": 2}
    torch, extinguisher = types.types[1], types.types[2]
    assert (torch.name, torch.radius_mm, list(torch.acts), torch.consumable) == ("torch", 25, ["kindle"], None)
    assert set(torch.acts["kindle"]) == {"power_w", "radius_m", "max_duration_s", "restrike_s"}
    assert (extinguisher.name, list(extinguisher.acts)) == ("extinguisher", ["douse"])
    assert extinguisher.consumable == Consumable(name="co2", unit="g", capacity=2000, per_act=200)


def test_the_type_index_only_ever_grows_at_its_end():
    # O176: a type's number is its line, forever. The golden is every name ever listed, in order; the index must begin
    # with it. Proven by inserting a name mid-list in type_index.yaml: this went red. Append a name to both together.
    golden = GOLDEN.read_text().split()
    listed = list(type_numbers(ITEM_TYPE_INDEX.read(_index(), "index")))
    assert listed[: len(golden)] == golden
    assert listed == golden, "a type was appended: append it to the golden too"


def _index() -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load((ITEMS / "type_index.yaml").read_text())
    return doc


def test_a_name_listed_twice_in_the_index_is_refused():
    doc = _index()
    doc["types"].append({"name": "torch"})
    error = _refused(RefusalCode.DUPLICATE_KEY, lambda: type_numbers(ITEM_TYPE_INDEX.read(doc, "index")))
    assert error.field == "types"  # a name we wrote, never the listed one (Trust S4)


def test_the_index_holds_at_most_one_type_per_u8_number():
    # Architecture A5, Trust S2: `item` is the items table's u8 (bodies.md §7.1), 0 for none, so 255 types at most.
    doc: dict[str, Any] = {"version": 1, "types": [{"name": f"t{i}"} for i in range(MAX_ITEM_TYPES)]}
    assert max(type_numbers(ITEM_TYPE_INDEX.read(doc, "index")).values()) == 255
    doc["types"].append({"name": "t255"})
    _refused(RefusalCode.OVER_BUDGET, lambda: ITEM_TYPE_INDEX.read(doc, "index"))


def test_an_item_directory_is_counted_before_its_index_is_read(tmp_path):
    # Executor N4, Wire N3: listed and held to one entry per type number and the index before any file is read.
    (tmp_path / "type_index.yaml").write_text("not: [valid")  # never read: the count refuses first
    for i in range(MAX_ITEM_TYPES + 1):
        (tmp_path / f"t{i}.yaml").write_text("")
    _refused(RefusalCode.OVER_BUDGET, lambda: load_item_types(tmp_path))


def test_a_full_item_directory_of_255_types_and_its_index_loads(tmp_path):
    # Executor delta X1: the count's bound is the types plus the index; without the index's one it refused a full world
    names = [f"t{i}" for i in range(MAX_ITEM_TYPES)]
    (tmp_path / "type_index.yaml").write_text(yaml.safe_dump({"version": 1, "types": [{"name": n} for n in names]}))
    for name in names:
        (tmp_path / f"{name}.yaml").write_text((ITEMS / "torch.yaml").read_text())
    types = load_item_types(tmp_path)
    assert (len(types.types), types.numbers["t254"]) == (MAX_ITEM_TYPES, 255)


def test_a_type_the_index_lacks_is_refused_and_a_retired_type_keeps_its_number(tmp_path):
    (tmp_path / "type_index.yaml").write_text("version: 1\ntypes: [{name: old}, {name: torch}]\n")
    (tmp_path / "torch.yaml").write_text((ITEMS / "torch.yaml").read_text())
    types = load_item_types(tmp_path)  # `old` is retired: a line, no file
    assert (types.numbers["torch"], types.types[2].name, 1 in types.types) == (2, "torch", False)
    (tmp_path / "lamp.yaml").write_text((ITEMS / "torch.yaml").read_text())
    error = _refused(RefusalCode.UNKNOWN_KIND, lambda: load_item_types(tmp_path))
    assert (error.field, "'lamp'" in str(error)) == (None, True)  # the name is input: in the message (Trust S4)


def test_an_item_directory_refuses_anything_but_yaml_files_and_needs_its_index(tmp_path):
    (tmp_path / "type_index.yaml").write_text("version: 1\ntypes: []\n")
    (tmp_path / "notes.txt").write_text("x")
    assert "is not an item type file" in str(_refused(RefusalCode.BAD_NAME, lambda: load_item_types(tmp_path)))
    (tmp_path / "notes.txt").unlink()
    assert dict(load_item_types(tmp_path).types) == {}
    (tmp_path / "type_index.yaml").unlink()
    with pytest.raises(FileNotFoundError):
        load_item_types(tmp_path)


def test_more_than_three_acts_are_refused():
    doc = _doc("torch")
    doc["acts"] = [{"kind": "kindle", **doc["acts"][0]}, {"kind": "douse"}] * 2
    _refused(RefusalCode.OVER_BUDGET, lambda: _type(doc))


@pytest.mark.parametrize("kind", ["move", "strike", "imagine", "grab", "regulate", "ignite"])
def test_an_act_that_is_not_held_is_refused(kind):
    doc = _doc("extinguisher")
    doc["acts"] = [{"kind": kind}]
    _refused(RefusalCode.UNKNOWN_KIND, lambda: _type(doc))


def test_an_item_offering_no_act_or_one_act_twice_is_refused():
    doc = _doc("extinguisher")
    doc["acts"] = []
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _type(doc)).field == "acts"
    doc["acts"] = [{"kind": "douse"}, {"kind": "douse"}]
    assert _refused(RefusalCode.DUPLICATE_KEY, lambda: _type(doc)).field == "acts"


def test_more_than_one_consumable_is_refused():
    doc = _doc("extinguisher")
    doc["consumable"] = [doc["consumable"], {**doc["consumable"], "name": "water"}]
    _refused(RefusalCode.BAD_SHAPE, lambda: _type(doc))


@pytest.mark.parametrize("unit", ["grams", "kelvin", "G", ""])
def test_a_consumable_unit_outside_the_vocabulary_is_refused(unit):
    doc = _doc("extinguisher")
    doc["consumable"]["unit"] = unit
    _refused(RefusalCode.UNKNOWN_KIND, lambda: _type(doc))


def test_an_act_costing_more_than_the_capacity_is_refused():
    doc = copy.deepcopy(_doc("extinguisher"))
    doc["consumable"]["per_act"] = doc["consumable"]["capacity"] + 1
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _type(doc)).field == "per_act"
    doc["consumable"]["per_act"] = doc["consumable"]["capacity"]  # Executor N1: one act may spend it all
    consumable = _type(doc).consumable
    assert consumable is not None
    assert consumable.per_act == consumable.capacity


def test_a_radius_rounds_half_to_even_once_and_one_rounding_to_under_1_mm_is_refused():
    doc = _doc("torch")
    doc["radius_m"] = 0.0025  # 2.5 mm: the even millimetre
    assert _type(doc).radius_mm == 2
    for radius in (0.0004, 0.0005):  # 0.5 mm rounds half to even, to 0 (Trust N3)
        doc["radius_m"] = radius
        error = _refused(RefusalCode.OUT_OF_RANGE, lambda: _type(doc))
        assert (error.field, "rounds to under 1 mm" in str(error)) == ("radius_m", True)


def test_types_build_in_number_order_whatever_order_their_documents_arrive_in():
    torch, extinguisher = (ITEM_TYPE.read(_doc(n), n) for n in ("torch", "extinguisher"))
    numbers = {"torch": 1, "extinguisher": 2}
    built = ItemTypes.build(numbers, {"extinguisher": extinguisher, "torch": torch})
    assert list(built.types) == [1, 2]
