"""Fuel recipes and the catalogue that owns every cross-file reference (fire_solid §5.1).

A recipe file is read by ``RECIPE`` and built by ``Recipe``, which holds that file's own rules. ``FuelCatalogue`` is
the one validating constructor over all the loaded tables (the material table, the chemistry, the recipes and the world
limits), all or nothing: every name a recipe uses resolves, no name is in two namespaces, no id is taken twice or
reused once retired, every variant's bounds hold, no recipe's largest object exceeds the world's limits alone, and the
loadings fit the void at every corner of the variant box. Chemistry's own file is ``simcore.core.chemistry``'s; this
module is separate because the two files change for different reasons (a reaction, a recipe) and together pass the
module size limit.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.checks import entity_key, finite_real, shown
from simcore.core.chemistry import ID, NAME, Amounts, Chemistry, checked, dangling, duplicate_ids, sums_to_one
from simcore.core.converters import Choice
from simcore.core.geometry import whole_micrometres
from simcore.core.limits import WorldLimits
from simcore.core.materials import MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Format, MapOf, Nested, Real, Schema, Tagged, Whole, item_count

# A recipe's skeleton density is held to the one its void and components give within this, relative: authored values
# carry six significant figures, so each is within 5e-7 of what its author computed, and a sum of them within 1e-6.
BULK_TOLERANCE = 1e-6
MAX_VARIANTS = 8  # the joint check visits every corner of the variant box: 2**8 = 256 corners at most
MAX_LENGTH_M = 1000.0  # a scene's extent bound (scene v1), so no recipe admits an object no world could hold


@dataclass(frozen=True)
class Interval:
    """A range of lengths, ``[min, max]`` in metres: two finite numbers with 0 < min <= max <= ``bound``."""

    bound: float = MAX_LENGTH_M

    def convert(self, value: object, what: str) -> tuple[float, float]:
        if isinstance(value, (str, bytes)) or not isinstance(value, Sequence) or item_count(value) != 2:
            raise Refused(f"{what} must be [min, max], got {shown(value)}", code=RefusalCode.BAD_SHAPE)
        lo, hi = finite_real(value[0], what), finite_real(value[1], what)
        if not 0.0 < lo <= hi <= self.bound:
            rule = f"0 < min <= max <= {self.bound:g}"
            raise Refused(f"{what} must hold {rule}, got {shown(value)}", code=RefusalCode.OUT_OF_RANGE)
        return lo, hi

    @property
    def bad(self) -> Bad:
        shape = (([1.0], RefusalCode.BAD_SHAPE), ("ab", RefusalCode.BAD_SHAPE))
        return (*shape, ([0.1, math.nan], RefusalCode.NOT_FINITE), ([0.2, 0.1], RefusalCode.OUT_OF_RANGE))


_RANGE = Interval()
# The geometry each admitted kind takes (fire_solid §1.1), as a range per dimension; a kind with ranges is admitted.
KINDS = Schema(
    (
        Field(
            "rod",
            Nested(Schema((Field("length_m", _RANGE, units="m"), Field("radius_m", _RANGE, units="m")))),
            required=False,
            nullable=True,
        ),
        Field(
            "slab",
            Nested(Schema(tuple(Field(n, _RANGE, units="m") for n in ("length_m", "width_m", "thickness_m")))),
            required=False,
            nullable=True,
        ),
    )
)
# fire_solid §1.2: a segment is a strip, fixed in metres per recipe class; nodes follow FDS's first-node rule with a
# stated stretch, at most so many per part. 6.2's bed adds its own kinds to both.
SEGMENT_CLASS = Tagged(
    "kind", "strip", {"strip": Schema((Field("length_m", Real(lo=0.0, lo_open=True, hi=1.0), units="m"),))}
)
NODE_RULE = Tagged(
    "kind",
    "fds_stretch",
    {
        "fds_stretch": Schema(
            (
                Field("stretch", Real(lo=1.0, hi=10.0), units="1"),
                Field("max_nodes_per_part", Whole(1, 256), units="nodes"),
            )
        )
    },
)
_DENSITY = Real(lo=0.0, hi=1e5)
VARIANT = Schema(
    (
        Field("loading", NAME),
        *(Field(n, _DENSITY, units="kg/m3") for n in ("min_kg_m3", "max_kg_m3", "default_kg_m3")),
    )
)
RECIPE = Format(
    "recipe",
    0,
    Schema(
        (
            Field("name", NAME),
            Field("id", ID),
            # fire_solid §1.3: a fuel recipe is an object at every spacing; 6.2 adds the bed
            Field("representation", Choice(("object",))),
            Field("components", Amounts(NAME, Real(lo=0.0, lo_open=True, hi=1.0)), units="kg/kg"),
            Field("void_fraction", Real(lo=0.0, hi=1.0), units="1", provenance=True),
            Field("bulk_density_kg_m3", Real(lo=0.0, lo_open=True, hi=1e5), units="kg/m3", provenance=True),
            Field("loadings", Amounts(NAME, _DENSITY), required=False, default=MappingProxyType({}), units="kg/m3"),
            Field("kinds", Nested(KINDS)),
            Field("segment_class", SEGMENT_CLASS),
            Field("node_rule", NODE_RULE),
            Field("variants", MapOf(NAME, Nested(VARIANT), MAX_VARIANTS), required=False, default=MappingProxyType({})),
        )
    ),
)


Ranges = Mapping[str, tuple[float, float]]


@dataclass(frozen=True)
class Recipe:
    """One fuel recipe (one file): what an object of it is made of, the kinds and sizes it admits, how it is cut into
    segments and nodes, and its variants. Its own rules: fractions sum to 1, the void is below 1, and it admits a kind.
    """

    name: str
    id: int
    representation: str
    components: Mapping[str, float]
    void_fraction: float
    bulk_density_kg_m3: float
    kinds: Mapping[str, Ranges | None]
    segment_class: Mapping[str, object]
    node_rule: Mapping[str, object]
    provenance: Mapping[str, object]
    loadings: Mapping[str, float] = MappingProxyType({})
    variants: Mapping[str, Mapping[str, object]] = MappingProxyType({})

    def __post_init__(self) -> None:
        fields: dict[str, object] = {"name": self.name, "id": self.id, "representation": self.representation}
        fields |= {"components": self.components, "void_fraction": self.void_fraction, "kinds": self.kinds}
        fields |= {"bulk_density_kg_m3": self.bulk_density_kg_m3, "loadings": self.loadings}
        fields |= {"segment_class": self.segment_class, "node_rule": self.node_rule, "variants": self.variants}
        checked(self, RECIPE.schema, f"recipe {shown(self.name)}", fields | {"provenance": self.provenance})
        sums_to_one(self.components, f"recipe {self.name}", "components")
        if self.void_fraction >= 1.0:
            message = f"recipe {self.name}: void_fraction must be below 1, got {self.void_fraction!r}"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="void_fraction")
        if not any(self.kinds.values()):
            raise Refused(
                f"recipe {self.name}: kinds must admit a rod or a slab", code=RefusalCode.MISSING_FIELD, field="kinds"
            )

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> Recipe:
        """The recipe from a document ``RECIPE`` has read."""
        return cls(**doc)  # type: ignore[arg-type]

    @property
    def admitted(self) -> Mapping[str, Ranges]:
        """Each admitted kind's ranges, in kind order."""
        return MappingProxyType({k: r for k, r in sorted(self.kinds.items()) if r is not None})


@dataclass(frozen=True)
class FuelCatalogue:
    """Every fuel table, judged together, all or nothing (fire_solid §5.1): the one owner of the references between
    files. ``recipes`` are in load order (sorted path order, ``loaders.load_recipes``); ids come from the files."""

    materials: MaterialTable
    chemistry: Chemistry
    recipes: tuple[Recipe, ...]
    limits: WorldLimits

    def __post_init__(self) -> None:
        object.__setattr__(self, "recipes", tuple(self.recipes))
        for check in (_names_once, _ids_once, _references_resolve, _variants_hold, _within_limits, _loadings_fit):
            check(self)

    @property
    def by_name(self) -> Mapping[str, Recipe]:
        return MappingProxyType({r.name: r for r in self.recipes})


def _names_once(cat: FuelCatalogue) -> None:
    """No name in two namespaces (materials, components, species, recipes) under Maxim's name rule, and no recipe
    name twice: a recipe named ``wood`` beside the material is refused (Wire N-S6)."""
    owners: dict[str, str] = {}
    spaces = (
        ("material", list(cat.materials.by_name)),
        ("component", list(cat.chemistry.components)),
        ("species", list(cat.chemistry.species)),
        ("recipe", [r.name for r in cat.recipes]),
    )
    for space, names in spaces:
        for name in names:
            key = entity_key(name)
            if key in owners and owners[key] == space:
                raise Refused(f"two recipes are named {shown(name)}", code=RefusalCode.NAME_TAKEN, field="name")
            if key in owners:
                message = f"{shown(name)} is both a {owners[key]} and a {space}"
                raise Refused(message, code=RefusalCode.NAME_IN_TWO_NAMESPACES, field="name")
            owners[key] = space


def _ids_once(cat: FuelCatalogue) -> None:
    retired = {int(i): n for n, i in cat.chemistry.retired.get("recipes", {}).items()}
    duplicate_ids({r.name: r.id for r in cat.recipes}, retired, "recipes")


def _references_resolve(cat: FuelCatalogue) -> None:
    for recipe in cat.recipes:
        for field, names in (("components", recipe.components), ("loadings", recipe.loadings)):
            for name in names:
                if name not in cat.chemistry.components:
                    raise dangling(f"recipe {recipe.name}", field, name, "component")
        for variant, spec in recipe.variants.items():
            if spec["loading"] not in recipe.loadings:
                raise dangling(f"recipe {recipe.name} variant {variant}", "loading", str(spec["loading"]), "loading")


def _variants_hold(cat: FuelCatalogue) -> None:
    """Each variant's min <= default <= max, and one variant per loading. A non-finite bound is refused by the
    field's own rule (``not_finite``) before it gets here."""
    for recipe in cat.recipes:
        targets: dict[object, str] = {}
        for name, v in sorted(recipe.variants.items()):
            lo, default, hi = v["min_kg_m3"], v["default_kg_m3"], v["max_kg_m3"]
            if not lo <= default <= hi:  # type: ignore[operator]
                message = f"recipe {recipe.name} variant {name}: needs min <= default <= max, got {lo}, {default}, {hi}"
                raise Refused(message, code=RefusalCode.VARIANT_BOUNDS, field="variants")
            if v["loading"] in targets:
                message = f"recipe {recipe.name}: variants {targets[v['loading']]} and {name} both set {v['loading']}"
                raise Refused(message, code=RefusalCode.VARIANT_BOUNDS, field="variants")
            targets[v["loading"]] = name


def _within_limits(cat: FuelCatalogue) -> None:
    """The largest object each admitted kind allows fits the world's limits on its own, and no slab recipe admits a
    slab at or below the thinnest the limits allow (torch_pilot §3)."""
    lim = cat.limits
    for recipe in cat.recipes:
        strip_um = whole_micrometres(float(recipe.segment_class["length_m"]), f"recipe {recipe.name} segment length")  # type: ignore[arg-type]
        nodes_per_part = int(recipe.node_rule["max_nodes_per_part"])  # type: ignore[call-overload]
        for kind, ranges in recipe.admitted.items():
            length_um = whole_micrometres(ranges["length_m"][1], f"recipe {recipe.name} {kind} length")
            segments = -(-length_um // strip_um)  # ceil in whole micrometres (fire_solid §1.2, F13)
            across = 2.0 * math.pi * ranges["radius_m"][1] if kind == "rod" else ranges["width_m"][1]
            sizes = {
                "max_segments": (segments, lim.max_segments),
                "max_padded_nodes": (segments * 2 * nodes_per_part, lim.max_padded_nodes),
                "max_surface_m2": (length_um * 1e-6 * across, lim.max_surface_m2),
            }
            for limit, (size, most) in sizes.items():
                if size > most:
                    message = f"recipe {recipe.name}: its largest {kind} needs {size:g} against {limit} {most:g}"
                    raise Refused(message, code=RefusalCode.RANGE_EXCEEDS_LIMITS, field="kinds")
            if kind == "slab" and ranges["thickness_m"][0] <= lim.min_slab_thickness_m:
                message = f"recipe {recipe.name}: a slab may not be {lim.min_slab_thickness_m:g} m thick or thinner"
                raise Refused(message, code=RefusalCode.RANGE_EXCEEDS_LIMITS, field="kinds")


def _loadings_fit(cat: FuelCatalogue) -> None:
    """The skeleton's bulk density is what its void and components give, and the loadings' joint volume fits the void
    at every corner of the variant box (fire_model §9.1; Wire N-S5). Retention caps on a melt need the liquid density
    that chemistry v1's transitions bring, and are checked then."""
    density = {n: c.density_kg_m3 for n, c in cat.chemistry.components.items()}
    for recipe in cat.recipes:
        solid = 1.0 / math.fsum(f / density[n] for n, f in sorted(recipe.components.items()))
        expected = (1.0 - recipe.void_fraction) * solid
        if abs(recipe.bulk_density_kg_m3 - expected) > BULK_TOLERANCE * expected:
            message = f"recipe {recipe.name}: bulk density {recipe.bulk_density_kg_m3!r}, its parts give {expected!r}"
            raise Refused(message, code=RefusalCode.JOINT_LOADING, field="bulk_density_kg_m3")
        for corner in _corners(recipe):
            volume = math.fsum(kg / density[n] for n, kg in sorted(corner.items()))
            if volume > recipe.void_fraction:
                message = (
                    f"recipe {recipe.name}: loadings {dict(corner)} fill {volume:g} of a {recipe.void_fraction:g} void"
                )
                raise Refused(message, code=RefusalCode.JOINT_LOADING, field="loadings")


def _corners(recipe: Recipe) -> Sequence[Mapping[str, float]]:
    """The loadings at every corner of the variant box: each variant at its min or its max, the rest as written. Corner
    ``c``'s bit ``i`` picks variant ``i``'s max."""
    variants = sorted(recipe.variants.values(), key=lambda v: str(v["loading"]))
    out: list[Mapping[str, float]] = []
    for c in range(2 ** len(variants)):
        ends = ("max_kg_m3" if c >> i & 1 else "min_kg_m3" for i in range(len(variants)))
        picked = {str(v["loading"]): float(v[end]) for v, end in zip(variants, ends, strict=True)}  # type: ignore[arg-type]
        out.append({**recipe.loadings, **picked})
    return out
