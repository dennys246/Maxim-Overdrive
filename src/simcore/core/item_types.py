"""Item types and their permanent numbers (`docs/design/bodies.md` §5.1, O171, O176): data, read by their formats.

An item type (``content/items/<name>.yaml``) is the held thing's physics: its radius, its mass, the one to three held
acts it offers (``bodies.md`` §6.1), each with the item's maximum for that act, and at most one consumable. Its number
is its 1-based line in the append-only ``content/items/type_index.yaml``: a retired type keeps its line, so no number
is reused, and a type the list lacks is refused. ``held_type`` and the items table's ``item`` column carry it.

This module holds the types' formats and nothing of the world's state, so the file gates may import it
(``CORE_PUBLIC_SURFACE``, ``sem_stimuli.md`` §7.3). The item table itself (its instances, their holders and charges)
is world state, in a module of its own that the gates may not import (5b PR 2). Items sit outside ``core/body`` and
``body-protected`` (``bodies.md`` §2), so K1's and fire's laws may read resting items.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.checks import shown
from simcore.core.converters import Unit
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, Identity, ListOf, Nested, Real, Schema, Tagged, Whole

MAX_ACTS = 3  # bodies.md §5.1: one to three held acts (M1, M2 and shift+M1 in the author's reading of O171 R3)
MAX_ITEM_TYPES = 2**8 - 1  # a type number is the items table's u8 `item` (bodies.md §7.1); 0 means none
MAX_CHARGE = 2**31 - 1  # a charge is an i32 on the wire, -2**31 reserved for "not yours" (bodies.md §7.2)

# The held acts' item maxima (tile §3.2). `kindle` at 5b is the sphere deposit's: its power and radius, how long one
# pilot may burn and how soon the holder may strike again, in world seconds (never ticks); 6.1b's version replaces it
# with torch_pilot.md §6's. `douse` carries no magnitude, so it has no maximum: its cost is the consumable's.
KINDLE = Schema(
    (
        Field("power_w", Real(0.0, 1.0e9, lo_open=True), units="W"),
        Field("radius_m", Real(0.2, 3.0), units="m"),  # the sphere's 0.2 m floor, the coarsest cell (tile §3.2)
        Field("max_duration_s", Real(0.0, 3600.0, lo_open=True), units="s"),
        Field("restrike_s", Real(0.0, 3600.0), units="s"),
    )
)
DOUSE = Schema(())
HELD_ACTS = MappingProxyType({"kindle": KINDLE, "douse": DOUSE})  # bodies.md §6.1's held acts

CONSUMABLE = Schema(
    (
        Field("name", Identity()),
        Field("unit", Unit()),
        # the charge is an integer in the unit (bodies.md §5.1), so the capacity and each act's cost are too
        Field("capacity", Whole(1, MAX_CHARGE)),
        Field("per_act", Whole(1, MAX_CHARGE)),
    )
)

ITEM_TYPE = Format(
    "item type",
    1,
    Schema(
        (
            Field("radius_m", Real(0.0, 1.0, lo_open=True), units="m"),
            Field("mass_kg", Real(0.0, 100.0, lo_open=True), units="kg"),
            Field("acts", ListOf(Tagged("kind", "", HELD_ACTS), MAX_ACTS)),
            Field("consumable", Nested(CONSUMABLE), required=False, nullable=True),
        )
    ),
)

ITEM_TYPE_INDEX = Format(
    "item type index",
    1,
    Schema((Field("types", ListOf(Nested(Schema((Field("name", Identity()),))), MAX_ITEM_TYPES)),)),
)


@dataclass(frozen=True)
class Consumable:
    """What an item's acts spend: its name, its unit (``fields.UNITS``), its capacity and each act's cost, integers."""

    name: str
    unit: str
    capacity: int
    per_act: int


@dataclass(frozen=True)
class ItemType:
    """One item type, read by ``ITEM_TYPE``: its number, its name, its radius in whole millimetres (rounded half to
    even once, at load, as ``scene.to_mm`` rounds), its mass, its held acts by kind in authored order, with each act's
    maximum, and its consumable or ``None``."""

    number: int
    name: str
    radius_mm: int
    mass_kg: float
    acts: Mapping[str, Mapping[str, object]]
    consumable: Consumable | None

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str, number: int) -> ItemType:
        acts = _acts(doc["acts"], name)  # type: ignore[arg-type]  # ITEM_TYPE read it as a list of mappings
        radius_mm = round(float(doc["radius_m"]) * 1000)  # type: ignore[arg-type]  # the format read a float
        if radius_mm < 1:
            message = f"item type {name}: radius_m {shown(doc['radius_m'])} rounds to under 1 mm"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="radius_m")
        consumable = doc["consumable"]
        return cls(
            number=number,
            name=name,
            radius_mm=radius_mm,
            mass_kg=float(doc["mass_kg"]),  # type: ignore[arg-type]
            acts=acts,
            consumable=None if consumable is None else _consumable(consumable, name),  # type: ignore[arg-type]
        )


def _acts(listed: Sequence[Mapping[str, object]], name: str) -> Mapping[str, Mapping[str, object]]:
    """The acts by kind, in authored order: at least one, each kind once."""
    if not listed:
        message = f"item type {name}: offers no act (one to {MAX_ACTS})"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="acts")
    kinds = [str(a["kind"]) for a in listed]
    if len(set(kinds)) != len(kinds):
        message = f"item type {name}: an act is offered twice: {kinds}"
        raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field="acts")
    return MappingProxyType(
        {k: MappingProxyType({f: v for f, v in a.items() if f != "kind"}) for k, a in zip(kinds, listed, strict=True)}
    )


def _consumable(doc: Mapping[str, object], name: str) -> Consumable:
    capacity, per_act = int(doc["capacity"]), int(doc["per_act"])  # type: ignore[call-overload]
    if per_act > capacity:
        message = f"item type {name}: an act costs {per_act}, past the consumable's capacity {capacity}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="per_act")
    return Consumable(name=str(doc["name"]), unit=str(doc["unit"]), capacity=capacity, per_act=per_act)


def type_numbers(doc: Mapping[str, object]) -> Mapping[str, int]:
    """Each type name's permanent number, its 1-based line in the index (``ITEM_TYPE_INDEX`` read it), or a Refused
    for a name listed twice (``bodies.md`` §5.1, O176)."""
    names = [str(t["name"]) for t in doc["types"]]  # type: ignore[attr-defined]
    seen: set[str] = set()
    for n in names:
        if n in seen:
            raise Refused(f"item type index: {shown(n)} is listed twice", code=RefusalCode.DUPLICATE_KEY, field="types")
        seen.add(n)
    return MappingProxyType({n: i for i, n in enumerate(names, start=1)})


@dataclass(frozen=True)
class ItemTypes:
    """Every item type a world may hold, by number, and the index's names (a retired type has a line, not a file)."""

    numbers: Mapping[str, int]
    types: Mapping[int, ItemType]

    @classmethod
    def build(cls, numbers: Mapping[str, int], documents: Mapping[str, Mapping[str, object]]) -> ItemTypes:
        """The types read from ``documents`` (each by ``ITEM_TYPE``, keyed by its file's name), numbered by the
        index, or a Refused naming a type the index lacks."""
        types: dict[int, ItemType] = {}
        for name in sorted(documents):  # code-point order: the same on every machine
            if name not in numbers:
                message = f"item type {shown(name)} is not in the type index (content/items/type_index.yaml)"
                raise Refused(message, code=RefusalCode.UNKNOWN_KIND)  # the name is input: it stays in the message
            types[numbers[name]] = ItemType.from_document(documents[name], name=name, number=numbers[name])
        return cls(numbers=MappingProxyType(dict(numbers)), types=MappingProxyType(dict(sorted(types.items()))))
