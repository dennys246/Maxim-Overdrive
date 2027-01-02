"""A scene's ``fuel:`` entries (fire_solid §5.2; scene v3): fuel objects the scene places, each a new region.

An entry names a recipe, an admitted kind (``rod`` or ``slab``), its geometry in metres along x, y or z (O267) and the
new region it becomes. What the scene alone can judge is judged when it is read: every solid primitive over 2 mm in
every extent, so overlap sees inside it; a region name no primitive, spawn or other entry has; an object wholly inside
the extent (§1.3: one partly outside the world is refused); and no overlap past 1 mm with a solid primitive, exactly in
µm (`simcore.core.overlap`). What needs the fuel catalogue (the recipe, its kinds and their ranges) is judged as the
scene is built, when each entry becomes a Topology request (§1.4).

Against solid primitives as authored: a later air primitive carving one isn't subtracted, so an entry in a carved
gap is refused. Present geometry with craters is subcell_solids §4.1's, after S1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from simcore.core.checks import entity_key, shown
from simcore.core.chemistry import ZERO_C_K, Chemistry
from simcore.core.fuel_catalogue import FuelCatalogue, first_node_m
from simcore.core.fuel_geometry import OVERLAP_TOLERANCE_UM, ROD, SEEN_EXTENT_UM, SLAB, Placement, axis_of, solid_of
from simcore.core.fuel_rows import NewObject
from simcore.core.geometry import MAX_LENGTH_M, UM_PER_M
from simcore.core.overlap import Box, Solid
from simcore.core.overlap_index import OverlapIndex
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.regions import REGION_NAME
from simcore.core.schema import Field, ListOf, Real, Schema, Tagged, Text, Vector
from simcore.core.topology import InsertFuel

MAX_FUEL_ENTRIES = 4096  # a list's length is counted before any entry is built (boundaries §5.4), as primitives are

_COORD3 = Vector(3, MAX_LENGTH_M)
_LENGTH = Real(lo=0.0, lo_open=True, hi=MAX_LENGTH_M)
_COMMON = (Field("recipe", Text()), Field("region", REGION_NAME), Field("origin_m", _COORD3))
SIZES = {ROD: ("length_m", "radius_m"), SLAB: ("length_m", "width_m", "thickness_m")}
AXES = {ROD: ("axis",), SLAB: ("length_axis", "width_axis")}
FUEL = Tagged(
    "kind",
    "",  # no default: an entry names its kind
    {
        kind: Schema(
            (
                *_COMMON,
                *(Field(a, _COORD3) for a in AXES[kind]),
                *(Field(s, _LENGTH, units="m") for s in SIZES[kind]),
            )
        )
        for kind in (ROD, SLAB)
    },
)
FUEL_ENTRIES = ListOf(FUEL, MAX_FUEL_ENTRIES)


@dataclass(frozen=True)
class FuelEntry:
    """One ``fuel:`` entry: its recipe's name, the region it becomes, and where it is."""

    recipe: str
    region: str
    placement: Placement

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> FuelEntry:
        kind = str(doc["kind"])
        axes = tuple(axis_of(doc[a], f"a {kind}'s {a}") for a in AXES[kind])  # type: ignore[arg-type]  # a Vector
        sizes = tuple(float(doc[s]) for s in SIZES[kind])  # type: ignore[arg-type]  # a Real
        origin = doc["origin_m"]
        placement = Placement(kind, (origin[0], origin[1], origin[2]), axes, sizes)  # type: ignore[index]  # a Vector
        return cls(str(doc["recipe"]), str(doc["region"]), placement)


def _seen_by_overlap(what: str, solid: Solid) -> None:
    """fire_solid §1.3: a solid primitive's every extent (a box's sides, a cylinder's diameter and height) exceeds
    2 mm in whole micrometres, as a fuel object's does, so overlap sees a fuel object inside it; at 0.4 mm a rod passed
    through a slat unseen (the 6.0b PR (2) delta review, Ed5; owner, 2026-12-24). The two-cell rule at read is B67.
    Refused `out_of_range`, not `too_small`: subcell_solids §11.3 retires `too_small` at S1 (delta 2, Ae1)."""
    across = _extents_um(solid)
    if min(across) <= SEEN_EXTENT_UM:
        message = (
            f"solid primitive {shown(what)} is {min(across)} µm across, at or below {SEEN_EXTENT_UM} µm: overlap "
            "can't see fuel inside it (fire_solid §1.3)"
        )
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="primitives")


def _extents_um(solid: Solid) -> tuple[int, ...]:
    if isinstance(solid, Box):
        return tuple(hi - lo for lo, hi in solid.spans)
    return (2 * solid.radius, solid.span[1] - solid.span[0])


def check_entries(entries: Sequence[FuelEntry], *, extent_m: Sequence[float], taken: set[str],
                  solids: Sequence[tuple[str, Solid]]) -> None:  # fmt: skip
    """What a scene alone can judge of its fuel entries: every solid primitive, named or by its kind, thick enough for
    overlap to see; each region's name new (``taken`` holds the primitives' and spawns' names under Maxim's rule, and
    grows), each object inside the extent, and none overlapping a solid primitive by more than 1 mm."""
    for what, solid in solids:
        _seen_by_overlap(what, solid)
    extent_um = [round(e * UM_PER_M) for e in extent_m]
    index = OverlapIndex(s for _, s in solids)
    for entry in entries:
        key = entity_key(entry.region)
        if key in taken:
            message = f"fuel entry region {shown(entry.region)} shares its name with a primitive, spawn or other entry"
            raise Refused(message, code=RefusalCode.NAME_TAKEN, field="region")
        taken.add(key)
        lo, hi = entry.placement.box_um()
        if not all(a >= 0 and b <= e for a, b, e in zip(lo, hi, extent_um, strict=True)):
            message = f"fuel entry {entry.region} reaches outside the scene's extent (fire_solid §1.3)"
            raise Refused(message, code=RefusalCode.OUTSIDE_EXTENT, field="fuel")
        if index.first_overlap(solid_of(entry.placement), tol_um=OVERLAP_TOLERANCE_UM) is not None:
            message = f"fuel entry {entry.region} overlaps a solid primitive by more than 1 mm (fire_solid §1.3)"
            raise Refused(message, code=RefusalCode.SPACE_TAKEN, field="fuel")


def check_ambient(ambient_c: float, chemistry: Chemistry) -> None:
    """A scene's ambient is at most the chemistry's declared cap T∞,max (O179 R1): every reaction's cutoff sits above
    the cap, so under a warmer ambient a cooling surface could stop above a cutoff and react for ever."""
    cap = chemistry.cutoff.ambient_cap_c
    if ambient_c > cap:
        message = f"a scene's ambient_c {ambient_c!r} °C is above the chemistry's declared cap {cap!r} °C (O179 R1)"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="ambient_c")


def requests(entries: Sequence[FuelEntry], catalogue: FuelCatalogue, *, ambient_c: float) -> list[InsertFuel]:
    """Each entry as a Topology request, judged against the catalogue: a recipe the catalogue holds, a kind the recipe
    admits, each size within that kind's range (never clamped). Nodes start at the scene's ambient, which the caller
    has held to the chemistry's cap (`check_ambient`)."""
    out = []
    for entry in entries:
        recipe = catalogue.by_name.get(entry.recipe)
        if recipe is None:
            message = f"fuel entry {entry.region} names no recipe the catalogue holds: {shown(entry.recipe)}"
            raise Refused(message, code=RefusalCode.UNKNOWN_RECIPE, field="recipe")
        kind = entry.placement.kind
        ranges = recipe.admitted.get(kind)
        if ranges is None:
            message = f"recipe {recipe.name} admits no {kind} (fuel entry {entry.region})"
            raise Refused(message, code=RefusalCode.KIND_NOT_ADMITTED, field="kind")
        for name, value in zip(SIZES[kind], entry.placement.size_m, strict=True):
            lo, hi = ranges[name]
            if not lo <= value <= hi:
                message = f"fuel entry {entry.region}: {name} {value!r} is outside {recipe.name}'s [{lo!r}, {hi!r}]"
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field=name)
        first = first_node_m(recipe, catalogue.chemistry)
        out.append(InsertFuel(entry.region, NewObject(recipe, entry.placement, ambient_c + ZERO_C_K, first)))
    return out
