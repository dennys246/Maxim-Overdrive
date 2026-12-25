"""A scene's ``fuel:`` entries (fire_solid §5.2; scene v3): fuel objects the scene places, each a new region.

An entry names a recipe, an admitted kind (``rod`` or ``slab``), its geometry in metres along x, y or z (O267) and the
new region it becomes. What the scene alone can judge is judged when it is read: a region name no primitive, spawn or
other entry has, an object wholly inside the extent (§1.3: one partly outside the world is refused), and no overlap
past 1 mm with a solid primitive, exactly in µm (`simcore.core.overlap`). What needs the fuel catalogue (the recipe,
its kinds and their ranges) is judged as the scene is built, when each entry becomes a Topology request (§1.4).

Against solid primitives as authored: a later air primitive carving one isn't subtracted, so an entry in a carved
gap is refused. Present geometry with craters is subcell_solids §4.1's, after S1.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from simcore.core.checks import entity_key, shown
from simcore.core.chemistry import ZERO_C_K, Chemistry
from simcore.core.fuel_catalogue import FuelCatalogue, first_node_m
from simcore.core.fuel_geometry import ROD, SLAB, Placement, axis_of, solid_of
from simcore.core.fuel_rows import NewObject
from simcore.core.geometry import MAX_LENGTH_M, UM_PER_M
from simcore.core.overlap import Solid, overlaps
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.regions import REGION_NAME
from simcore.core.schema import Field, ListOf, Real, Schema, Tagged, Text, Vector
from simcore.core.topology import InsertFuel

OVERLAP_TOLERANCE_UM = 1000  # fire_solid §1.3's 1 mm, as the store judges fuel against fuel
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


def check_entries(entries: Sequence[FuelEntry], *, extent_m: Sequence[float], taken: set[str],
                  solids: Sequence[Solid]) -> None:  # fmt: skip
    """What a scene alone can judge of its fuel entries: each region's name new (``taken`` holds the primitives' and
    spawns' names under Maxim's rule, and grows), each object inside the extent, and none overlapping a solid primitive
    by more than 1 mm."""
    extent_um = [round(e * UM_PER_M) for e in extent_m]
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
        shape = solid_of(entry.placement)
        if any(overlaps(shape, s, tol_um=OVERLAP_TOLERANCE_UM) for s in solids):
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
    """Each entry as a Topology request, judged against the catalogue: the scene's ambient within the chemistry's cap,
    a recipe the catalogue holds, a kind the recipe admits, each size within that kind's range (never clamped). Nodes
    start at the scene's ambient."""
    check_ambient(ambient_c, catalogue.chemistry)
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
