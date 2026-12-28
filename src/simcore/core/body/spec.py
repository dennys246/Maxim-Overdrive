"""A body's own data, read by its formats (`bodies.md` §3, §4; `sem_stimuli.md` §3.1, §7.1): the archetype and the
body instance. With ``body.need_files``, one of the two modules of ``core/body`` the file gates may import
(``CORE_PUBLIC_SURFACE``, ``sem_stimuli.md`` §7.3, O214 R6). The grammar is engine code; archetypes and instances are
game data (``boundaries.md`` §2.1).

**The archetype** declares, in body-local metres (origin at the centre of the feet, x along ``facing``, y to its left,
z up), its radius, its gaze range, its site sets' points and its postures in order, each posing every point inside its
cylinder. Lengths become integer micrometres at load (``subcell_solids.md`` §2.1's quantum), angles integer
milliradians, and each posture's walking speed a step in whole millimetres per tick, refused unless it is below the
radius (tile §2.3: sliding can't tunnel), so the loader takes the tick. The first posture is the one a body joins in
(``bodies.md`` §3.2); its ``reach_m`` must be below its shoulders, so a point on the floor needs another (O194 R4).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.converters import Unit
from simcore.core.provenance import TAGS, admitting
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
PARAM = Schema((Field("value", Real(-1.0e12, 1.0e12)), Field("unit", Unit())))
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
_POSES = Schema(tuple(Field(s, MapOf(Identity(), Nested(_POSE), MAX_POINTS)) for s in SITE_SETS))
_POSTURE = Schema(
    (
        Field("name", Identity()),
        Field("height_m", Real(0.2, MAX_BODY_M), units="m"),
        Field("speed_m_s", Real(0.0, 10.0, lo_open=True), units="m/s"),
        Field("reach_m", Real(0.0, MAX_BODY_M, lo_open=True), units="m"),
        Field("poses", Nested(_POSES)),
    )
)
# The least step a tick walks in every direction: `walk.step_of` floors each component, so a 1 mm step along a
# diagonal is no step at all and a walk toward a point never ends (PR 3a's review, Physics B1). 2 mm advances >= 1 mm.
MIN_STEP_MM = 2
_GAZE = Schema((Field("yaw_rad", Vector(2, math.pi)), Field("pitch_rad", Vector(2, math.pi / 2))))
# Where a body value comes from (the owner, 2026-12-23: cited values go into data/, values with no primary source go in
# marked unsourced, never presented as cited; `known_gaps/warmth-s-unsourced-body-values.md`).
BODY_PROVENANCE = admitting(*TAGS)  # a body's values admit every tag, `unsourced` included (O281)


def _site(s: str) -> Field:
    """A site set's list of points. The skin's one record cites every point's depths, `skin[*].depths_m`
    (world_model §1.1, O287)."""
    if s != "skin":
        return Field(s, ListOf(Nested(_POINT), MAX_POINTS))
    return Field(s, ListOf(Nested(_SKIN_POINT), MAX_POINTS), provenance=BODY_PROVENANCE, cites="depths_m")


_SITES = Schema(tuple(_site(s) for s in SITE_SETS))
ARCHETYPE = Format(
    "body archetype",
    3,
    Schema(
        (
            Field("radius_m", Real(0.05, 1.0), units="m"),
            # the thermal fields (bodies.md §3.1, O277 C1, C4): the core's capacity is mass x specific heat less the
            # skin columns' (area x deepest depth x skin rho c), which must leave a positive core
            Field("mass_kg", Real(1.0, 1000.0), units="kg", provenance=BODY_PROVENANCE),
            Field("specific_heat_j_kg_k", Real(500.0, 5000.0), units="J/(kg K)", provenance=BODY_PROVENANCE),
            Field("skin_emissivity", Real(0.0, 1.0, lo_open=True), units="1", provenance=BODY_PROVENANCE),
            # the share of its skin a standing body radiates from, Ar/AD: the rest sees itself (O279 amendment 9)
            Field("radiating_fraction", Real(0.0, 1.0, lo_open=True), units="ratio", provenance=BODY_PROVENANCE),
            Field("skin_rho_c_j_m3_k", Real(1.0e5, 1.0e7), units="J/(m3 K)", provenance=BODY_PROVENANCE),
            # the least heat the body makes, whatever commands its `metabolic_rate` (Bio-faithful N-2): warmth's plant
            # floors the command at it, so neither a controller nor a join's initial can take a body below it
            Field("basal_metabolic_w", Real(1.0, 1000.0), units="W", provenance=BODY_PROVENANCE),
            Field("gaze", Nested(_GAZE)),
            Field("sites", Nested(_SITES)),
            Field("postures", ListOf(Nested(_POSTURE), MAX_POSTURES)),  # in order: a list, so the order is digested
            PARAMS,  # laws' parameters by name, read by no shipped law; tissue's are thermal fields (Trust N3, AD-7)
        )
    ),
    refused={
        1: "a version-1 archetype has no thermal fields (O277 C4); regenerate it, never migrate (repo-only)",
        2: "a version-2 archetype has no basal metabolism (warmth's floor, O277); regenerate it, never migrate",
    },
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
class Thermal:
    """An archetype's heat store (bodies.md §3.1; O277 C1): the whole body's capacity, mass x specific heat, split
    into the skin columns' (each point's area x deepest depth x skin rho c, 5b's one skin node, O201) and the core's,
    the rest; the skin's emissivity and the share of its area it radiates from (Ar/AD); and the basal metabolism, the
    floor of the heat it makes."""

    skin_emissivity: float
    radiating_fraction: float  # Ar/AD: the skin's area that radiates to the surroundings, over its whole area
    skin_capacity_j_k: tuple[float, ...]  # per skin point, in the site set's declared order
    core_capacity_j_k: float
    basal_w: float  # the least heat the body makes (Bio-faithful N-2)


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
    thermal: Thermal

    @classmethod
    def from_document(cls, doc: Mapping[str, object], *, name: str, tick_us: int) -> Archetype:
        sites: Mapping[str, Sequence[Mapping[str, object]]] = doc["sites"]  # type: ignore[assignment]
        points = MappingProxyType({s: _ids(sites[s], name, s) for s in SITE_SETS})
        if missing := [j for j in SHOULDERS if j not in points["joints"]]:
            raise Refused(f"archetype {name}: joints lacks {missing}", code=RefusalCode.MISSING_FIELD, field="joints")
        radius_um = _um(doc["radius_m"])
        if type(tick_us) is not int or tick_us <= 0:  # the caller's error, never the file's (Trust N6)
            raise TypeError(f"a world's tick is a positive whole number of microseconds, got {tick_us!r}")
        listed: Sequence[Mapping[str, object]] = doc["postures"]  # type: ignore[assignment]
        if not listed:
            raise Refused(f"archetype {name}: declares no posture", code=RefusalCode.MISSING_FIELD, field="postures")
        postures: dict[str, Posture] = {}
        for entry in listed:
            posture = _posture(entry, points=points, radius_um=radius_um, tick_us=tick_us, name=name)
            if posture.name in postures:
                message = f"archetype {name}: posture {posture.name} is declared twice"
                raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field="postures")
            postures[posture.name] = posture
        _first_posture_reaches_below_its_shoulders(next(iter(postures.values())), name)
        gaze: Mapping[str, tuple[float, float]] = doc["gaze"]  # type: ignore[assignment]
        skin = tuple(_skin_point(p, name) for p in sites["skin"])
        return cls(
            name=name,
            radius_um=radius_um,
            gaze_yaw_mrad=_range_mrad(gaze["yaw_rad"], f"archetype {name}: gaze", "yaw_rad"),
            gaze_pitch_mrad=_range_mrad(gaze["pitch_rad"], f"archetype {name}: gaze", "pitch_rad"),
            skin=skin,
            points=points,
            postures=MappingProxyType(postures),
            params=doc["params"],  # type: ignore[arg-type]
            thermal=_thermal(doc, skin, name),
        )


def _thermal(doc: Mapping[str, object], skin: Sequence[SkinPoint], name: str) -> Thermal:
    """The heat store split: refused when the body has no skin point, which tissue and warmth step (Trust S3), or
    when the skin columns hold all of it or more, which leaves no core."""
    if not skin:
        message = f"archetype {name}: no skin point, where tissue and warmth exchange its heat"
        raise Refused(message, code=RefusalCode.MISSING_FIELD, field="skin")
    rho_c = float(doc["skin_rho_c_j_m3_k"])  # type: ignore[arg-type]  # the format read a float
    columns = tuple(p.area_m2 * p.depths_m[-1] * rho_c for p in skin)
    whole = float(doc["mass_kg"]) * float(doc["specific_heat_j_kg_k"])  # type: ignore[arg-type]
    core = whole - math.fsum(columns)
    if core <= 0.0:
        message = f"archetype {name}: the skin columns hold {math.fsum(columns):.6g} J/K of a {whole:.6g} J/K body"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="mass_kg")
    emissivity, radiating = float(doc["skin_emissivity"]), float(doc["radiating_fraction"])  # type: ignore[arg-type]
    return Thermal(emissivity, radiating, columns, core, float(doc["basal_metabolic_w"]))  # type: ignore[arg-type]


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
    doc: Mapping[str, object],
    *,
    points: Mapping[str, tuple[str, ...]],
    radius_um: int,
    tick_us: int,
    name: str,
) -> Posture:
    posture = str(doc["name"])
    what = f"archetype {name}: posture {posture}"
    step_mm = round(float(doc["speed_m_s"]) * tick_us / 1000)  # type: ignore[arg-type]  # m/s times us is um; to mm
    if not (step_mm >= MIN_STEP_MM and step_mm * 1000 < radius_um):
        message = (
            f"{what}: a step of {step_mm} mm a tick must be at least {MIN_STEP_MM} mm and below the radius (tile §2.3)"
        )
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="speed_m_s")
    poses: Mapping[str, Mapping[str, Mapping[str, object]]] = doc["poses"]  # type: ignore[assignment]
    height_um = _um(doc["height_m"])
    posed = {s: _poses(poses[s], points[s], f"{what} {s}") for s in SITE_SETS}
    _inside_the_cylinder(posed, radius_um=radius_um, height_um=height_um, what=what)
    return Posture(
        name=posture,
        height_um=height_um,
        step_mm=step_mm,
        reach_um=_um(doc["reach_m"]),
        poses=MappingProxyType(posed),
    )


def _inside_the_cylinder(posed: Mapping[str, Mapping[str, Pose]], *, radius_um: int, height_um: int, what: str) -> None:
    """Every posed point inside its posture's cylinder, so no site samples a wall the body stands flush against, nor
    the floor, nor the space above a crouch (Physics SF2, Trust N4)."""
    for site_set, points in posed.items():
        for point, pose in points.items():
            x, y, z = pose.at_um
            if x * x + y * y > radius_um * radius_um or not 0 <= z <= height_um:
                message = f"{what} {site_set} {point}: at {pose.at_um} um, outside the posture's cylinder"
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="at_m")


def _poses(posed: Mapping[str, Mapping[str, object]], ids: tuple[str, ...], what: str) -> Mapping[str, Pose]:
    """Every declared point posed, and no other: each posture has the same points (bodies.md §3.2)."""
    if set(posed) != set(ids):
        differ = sorted(set(posed) ^ set(ids))
        message = f"{what}: its points differ from the declared ones: {differ}"
        raise Refused(message, code=RefusalCode.BAD_SHAPE, field="poses")
    return MappingProxyType({i: _pose(posed[i], f"{what} {i}") for i in ids})


def _pose(doc: Mapping[str, object], what: str) -> Pose:
    at: tuple[float, float, float] = doc["at_m"]  # type: ignore[assignment]
    normal: tuple[float, float, float] = doc["normal"]  # type: ignore[assignment]
    norm = math.sqrt(math.fsum(c * c for c in normal))
    if abs(norm - 1.0) > 1e-3:
        message = f"{what}: normal must be unit length, got {norm:g}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="normal")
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


def _range_mrad(pair: tuple[float, float], what: str, field: str) -> tuple[int, int]:
    """An angle range in whole milliradians, below zero to above it, so (0, 0) looks along ``facing`` (§3.3)."""
    lo, hi = (round(v * 1000) for v in pair)
    if not lo < 0 < hi:
        message = f"{what} {field} must run from below 0 to above it, got {list(pair)}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field=field)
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
            "regulation": (
                "agent regulation waits for M20; until then each need's stand-in sets its effectors (sem_stimuli §3.1)"
            ),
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
    def read(cls, raw: object, what: str = "body instance") -> BodyInstance:
        """The instance in ``raw``, read by ``BODY_INSTANCE`` here, so this reader never builds one from a document
        the format didn't read (the constructor stays open to code): a join carries it inline, from a log others hold
        (Trust S1)."""
        doc = BODY_INSTANCE.read(raw, what)
        stores: dict[tuple[str, str], float] = {}
        for entry in doc["initial_stores"]:  # type: ignore[attr-defined]
            key = (str(entry["need"]), str(entry["store"]))
            if key in stores:
                message = f"{what}: an initial value for {key[0]}.{key[1]} is given twice"
                raise Refused(message, code=RefusalCode.DUPLICATE_KEY, field="initial_stores")
            stores[key] = float(entry["value"])
        return cls(
            skin_lab=_lab(doc["skin_lab"]),  # type: ignore[arg-type]
            clothing_lab=_lab(doc["clothing_lab"]),  # type: ignore[arg-type]
            initial_stores=MappingProxyType(dict(sorted(stores.items()))),
        )


def _lab(doc: Mapping[str, int]) -> tuple[int, int, int]:
    return doc["l"], doc["a"], doc["b"]
