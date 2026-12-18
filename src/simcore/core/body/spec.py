"""A body's data, read by its formats (`bodies.md` §3, §4, §8.2; `sem_stimuli.md` §3.1, §7.1): the archetype, the
body instance, and the need and coupling files' parameters.

The grammar is engine code; archetypes, instances and need files are game data (``boundaries.md`` §2.1). This is the
one module of ``core/body`` the file gates may import (``CORE_PUBLIC_SURFACE`` gains ``body.spec``), so each format a
gate reads is declared here, and the store, the laws and the needs that use them sit above it (``body-layers``).

**The archetype** declares, in body-local metres (origin at the centre of the feet, x along ``facing``, y to its left,
z up), its radius, its gaze range, its site sets' points and its postures, each posing every point. Lengths become
integer micrometres at load (``subcell_solids.md`` §2.1's quantum), angles integer milliradians, and each posture's
walking speed a step in whole millimetres per tick, refused unless it is below the radius (tile §2.3: sliding can't
tunnel), so the loader takes the tick. The first posture is the one a body joins in; its ``reach_m`` must be below
its shoulders, so a point on the floor needs another (O194 R4).

**A need file** (``data/needs/<name>.yaml``) and **a coupling file** (``data/needs/couplings/<name>.yaml``) hold a
registered module's parameters: its law's name, version and cadence in seconds, its stores, effectors, plant inputs
and bands, and named parameters, each with a unit from ``fields.UNITS``. The module that registers them checks that
the names are its own (``bodies.md`` §8.2), so this module names no need.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.converters import Choice
from simcore.core.fields import UNITS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, Identity, ListOf, MapOf, Nested, Real, Schema, Vector, Whole

# sem_stimuli.md §3.1's site sets, in its order. `body` is a whole-body store's site; `joints` holds the shoulders.
SITE_SETS = ("skin", "eyes", "ears", "nostrils", "mouth", "head", "joints", "body")
SHOULDERS = ("shoulder_left", "shoulder_right")  # bodies.md §3.2: reach is from either (O194)
SKIN_LAYERS = 3  # epidermis, dermis, subcutis: each skin point's depths, the column 5b's one node spans (O201)
MAX_POINTS = 256
MAX_POSTURES = 16
MAX_ENTRIES = 64
UM_PER_M = 1_000_000
MAX_BODY_M = 3.0  # no site, height or reach past 3 m from the feet: a body fits a 3 m cylinder
PARAM = Schema((Field("value", Real(-1.0e12, 1.0e12)), Field("unit", Choice(tuple(UNITS)))))
PARAMS = Field("params", MapOf(Identity(), Nested(PARAM), MAX_ENTRIES), required=False, default=MappingProxyType({}))

# -- the archetype ----------------------------------------------------------------------------------------------------

_POINT = Schema((Field("id", Identity()),))
_SKIN_POINT = Schema(
    (
        Field("id", Identity()),
        Field("region", Identity()),
        Field("area_m2", Real(0.0, 1.0, lo_open=True), units="m2"),
        Field("depths_m", Vector(SKIN_LAYERS, 0.05, positive=True), units="m"),  # each layer's bottom, rising
    )
)
_POSE = Schema((Field("at_m", Vector(3, MAX_BODY_M), units="m"), Field("normal", Vector(3, 1.0))))
_SITES = Schema(tuple(Field(s, ListOf(Nested(_SKIN_POINT if s == "skin" else _POINT), MAX_POINTS)) for s in SITE_SETS))
_POSES = Schema(tuple(Field(s, MapOf(Identity(), Nested(_POSE), MAX_POINTS)) for s in SITE_SETS))
_POSTURE = Schema(
    (
        Field("height_m", Real(0.2, MAX_BODY_M), units="m"),
        Field("speed_m_s", Real(0.0, 10.0, lo_open=True), units="m/s"),
        Field("reach_m", Real(0.0, MAX_BODY_M, lo_open=True), units="m"),
        Field("poses", Nested(_POSES)),
    )
)
_GAZE = Schema((Field("yaw_rad", Vector(2, math.pi)), Field("pitch_rad", Vector(2, math.pi / 2))))
ARCHETYPE = Format(
    "body archetype",
    1,
    Schema(
        (
            Field("radius_m", Real(0.05, 1.0), units="m"),
            Field("gaze", Nested(_GAZE)),
            Field("sites", Nested(_SITES)),
            Field("postures", MapOf(Identity(), Nested(_POSTURE), MAX_POSTURES)),
            PARAMS,  # the body laws' parameters (tissue, irradiance), named and checked by those laws (5b PR 3)
        )
    ),
)


@dataclass(frozen=True)
class Pose:
    """A site point in one posture: its position in integer micrometres, body-local, and its unit normal."""

    at_um: tuple[int, int, int]
    normal: tuple[float, float, float]


@dataclass(frozen=True)
class Posture:
    """One posture: its cylinder's height, its walking step per tick, its reach from either shoulder, and the pose
    of every site point by set and id, in the sets' declared order."""

    name: str
    height_um: int
    step_mm: int
    reach_um: int
    poses: Mapping[str, Mapping[str, Pose]]


@dataclass(frozen=True)
class SkinPoint:
    """A skin point's part of the column that every posture shares: its region, its area and its layers' depths."""

    id: str
    region: str
    area_m2: float
    depths_m: tuple[float, ...]


@dataclass(frozen=True)
class Archetype:
    """A body archetype, read by ``ARCHETYPE`` at a world's tick: what a body of it is in every posture."""

    name: str
    radius_um: int
    gaze_yaw_mrad: tuple[int, int]
    gaze_pitch_mrad: tuple[int, int]
    skin: tuple[SkinPoint, ...]
    points: Mapping[str, tuple[str, ...]]  # each site set's point ids, in declared order
    postures: Mapping[str, Posture]  # in authored order: the actor table's 1-based `posture` (bodies.md §3.2)
    params: Mapping[str, Mapping[str, object]]

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str, tick_us: int) -> Archetype:
        sites: Mapping[str, Sequence[Mapping[str, object]]] = doc["sites"]  # type: ignore[assignment]
        points = MappingProxyType({s: _ids(sites[s], name, s) for s in SITE_SETS})
        if missing := [j for j in SHOULDERS if j not in points["joints"]]:
            raise Refused(f"archetype {name}: joints lacks {missing}", code=RefusalCode.MISSING_FIELD, field="joints")
        radius_um = _um(doc["radius_m"])
        listed: Mapping[str, Mapping[str, object]] = doc["postures"]  # type: ignore[assignment]
        if not listed:
            raise Refused(f"archetype {name}: declares no posture", code=RefusalCode.MISSING_FIELD, field="postures")
        postures = {
            p: _posture(p, listed[p], points=points, radius_um=radius_um, tick_us=tick_us, name=name) for p in listed
        }
        _first_posture_reaches_below_its_shoulders(next(iter(postures.values())), name)
        gaze: Mapping[str, tuple[float, float]] = doc["gaze"]  # type: ignore[assignment]
        return cls(
            name=name,
            radius_um=radius_um,
            gaze_yaw_mrad=_range_mrad(gaze["yaw_rad"], f"archetype {name}: gaze yaw_rad"),
            gaze_pitch_mrad=_range_mrad(gaze["pitch_rad"], f"archetype {name}: gaze pitch_rad"),
            skin=tuple(_skin_point(p, name) for p in sites["skin"]),
            points=points,
            postures=MappingProxyType(postures),
            params=doc["params"],  # type: ignore[arg-type]
        )


def _um(value_m: object) -> int:
    return round(float(value_m) * UM_PER_M)  # type: ignore[arg-type]  # the format read a float


def _ids(listed: Sequence[Mapping[str, object]], name: str, site_set: str) -> tuple[str, ...]:
    ids = tuple(str(p["id"]) for p in listed)
    if len(set(ids)) != len(ids):
        message = f"archetype {name}: a point id repeats in site set {site_set}"
        raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field=site_set)
    return ids


def _skin_point(doc: Mapping[str, object], name: str) -> SkinPoint:
    depths: tuple[float, ...] = doc["depths_m"]  # type: ignore[assignment]
    if any(depths[i + 1] <= depths[i] for i in range(len(depths) - 1)):
        message = f"archetype {name}: skin point {doc['id']}'s depths must rise, got {list(depths)}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="depths_m")
    return SkinPoint(id=str(doc["id"]), region=str(doc["region"]), area_m2=float(doc["area_m2"]), depths_m=depths)  # type: ignore[arg-type]


def _posture(
    posture: str,
    doc: Mapping[str, object],
    *,
    points: Mapping[str, tuple[str, ...]],
    radius_um: int,
    tick_us: int,
    name: str,
) -> Posture:
    what = f"archetype {name}: posture {posture}"
    step_mm = round(float(doc["speed_m_s"]) * tick_us / 1000)  # type: ignore[arg-type]  # m/s times us is um; to mm
    if not 0 < step_mm * 1000 < radius_um:
        message = f"{what}: a step of {step_mm} mm a tick must be above 0 and below the radius (tile §2.3)"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="speed_m_s")
    poses: Mapping[str, Mapping[str, Mapping[str, object]]] = doc["poses"]  # type: ignore[assignment]
    return Posture(
        name=posture,
        height_um=_um(doc["height_m"]),
        step_mm=step_mm,
        reach_um=_um(doc["reach_m"]),
        poses=MappingProxyType({s: _poses(poses[s], points[s], f"{what} {s}") for s in SITE_SETS}),
    )


def _poses(posed: Mapping[str, Mapping[str, object]], ids: tuple[str, ...], what: str) -> Mapping[str, Pose]:
    """Every declared point posed, and no other: each posture has the same points (bodies.md §3.2)."""
    if set(posed) != set(ids):
        differ = sorted(set(posed) ^ set(ids))
        raise Refused(f"{what}: its points differ from the declared ones: {differ}", code=RefusalCode.BAD_SHAPE)
    return MappingProxyType({i: _pose(posed[i], f"{what} {i}") for i in ids})


def _pose(doc: Mapping[str, object], what: str) -> Pose:
    at: tuple[float, float, float] = doc["at_m"]  # type: ignore[assignment]
    normal: tuple[float, float, float] = doc["normal"]  # type: ignore[assignment]
    norm = math.sqrt(math.fsum(c * c for c in normal))
    if abs(norm - 1.0) > 1e-3:
        raise Refused(f"{what}: normal must be unit length, got {norm:g}", code=RefusalCode.OUT_OF_RANGE)
    return Pose(
        at_um=(_um(at[0]), _um(at[1]), _um(at[2])), normal=(normal[0] / norm, normal[1] / norm, normal[2] / norm)
    )


def _first_posture_reaches_below_its_shoulders(posture: Posture, name: str) -> None:
    lowest = min(posture.poses["joints"][j].at_um[2] for j in SHOULDERS)
    if posture.reach_um >= lowest:
        message = (
            f"archetype {name}: {posture.name}'s reach_m must be below its shoulders' height ({lowest / UM_PER_M:g} m),"
            " so a point on the floor needs another posture (O194 R4)"
        )
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="reach_m")


def _range_mrad(pair: tuple[float, float], what: str) -> tuple[int, int]:
    """An angle range in whole milliradians, below zero to above it, so (0, 0) looks along ``facing`` (§3.3)."""
    lo, hi = (round(v * 1000) for v in pair)
    if not lo < 0 < hi:
        raise Refused(f"{what} must run from below 0 to above it, got {list(pair)}", code=RefusalCode.OUT_OF_RANGE)
    return lo, hi


# -- the body instance ------------------------------------------------------------------------------------------------

_LAB = Schema(
    (
        Field("l", Whole(0, 10_000), units="cielab_hundredths"),
        Field("a", Whole(-12_800, 12_800), units="cielab_hundredths"),
        Field("b", Whole(-12_800, 12_800), units="cielab_hundredths"),
    )
)
_INITIAL = Schema((Field("need", Identity()), Field("store", Identity()), Field("value", Real(-1.0e12, 1.0e12))))
BODY_INSTANCE = Format(
    "body instance",
    1,
    Schema(
        (
            Field("skin_lab", Nested(_LAB)),
            Field("clothing_lab", Nested(_LAB)),
            Field("initial_stores", ListOf(Nested(_INITIAL), MAX_ENTRIES), required=False, default=()),
        ),
        reserved={
            "scars": "scars come only from damage the body lived through; their law adds them (bodies.md §4, O94)",
            "regulation": "agent regulation is reserved until a body declares it (sem_stimuli.md §3.1)",
        },
    ),
    held_by_others=True,  # a join carries it inline in the intent log (boundaries.md §6.2), which others hold
)


@dataclass(frozen=True)
class BodyInstance:
    """One body's own state beside its archetype (``bodies.md`` §4, §8.2): its appearance, CIELAB (D65) in integer
    hundredths, and its initial stores by need and store, which override the need file's per-archetype values."""

    skin_lab: tuple[int, int, int]
    clothing_lab: tuple[int, int, int]
    initial_stores: Mapping[tuple[str, str], float]

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> BodyInstance:
        stores: dict[tuple[str, str], float] = {}
        for entry in doc["initial_stores"]:  # type: ignore[attr-defined]
            key = (str(entry["need"]), str(entry["store"]))
            if key in stores:
                message = f"body instance: an initial value for {key[0]}.{key[1]} is given twice"
                raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field="initial_stores")
            stores[key] = float(entry["value"])
        return cls(
            skin_lab=_lab(doc["skin_lab"]),  # type: ignore[arg-type]
            clothing_lab=_lab(doc["clothing_lab"]),  # type: ignore[arg-type]
            initial_stores=MappingProxyType(dict(sorted(stores.items()))),
        )


def _lab(doc: Mapping[str, int]) -> tuple[int, int, int]:
    return doc["l"], doc["a"], doc["b"]


# -- need and coupling files ------------------------------------------------------------------------------------------

_LAW = Schema(
    (
        Field("name", Identity()),
        Field("version", Whole(0, 2**16 - 1)),
        Field("cadence_s", Real(0.0, 86_400.0, lo_open=True), units="s"),  # whole ticks, judged where the tick is
    )
)
_SCALE = Schema((Field("num", Whole(1, 2**31 - 1)), Field("den", Whole(1, 2**31 - 1))))  # wire value = v * num/den
_INITIAL_VALUE = Schema((Field("archetype", Identity()), Field("value", Real(-1.0e12, 1.0e12))))
_STORE = Schema(
    (
        Field("unit", Choice(tuple(UNITS))),
        Field("site_set", Choice(SITE_SETS)),
        Field("bounds", Vector(2, 1.0e12)),  # physical impossibility only (bodies.md §8.1)
        Field("initial", ListOf(Nested(_INITIAL_VALUE), MAX_ENTRIES)),
        Field("wire_scale", Nested(_SCALE), nullable=True),  # null: never sent
    )
)
_EFFECTOR = Schema(
    (
        Field("unit", Choice(tuple(UNITS))),
        Field("range", Vector(2, 1.0e12)),  # regulate's ceiling (bodies.md §6.4)
        Field("wire_scale", Nested(_SCALE)),
    )
)
_BAND = Schema(
    (Field("store", Identity()), Field("range", Vector(2, 1.0e12)), Field("margin", Real(0.0, lo_open=True)))
)
_NAMED = Schema((Field("name", Identity()),))
_EMPTY: Mapping[str, object] = MappingProxyType({})
NEED_FILE = Format(
    "need file",
    1,
    Schema(
        (
            Field("law", Nested(_LAW)),
            Field("stores", MapOf(Identity(), Nested(_STORE), MAX_ENTRIES)),
            Field("effectors", MapOf(Identity(), Nested(_EFFECTOR), MAX_ENTRIES), required=False, default=_EMPTY),
            Field("plant_inputs", ListOf(Nested(_NAMED), MAX_ENTRIES), required=False, default=()),
            Field("bands", MapOf(Identity(), Nested(_BAND), MAX_ENTRIES), required=False, default=_EMPTY),
            PARAMS,
        )
    ),
)
COUPLING_FILE = Format("coupling file", 1, Schema((Field("law", Nested(_LAW)), PARAMS)))


@dataclass(frozen=True)
class Range:
    """A closed interval, lo below hi."""

    lo: float
    hi: float


@dataclass(frozen=True)
class Store:
    """A need's store (bodies.md §8.2): its unit, site set, physical bounds, initial value by archetype and wire
    scale as an integer rational, or None when it is never sent."""

    unit: str
    site_set: str
    bounds: Range
    initial: Mapping[str, float]
    wire_scale: tuple[int, int] | None


@dataclass(frozen=True)
class NeedFile:
    """A need's parameters, read by ``NEED_FILE``: everything its module's law, stores, effectors, plant inputs and
    bands are given, by name. The module checks the names are its own when it registers."""

    name: str
    law: Mapping[str, object]
    stores: Mapping[str, Store]
    effectors: Mapping[str, Mapping[str, object]]
    plant_inputs: tuple[str, ...]
    bands: Mapping[str, Mapping[str, object]]
    params: Mapping[str, Mapping[str, object]]

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str) -> NeedFile:
        stores = {s: _store(v, f"need {name}: store {s}") for s, v in doc["stores"].items()}  # type: ignore[attr-defined]
        if not stores:
            raise Refused(f"need {name}: declares no store", code=RefusalCode.MISSING_FIELD, field="stores")
        effectors: Mapping[str, Mapping[str, object]] = doc["effectors"]  # type: ignore[assignment]
        for e, v in effectors.items():
            _range(v["range"], f"need {name}: effector {e} range")  # type: ignore[arg-type]
        bands: Mapping[str, Mapping[str, object]] = doc["bands"]  # type: ignore[assignment]
        for b, v in bands.items():
            _band(v, stores, f"need {name}: band {b}")
        plant = tuple(str(p["name"]) for p in doc["plant_inputs"])  # type: ignore[attr-defined]
        if len(set(plant)) != len(plant):
            raise Refused(f"need {name}: a plant input is named twice", code=RefusalCode.DUPLICATE_KEY)
        return cls(
            name=name,
            law=doc["law"],  # type: ignore[arg-type]
            stores=MappingProxyType(stores),
            effectors=effectors,
            plant_inputs=plant,
            bands=bands,
            params=doc["params"],  # type: ignore[arg-type]
        )


def _range(pair: tuple[float, float], what: str) -> Range:
    if not pair[0] < pair[1]:
        raise Refused(f"{what} must run from low to high, got {list(pair)}", code=RefusalCode.OUT_OF_RANGE)
    return Range(pair[0], pair[1])


def _store(doc: Mapping[str, object], what: str) -> Store:
    bounds = _range(doc["bounds"], f"{what} bounds")  # type: ignore[arg-type]
    initial: dict[str, float] = {}
    for entry in doc["initial"]:  # type: ignore[attr-defined]
        archetype, value = str(entry["archetype"]), float(entry["value"])
        if archetype in initial or not bounds.lo <= value <= bounds.hi:
            message = f"{what}: initial value for {archetype} is repeated or outside the bounds"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="initial")
        initial[archetype] = value
    scale = doc["wire_scale"]
    return Store(
        unit=str(doc["unit"]),
        site_set=str(doc["site_set"]),
        bounds=bounds,
        initial=MappingProxyType(dict(sorted(initial.items()))),
        wire_scale=None if scale is None else (int(scale["num"]), int(scale["den"])),  # type: ignore[index]
    )


def _band(doc: Mapping[str, object], stores: Mapping[str, Store], what: str) -> None:
    """A band names one of its need's stores, lies within its bounds, and its hysteresis margin fits inside it."""
    store = stores.get(str(doc["store"]))
    if store is None:
        raise Refused(f"{what}: names no store of this need", code=RefusalCode.DANGLING_REFERENCE, field="store")
    band = _range(doc["range"], f"{what} range")  # type: ignore[arg-type]
    if band.lo < store.bounds.lo or band.hi > store.bounds.hi:
        raise Refused(f"{what}: its range leaves its store's bounds", code=RefusalCode.OUT_OF_RANGE, field="range")
    if not float(doc["margin"]) < (band.hi - band.lo) / 2:  # type: ignore[arg-type]
        message = f"{what}: its hysteresis margin must be under half its range"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="margin")


@dataclass(frozen=True)
class CouplingFile:
    """A coupling's parameters, read by ``COUPLING_FILE``: its law and named parameters (bodies.md §8.2)."""

    name: str
    law: Mapping[str, object]
    params: Mapping[str, Mapping[str, object]]

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str) -> CouplingFile:
        return cls(name=name, law=doc["law"], params=doc["params"])  # type: ignore[arg-type]
