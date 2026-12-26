"""A need's and a coupling's parameters, read by their formats (`bodies.md` §6.4, §8.2): with ``body.spec``, one of
the two modules of ``core/body`` the file gates may import (``CORE_PUBLIC_SURFACE``, ``sem_stimuli.md`` §7.3, O214
R6).

**A need file** (``data/needs/<name>.yaml``) and **a coupling file** (``data/needs/couplings/<name>.yaml``) hold a
registered module's parameters: its law's name, version and cadence in seconds, its stores (each with its own
parameters), effectors, plant inputs and bands, the plant's named parameters and the stand-in controller's, each with
a unit from ``fields.UNITS``. The module that registers them checks that the names are its own (``bodies.md`` §8.2),
so this module names no need.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.body.spec import BODY_PROVENANCE, MAX_ENTRIES, PARAM, PARAMS, SITE_SETS
from simcore.core.converters import Choice, Unit
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, Identity, ListOf, MapOf, Nested, Real, Schema, Vector, Whole

# -- need and coupling files ------------------------------------------------------------------------------------------

WHOLE_BODY = "body"  # the site set of a store that holds one value for the whole body
I32 = 2**31 - 1  # a needs row's value and an effector's setting are i32 on the wire, at their wire scale (§7.1)
_LAW = Schema(
    (
        Field("name", Identity()),
        Field("version", Whole(0, 2**16 - 1)),
        Field("cadence_s", Real(0.0, 86_400.0, lo_open=True), units="s"),  # whole ticks, judged where the tick is
    )
)
_SCALE = Schema((Field("num", Whole(1, I32)), Field("den", Whole(1, I32))))  # wire value = v * num/den
_INITIAL_VALUE = Schema((Field("archetype", Identity()), Field("value", Real(-1.0e12, 1.0e12))))
# Every value a need file holds says where it came from (world_model §1.1, O281): each initial, range and parameter
# value carries a tag and a source in its entry's ``provenance``. A coupling file's parameters keep `spec.PARAM`.
_INITIAL = Field("initial", ListOf(Nested(_INITIAL_VALUE), MAX_ENTRIES), provenance=BODY_PROVENANCE)
_CITED_PARAM = Schema(tuple(dataclasses.replace(f, provenance=BODY_PROVENANCE) if f.name == "value" else f
                            for f in PARAM.fields))  # fmt: skip
_CITED_PARAMS = dataclasses.replace(PARAMS, convert=MapOf(Identity(), Nested(_CITED_PARAM), MAX_ENTRIES))
_STORE = Schema(
    (
        Field("unit", Unit()),
        Field("site_set", Choice(SITE_SETS)),
        Field("bounds", Vector(2, 1.0e12)),  # physical impossibility only (bodies.md §8.1)
        _INITIAL,
        Field("wire_scale", Nested(_SCALE), nullable=True),  # null: never sent
        _CITED_PARAMS,  # this store's own law parameters (a linear law's rate, say), checked by the registering module
    )
)
# An effector holds a value from `join` on: its per-archetype initial, until a controller first sets it and again
# after `agent_failed` (O214 R2). Effectors are whole-body, which real vasomotor and sweat control is not: ANALOG.
_EFFECTOR = Schema(
    (
        Field("unit", Unit()),
        Field("range", Vector(2, 1.0e12), provenance=BODY_PROVENANCE),
        _INITIAL,
        Field("wire_scale", Nested(_SCALE)),
    )
)
_BAND = Schema(
    (Field("store", Identity()), Field("range", Vector(2, 1.0e12)), Field("margin", Real(0.0, lo_open=True)))
)
# An exchange (need file v2, bodies.md §8.2; O277 C3): energy a need's law writes per point into a body law's field,
# J per writer step, which the target's law lands at its next step; its initial per archetype is J per m2 of each
# point's area (Wire W-3), written at `join`. The registry refuses a target that isn't a body-law field.
_EXCHANGE = Schema((Field("target", Identity()), Field("site_set", Choice(SITE_SETS)), _INITIAL))
_NAMED = Schema((Field("name", Identity()),))
_EMPTY: Mapping[str, object] = MappingProxyType({})
NEED_FILE = Format(
    "need file",
    2,
    Schema(
        (
            Field("law", Nested(_LAW)),
            Field("stores", MapOf(Identity(), Nested(_STORE), MAX_ENTRIES)),
            Field("effectors", MapOf(Identity(), Nested(_EFFECTOR), MAX_ENTRIES), required=False, default=_EMPTY),
            Field("plant_inputs", ListOf(Nested(_NAMED), MAX_ENTRIES), required=False, default=()),
            Field("exchanges", MapOf(Identity(), Nested(_EXCHANGE), MAX_ENTRIES), required=False, default=_EMPTY),
            # the player's cues only (bodies.md §8.2): no law and no stand-in reads a band; an NPC's thresholds are
            # Maxim's (Bio-faithful SF-3)
            Field("bands", MapOf(Identity(), Nested(_BAND), MAX_ENTRIES), required=False, default=_EMPTY),
            _CITED_PARAMS,  # the plant's: the world's physics
            # the stand-in controller's set points and gains: ANALOG, read only by the stand-in, and moving into
            # Maxim unchanged at M20 (O201 R1; Bio-faithful SF-2)
            Field("stand_in", MapOf(Identity(), Nested(_CITED_PARAM), MAX_ENTRIES), required=False, default=_EMPTY),
        )
    ),
    refused={1: "need file v2 adds exchanges (O277 C3); a repo-only format is updated, never migrated"},
)
COUPLING_FILE = Format("coupling file", 1, Schema((Field("law", Nested(_LAW)), PARAMS)))


@dataclass(frozen=True)
class Range:
    """A closed interval, lo below hi."""

    lo: float
    hi: float


@dataclass(frozen=True)
class Store:
    """A need's store (bodies.md §8.2): its unit, site set, physical bounds, initial value by archetype, wire scale
    as an integer rational (None: never sent) and its own law parameters."""

    unit: str
    site_set: str
    bounds: Range
    initial: Mapping[str, float]
    wire_scale: tuple[int, int] | None
    params: Mapping[str, Mapping[str, object]]


@dataclass(frozen=True)
class Effector:
    """A need's effector (bodies.md §6.4): its unit, the range ``regulate`` may set, its value by archetype from
    ``join`` until a controller sets it (O214 R2), and its wire scale."""

    unit: str
    range: Range
    initial: Mapping[str, float]
    wire_scale: tuple[int, int]


@dataclass(frozen=True)
class Exchange:
    """A need's exchange into a body law's field (bodies.md §8.2): its target field, its site set, and its initial
    per archetype in J per m2 of each point's area, written at `join`."""

    target: str
    site_set: str
    initial: Mapping[str, float]


@dataclass(frozen=True)
class Band:
    """A player's cue on one store (bodies.md §8.2): its range and its hysteresis margin. No law reads it."""

    store: str
    range: Range
    margin: float


@dataclass(frozen=True)
class NeedFile:
    """A need's parameters, read by ``NEED_FILE``: everything its module's law, stores, effectors, plant inputs,
    bands and stand-in are given, by name. The module checks the names are its own when it registers."""

    name: str
    law: Mapping[str, object]
    stores: Mapping[str, Store]
    effectors: Mapping[str, Effector]
    plant_inputs: tuple[str, ...]
    exchanges: Mapping[str, Exchange]
    bands: Mapping[str, Band]
    params: Mapping[str, Mapping[str, object]]
    stand_in: Mapping[str, Mapping[str, object]]

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str) -> NeedFile:
        what = f"need {name}"
        stores = {s: _store(v, f"{what}: store {s}") for s, v in _entries(doc, "stores")}
        if not stores:
            raise Refused(f"{what}: declares no store", code=RefusalCode.MISSING_FIELD, field="stores")
        plant = tuple(str(p["name"]) for p in doc["plant_inputs"])  # type: ignore[attr-defined]
        if len(set(plant)) != len(plant):
            raise Refused(f"{what}: a plant input is named twice", code=RefusalCode.DUPLICATE_KEY, field="plant_inputs")
        if set(doc["params"]) & set(doc["stand_in"]):  # type: ignore[call-overload]  # the format read two mappings
            message = f"{what}: a parameter is named in both params and stand_in, the plant's and the controller's"
            raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field="stand_in")  # Bio-faithful delta NIT-2
        return cls(
            name=name,
            law=doc["law"],  # type: ignore[arg-type]
            stores=MappingProxyType(stores),
            effectors=MappingProxyType(
                {e: _effector(v, f"{what}: effector {e}") for e, v in _entries(doc, "effectors")}
            ),
            plant_inputs=plant,
            exchanges=MappingProxyType(
                {x: _exchange(v, f"{what}: exchange {x}") for x, v in _entries(doc, "exchanges")}
            ),
            bands=MappingProxyType({b: _band(v, stores, f"{what}: band {b}") for b, v in _entries(doc, "bands")}),
            params=_values(doc["params"]),
            stand_in=_values(doc["stand_in"]),
        )


def _entries(doc: Mapping[str, object], key: str) -> list[tuple[str, Mapping[str, object]]]:
    return list(doc[key].items())  # type: ignore[attr-defined]  # the format read a mapping of mappings


def _range(pair: object, what: str, field: str) -> Range:
    ends: tuple[float, float] = pair  # type: ignore[assignment]  # the format read a pair of floats
    lo, hi = ends
    if not lo < hi:
        raise Refused(f"{what} must run from low to high, got {[lo, hi]}", code=RefusalCode.OUT_OF_RANGE, field=field)
    return Range(lo, hi)


def _initial(listed: object, within: Range, what: str) -> Mapping[str, float]:
    """Each archetype's initial value, given once and within ``within``; at least one, since a body joins with its
    archetype's (O214 R2; which archetypes a need must cover is checked where bodies join, checklist "Step 5b")."""
    if not listed:
        raise Refused(f"{what}: gives no archetype an initial value", code=RefusalCode.MISSING_FIELD, field="initial")
    initial: dict[str, float] = {}
    for entry in listed:  # type: ignore[attr-defined]
        archetype, value = str(entry["archetype"]), float(entry["value"])
        if archetype in initial:
            message = f"{what}: the initial value for {archetype} is given twice"
            raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field="initial")
        if not within.lo <= value <= within.hi:
            message = f"{what}: the initial value for {archetype}, {value:g}, is outside [{within.lo:g}, {within.hi:g}]"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="initial")
        initial[archetype] = value
    return MappingProxyType(dict(sorted(initial.items())))


def _scale(doc: object, within: Range, what: str) -> tuple[int, int] | None:
    """A wire scale whose every value in ``within`` fits the wire's i32 (Trust S3), or None for a store never sent."""
    if doc is None:
        return None
    num, den = int(doc["num"]), int(doc["den"])  # type: ignore[index]
    if max(abs(within.lo), abs(within.hi)) * num / den > I32:
        message = f"{what}: [{within.lo:g}, {within.hi:g}] at {num}/{den} leaves the wire's i32"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="wire_scale")
    return num, den


def _store(doc: Mapping[str, object], what: str) -> Store:
    bounds = _range(doc["bounds"], f"{what} bounds", "bounds")
    if doc["wire_scale"] is not None and doc["site_set"] != WHOLE_BODY:  # a needs row holds one value (bodies.md §7.1)
        message = f"{what}: a store over the {doc['site_set']} points has no needs row, so it takes no wire scale"
        raise Refused(message, code=RefusalCode.BAD_SHAPE, field="wire_scale")
    return Store(
        unit=str(doc["unit"]),
        site_set=str(doc["site_set"]),
        bounds=bounds,
        initial=_initial(doc["initial"], bounds, what),
        wire_scale=_scale(doc["wire_scale"], bounds, what),
        params=_values(doc["params"]),
    )


def _values(params: object) -> Mapping[str, Mapping[str, object]]:
    """Parameters as their values and units: each one's provenance is checked where it is read (world_model §1.1)
    and kept in the file, not in what the laws and the header's registry digest are given. No replay identity holds a
    citation (boundaries.md §6.3, O286): an archetype's entry digests its document `uncited` likewise."""
    read: Mapping[str, Mapping[str, object]] = params  # type: ignore[assignment]  # the format read a mapping
    return MappingProxyType({k: MappingProxyType({"value": v["value"], "unit": v["unit"]}) for k, v in read.items()})


def _effector(doc: Mapping[str, object], what: str) -> Effector:
    span = _range(doc["range"], f"{what} range", "range")
    scale = _scale(doc["wire_scale"], span, what)
    return Effector(
        unit=str(doc["unit"]),
        range=span,
        initial=_initial(doc["initial"], span, what),
        wire_scale=scale,  # type: ignore[arg-type]
    )


_ANY = Range(-1.0e12, 1.0e12)  # an exchange's initial is energy per area, signed; the format's bound is the only one


def _exchange(doc: Mapping[str, object], what: str) -> Exchange:
    return Exchange(
        target=str(doc["target"]), site_set=str(doc["site_set"]), initial=_initial(doc["initial"], _ANY, what)
    )


def _band(doc: Mapping[str, object], stores: Mapping[str, Store], what: str) -> Band:
    """A band names one of its need's stores, lies within its bounds, and its hysteresis margin fits inside it."""
    store = stores.get(str(doc["store"]))
    if store is None:
        raise Refused(f"{what}: names no store of this need", code=RefusalCode.DANGLING_REFERENCE, field="store")
    band = _range(doc["range"], f"{what} range", "range")
    if band.lo < store.bounds.lo or band.hi > store.bounds.hi:
        raise Refused(f"{what}: its range leaves its store's bounds", code=RefusalCode.OUT_OF_RANGE, field="range")
    margin = float(doc["margin"])  # type: ignore[arg-type]
    if not margin < (band.hi - band.lo) / 2:
        message = f"{what}: its hysteresis margin must be under half its range"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="margin")
    return Band(store=str(doc["store"]), range=band, margin=margin)


@dataclass(frozen=True)
class CouplingFile:
    """A coupling's parameters, read by ``COUPLING_FILE``: its law and named parameters (bodies.md §8.2)."""

    name: str
    law: Mapping[str, object]
    params: Mapping[str, Mapping[str, object]]

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str) -> CouplingFile:
        return cls(name=name, law=doc["law"], params=doc["params"])  # type: ignore[arg-type]


# -- as plain data, for the header's registry digest (boundaries.md §6.3) --------------------------------------------


def need_document(f: NeedFile) -> dict[str, object]:
    """A need file as plain data, every field of it (a test holds this to ``NeedFile``'s fields)."""
    return {
        "name": f.name,
        "law": _plain_doc(f.law),
        "stores": {name: _store_doc(s) for name, s in f.stores.items()},
        "effectors": {name: _effector_doc(e) for name, e in f.effectors.items()},
        "plant_inputs": list(f.plant_inputs),
        "exchanges": {name: _exchange_doc(x) for name, x in f.exchanges.items()},
        "bands": {name: _band_doc(b) for name, b in f.bands.items()},
        "params": _plain_doc(f.params),
        "stand_in": _plain_doc(f.stand_in),
    }


def coupling_document(f: CouplingFile) -> dict[str, object]:
    """A coupling file as plain data, every field of it."""
    return {"name": f.name, "law": _plain_doc(f.law), "params": _plain_doc(f.params)}


def _store_doc(s: Store) -> dict[str, object]:
    scale = None if s.wire_scale is None else list(s.wire_scale)
    return {
        "unit": s.unit, "site_set": s.site_set, "bounds": _range_doc(s.bounds), "initial": _plain_doc(s.initial),
        "wire_scale": scale, "params": _plain_doc(s.params),
    }  # fmt: skip


def _effector_doc(e: Effector) -> dict[str, object]:
    initial, scale = _plain_doc(e.initial), list(e.wire_scale)
    return {"unit": e.unit, "range": _range_doc(e.range), "initial": initial, "wire_scale": scale}


def _exchange_doc(x: Exchange) -> dict[str, object]:
    return {"target": x.target, "site_set": x.site_set, "initial": _plain_doc(x.initial)}


def _band_doc(b: Band) -> dict[str, object]:
    return {"store": b.store, "range": _range_doc(b.range), "margin": b.margin}


def _range_doc(r: Range) -> list[float]:
    return [r.lo, r.hi]


def _plain_doc(value: object) -> object:
    """Read-only mappings as dicts, the scalars as they are: every value a need or coupling file holds is one."""
    if isinstance(value, Mapping):
        return {str(k): _plain_doc(v) for k, v in value.items()}
    return value
