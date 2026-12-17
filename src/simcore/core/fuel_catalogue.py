"""Fuel recipes and the catalogue that owns every cross-file reference (fire_solid §5.1).

A recipe file is read by ``RECIPE`` and built by ``Recipe``, which holds that file's own rules. ``FuelCatalogue`` is
the one validating constructor over all the loaded tables (the material table, the chemistry, the recipes and the world
limits), all or nothing: every name a recipe uses resolves, no name is in two namespaces, no id is taken twice or
reused once retired, every variant's bounds hold, no recipe's largest object exceeds the world's limits alone, the
loadings fit the void at every corner of the variant box, before and after they melt (the retention cap), each node
rule reaches through its recipe's thickest part, and no cutoff drops more than fire_solid §4.2's bounds, in mass or
in temperature.
Chemistry's own file is ``simcore.core.chemistry``'s; this module is separate because the two files change for
different reasons (a reaction, a recipe) and together pass the module size limit.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from types import MappingProxyType

from simcore.core.checks import finite_real, shown
from simcore.core.chemistry import Chemistry
from simcore.core.converters import Choice
from simcore.core.fuel_feeds import Feeds
from simcore.core.fuel_fields import (
    AUTHORED_RELATIVE_ERROR,
    ID,
    NAME,
    PROVENANCE,
    SURFACE_T_HALF_DIGIT_K,
    Amounts,
    checked,
    dangling,
    duplicate_ids,
    names_once,
    sums_to_one,
)
from simcore.core.geometry import whole_micrometres
from simcore.core.limits import WorldLimits
from simcore.core.materials import MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Format, MapOf, Nested, Real, Schema, Tagged, Whole, item_count

MAX_VARIANTS = 8  # the joint check visits every corner of the variant box: 2**8 = 256 corners at most
MAX_LENGTH_M = 1000.0  # a scene's extent bound (scene v1), so no recipe admits an object no world could hold
# fire_solid §4.2 (O179 R2): what the cutoffs may drop, as a fraction of an object's mass, over §4.6's longest graded
# window. §4.6 grades mass lost at 300 s relatively (tolerance 2.5%) and quotes FDS's own spread to 0.1% of it; half
# that digit, 0.05%, is 1/50 of the tolerance. At 25 kW/m² FDS's 25R1 run has lost 5.74% of the sample by 300 s
# (surface density 7.32099 to 6.90074 kg/m²), the smaller of the two cases, so as a fraction of the object it is:
TRUNCATION_WINDOW_S = 1500.0
MASS_LOST_AT_300_S = 0.0574  # of the sample, FDS 6.11.1, MaCFP NIST-StMU-FSRI 25R1, as shipped
MAX_TRUNCATED_MASS = 5e-4 * MASS_LOST_AT_300_S  # 2.87e-5
# ... and the heat they leave unabsorbed or unreleased, as a temperature: half the last digit of §4.6's surface-T spread
MAX_TRUNCATED_TEMPERATURE_K = SURFACE_T_HALF_DIGIT_K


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
# fire_solid §1.2: how deep each kind's nodes reach, by the KINDS field that says it: a slab's through its thickness
# (its back face is per dataset, §4.1), a rod's to its axis. A kind added to KINDS needs its row here (a test holds it).
DEPTH = MappingProxyType({"rod": "radius_m", "slab": "thickness_m"})
# fire_solid §1.2: the first node is at most sqrt(alpha x this), FDS's rule (V)
FIRST_NODE_TIME_S = 1.0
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
        *(Field(n, _DENSITY, units="kg/m3 of bulk") for n in ("min_kg_m3", "max_kg_m3", "default_kg_m3")),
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
            Field("void_fraction", Real(lo=0.0, hi=1.0), units="1", provenance=PROVENANCE),
            Field("bulk_density_kg_m3", Real(lo=0.0, lo_open=True, hi=1e5), units="kg/m3", provenance=PROVENANCE),
            Field(
                "loadings", Amounts(NAME, _DENSITY), required=False, default=MappingProxyType({}), units="kg/m3 of bulk"
            ),
            Field("kinds", Nested(KINDS)),
            Field("segment_class", SEGMENT_CLASS),
            Field("node_rule", NODE_RULE),
            Field("variants", MapOf(NAME, Nested(VARIANT), MAX_VARIANTS), required=False, default=MappingProxyType({})),
        )
    ),
)


Ranges = Mapping[str, tuple[float, float]]


@dataclass(frozen=True)
class Variant:
    """One closed variant key of a recipe: the loading it sets, its bounds and its default, in kg per m3 of bulk, with
    min <= default <= max (a non-finite bound is refused by the recipe's field rule first)."""

    loading: str
    min_kg_m3: float
    max_kg_m3: float
    default_kg_m3: float

    def __post_init__(self) -> None:
        if not self.min_kg_m3 <= self.default_kg_m3 <= self.max_kg_m3:
            bounds = f"{self.min_kg_m3!r}, {self.default_kg_m3!r}, {self.max_kg_m3!r}"
            message = f"variant on {shown(self.loading)}: needs min <= default <= max, got {bounds}"
            raise Refused(message, code=RefusalCode.VARIANT_BOUNDS, field="variants")


@dataclass(frozen=True)
class Recipe:
    """One fuel recipe (one file): what an object of it is made of, the kinds and sizes it admits, how it is cut into
    segments and nodes, and its variants. Its own rules: fractions sum to 1, the void is below 1, it admits a kind, each
    variant's min <= default <= max, one variant per loading, and a loading a variant sets is written at its default.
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
        what = f"recipe {NAME.convert(self.name, 'a recipe name')}"
        fields: dict[str, object] = {"name": self.name, "id": self.id, "representation": self.representation}
        fields |= {"components": self.components, "void_fraction": self.void_fraction, "kinds": self.kinds}
        fields |= {"bulk_density_kg_m3": self.bulk_density_kg_m3, "loadings": self.loadings}
        fields |= {"segment_class": self.segment_class, "node_rule": self.node_rule, "variants": self.variants}
        checked(self, RECIPE.schema, what, fields | {"provenance": self.provenance})
        sums_to_one(self.components, what, "components")
        if self.void_fraction >= 1.0:
            message = f"{what}: void_fraction must be below 1, got {self.void_fraction!r}"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="void_fraction")
        if not self.admitted:
            raise Refused(f"{what}: kinds must admit a rod or a slab", code=RefusalCode.MISSING_FIELD, field="kinds")
        _variants_hold(self, what)

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> Recipe:
        """The recipe from a document ``RECIPE`` has read."""
        return cls(**doc)  # type: ignore[arg-type]

    @property
    def admitted(self) -> Mapping[str, Ranges]:
        """Each admitted kind's ranges, in kind order."""
        return MappingProxyType({k: r for k, r in sorted(self.kinds.items()) if r is not None})

    @property
    def variant_specs(self) -> Mapping[str, Variant]:
        """The variants, typed, by name: the one place their mapping form is read."""
        return MappingProxyType({n: Variant(**v) for n, v in sorted(self.variants.items())})  # type: ignore[arg-type]

    @property
    def strip_length_m(self) -> float:
        return float(self.segment_class["length_m"])  # type: ignore[arg-type]  # the strip kind's one field

    @property
    def max_nodes_per_part(self) -> int:
        count: int = self.node_rule["max_nodes_per_part"]  # type: ignore[assignment]  # fds_stretch's Whole field
        return count

    @property
    def stretch(self) -> float:
        return float(self.node_rule["stretch"])  # type: ignore[arg-type]  # fds_stretch's Real field

    @property
    def deepest_m(self) -> Mapping[str, float]:
        """How deep each admitted kind's nodes must reach at most: a slab's largest thickness, a rod's largest radius
        (fire_solid §1.2), in kind order."""
        return MappingProxyType({kind: ranges[DEPTH[kind]][1] for kind, ranges in self.admitted.items()})


def _variants_hold(recipe: Recipe, what: str) -> None:
    """Each variant's min <= default <= max, one variant per loading, and the loading it sets written at its default,
    so the written value is a corner-checked one (Physics P1). A non-finite bound is the field's ``not_finite``."""
    targets: dict[str, str] = {}
    for name, v in recipe.variant_specs.items():  # each Variant holds its own min <= default <= max
        if v.loading in targets:
            message = f"{what}: variants {shown(targets[v.loading])} and {shown(name)} both set {shown(v.loading)}"
            raise Refused(message, code=RefusalCode.VARIANT_BOUNDS, field="variants")
        targets[v.loading] = name
        if v.loading in recipe.loadings and recipe.loadings[v.loading] != v.default_kg_m3:
            written = recipe.loadings[v.loading]
            message = f"{what}: {shown(v.loading)} is written {written!r}, its variant's default {v.default_kg_m3!r}"
            raise Refused(message, code=RefusalCode.VARIANT_BOUNDS, field="loadings")


@dataclass(frozen=True)
class FuelCatalogue:
    """Every fuel table, judged together, all or nothing (fire_solid §5.1): the one owner of the references between
    files. ``recipes`` are in load order (sorted file name order, ``loaders.load_recipes``); ids come from the files."""

    materials: MaterialTable
    chemistry: Chemistry
    recipes: tuple[Recipe, ...]
    limits: WorldLimits

    def __post_init__(self) -> None:
        object.__setattr__(self, "recipes", tuple(self.recipes))
        checks = (_names_once, _ids_once, _references_resolve, _within_limits, _loadings_fit, _melts_retained)
        for check in (*checks, _nodes_reach, _cuts_negligible):
            check(self)

    @property
    def by_name(self) -> Mapping[str, Recipe]:
        return MappingProxyType({r.name: r for r in self.recipes})

    @cached_property
    def feeds(self) -> Feeds:
        """The chemistry's feed graph, built once: the retention cap and the truncation bounds read it at every
        corner of every recipe's variant box (Trust T2)."""
        return Feeds.of(self.chemistry)


def _names_once(cat: FuelCatalogue) -> None:
    """No name in two namespaces (materials, components, species, recipes) and none twice in one, under the one name
    rule (``chemistry.names_once``): a recipe named ``wood`` beside the material is refused (Wire N-S6)."""
    spaces = (
        ("material", list(cat.materials.by_name)),
        ("component", list(cat.chemistry.components)),
        ("species", list(cat.chemistry.species)),
        ("recipe", [r.name for r in cat.recipes]),
    )
    names_once(spaces, "fuel catalogue")


def _ids_once(cat: FuelCatalogue) -> None:
    duplicate_ids({r.name: r.id for r in cat.recipes}, cat.chemistry.retired["recipes"], "recipes")


def _references_resolve(cat: FuelCatalogue) -> None:
    for recipe in cat.recipes:
        for field, names in (("components", recipe.components), ("loadings", recipe.loadings)):
            for name in names:
                if name not in cat.chemistry.components:
                    raise dangling(f"recipe {recipe.name}", field, name, "component")
        for variant, spec in recipe.variant_specs.items():
            if spec.loading not in recipe.loadings:
                raise dangling(f"recipe {recipe.name} variant {variant}", "loading", spec.loading, "loading")


def _within_limits(cat: FuelCatalogue) -> None:
    """The largest object each admitted kind allows fits the world's limits on its own, and no slab recipe admits a
    slab at or below the thinnest the limits allow (torch_pilot §3)."""
    lim = cat.limits
    for recipe in cat.recipes:
        strip_um = whole_micrometres(recipe.strip_length_m, f"recipe {recipe.name} segment length")
        for kind, ranges in recipe.admitted.items():
            length_um = whole_micrometres(ranges["length_m"][1], f"recipe {recipe.name} {kind} length")
            segments = -(-length_um // strip_um)  # ceil in whole micrometres (fire_solid §1.2, F13)
            across = 2.0 * math.pi * ranges["radius_m"][1] if kind == "rod" else ranges["width_m"][1]
            sizes = {
                "max_segments": (segments, lim.max_segments),
                "max_padded_nodes": (segments * 2 * recipe.max_nodes_per_part, lim.max_padded_nodes),
                "max_surface_m2": (length_um * 1e-6 * across, lim.max_surface_m2),
            }
            for limit, (size, most) in sizes.items():
                if size > most:
                    message = f"recipe {recipe.name}: its largest {kind} needs {size:g} against {limit} {most:g}"
                    raise Refused(message, code=RefusalCode.RANGE_EXCEEDS_LIMITS, field="kinds")
            if kind == "slab" and ranges["thickness_m"][0] <= lim.min_slab_thickness_m:
                message = f"recipe {recipe.name}: a slab may not be {lim.min_slab_thickness_m:g} m thick or thinner"
                raise Refused(message, code=RefusalCode.RANGE_EXCEEDS_LIMITS, field="kinds")


def first_node_m(recipe: Recipe, chemistry: Chemistry) -> float:
    """fire_solid §1.2: a recipe's first node, sqrt(alpha x ``FIRST_NODE_TIME_S``), with alpha the least k / (rho c) of
    its components and loadings at T∞,max + δ, where nodes are allocated at insertion. The solid sizes its nodes from
    this, and the catalogue judges their reach from it, so the two can't disagree."""
    t_k = chemistry.cutoff.lowest_cut_k
    held = sorted({*recipe.components, *recipe.loadings})
    alpha = min(
        chemistry.property_at(n, "conductivity", t_k)
        / (chemistry.components[n].density_kg_m3 * chemistry.property_at(n, "specific_heat", t_k))
        for n in held
    )
    return math.sqrt(alpha * FIRST_NODE_TIME_S)


def node_reach_m(first_m: float, stretch: float, count: int) -> float:
    """How deep ``count`` nodes reach, the first ``first_m`` thick and each next ``stretch`` times the last: a running
    sum by repeated multiplication, never ``pow``, whose rounding is the platform library's."""
    reach, node = 0.0, first_m
    for _ in range(count):
        reach += node
        node *= stretch
    return reach


def _nodes_reach(cat: FuelCatalogue) -> None:
    """Each recipe's ``max_nodes_per_part`` nodes reach through its thickest admitted part (fire_solid §1.2), so no
    object the catalogue admits needs more nodes than the limits were judged with (Physics P6)."""
    for recipe in cat.recipes:
        first = first_node_m(recipe, cat.chemistry)
        reach = node_reach_m(first, recipe.stretch, recipe.max_nodes_per_part)
        for kind, depth in recipe.deepest_m.items():
            if reach < depth:
                rule = f"{recipe.max_nodes_per_part} nodes from {first:g} m at stretch {recipe.stretch:g}"
                message = f"recipe {recipe.name}: {rule} reach {reach:g} m, its deepest {kind} {depth:g} m"
                raise Refused(message, code=RefusalCode.NODE_COUNT, field="node_rule")


def bulk_tolerance(void_fraction: float) -> float:
    """The relative tolerance on a recipe's bulk density, by first-order propagation of each authored value's error
    (``AUTHORED_RELATIVE_ERROR``): the bulk density itself (1), the void, amplified by void / (1 - void) through
    (1 - void), and the skeleton density, a weighted harmonic mean whose fractions and densities add at most 2."""
    return AUTHORED_RELATIVE_ERROR * (3.0 + void_fraction / (1.0 - void_fraction))


def _loadings_fit(cat: FuelCatalogue) -> None:
    """The skeleton's bulk density is what its void and components give, and the loadings' joint volume fits the void
    at every corner of the variant box (fire_model §9.1; Wire N-S5)."""
    density = {n: c.density_kg_m3 for n, c in cat.chemistry.components.items()}
    for recipe in cat.recipes:
        solid = 1.0 / math.fsum(f / density[n] for n, f in sorted(recipe.components.items()))
        expected = (1.0 - recipe.void_fraction) * solid
        if abs(recipe.bulk_density_kg_m3 - expected) > bulk_tolerance(recipe.void_fraction) * expected:
            message = f"recipe {recipe.name}: bulk density {recipe.bulk_density_kg_m3!r}, its parts give {expected!r}"
            raise Refused(message, code=RefusalCode.JOINT_LOADING, field="bulk_density_kg_m3")
        for corner in _corners(recipe):
            volume = math.fsum(kg / density[n] for n, kg in sorted(corner.items()))
            if volume > recipe.void_fraction:
                message = f"recipe {recipe.name}: its loadings fill {volume:g} of a {recipe.void_fraction:g} void"
                raise Refused(message, code=RefusalCode.JOINT_LOADING, field="loadings")


def _corners(recipe: Recipe) -> Sequence[Mapping[str, float]]:
    """The loadings at every corner of the variant box: each variant at its min or its max, the rest as written. Corner
    ``c``'s bit ``i`` picks variant ``i``'s max."""
    variants = list(recipe.variant_specs.values())
    out: list[Mapping[str, float]] = []
    for c in range(2 ** len(variants)):
        picked = {v.loading: v.max_kg_m3 if c >> i & 1 else v.min_kg_m3 for i, v in enumerate(variants)}
        out.append({**recipe.loadings, **picked})
    return out


def _melts_retained(cat: FuelCatalogue) -> None:
    """fire_model §2.3's retention cap: a recipe whose melt would exceed it is refused at authoring, since dripping is
    deferred. The skeleton holds its shape, so a skeleton component that can become a liquid, by a melt or through a
    reaction's products, drips: refused. The loadings, each sized as the least dense liquid it can become (a liquid's
    mass is at most what made it), fit the void at every corner of the variant box (cap = void fraction x liquid
    density, joint across all loadings)."""
    density = {n: c.density_kg_m3 for n, c in cat.chemistry.components.items()}
    feeds = cat.feeds
    for recipe in cat.recipes:
        for name in sorted(recipe.components):
            if liquids := feeds.liquids_reached(name):
                message = f"recipe {recipe.name}: its skeleton's {name} can become {liquids[0]}, and nothing holds it"
                raise Refused(message, code=RefusalCode.RETENTION_CAP, field="components")
        for corner in _corners(recipe):
            volume = math.fsum(kg / _liquid_density(n, feeds, density) for n, kg in sorted(corner.items()))
            if volume > recipe.void_fraction:
                message = (
                    f"recipe {recipe.name}: its melted loadings fill {volume:g} of a {recipe.void_fraction:g} void"
                )
                raise Refused(message, code=RefusalCode.RETENTION_CAP, field="loadings")


def _liquid_density(name: str, feeds: Feeds, density: Mapping[str, float]) -> float:
    """The density ``name`` is held at in the void once melted: the least of the liquids it can become, else its own."""
    liquids = feeds.liquids_reached(name)
    return min(density[n] for n in liquids) if liquids else density[name]


def _cuts_negligible(cat: FuelCatalogue) -> None:
    """What the cutoffs may leave undone over ``TRUNCATION_WINDOW_S`` is within fire_solid §4.2's bounds, in mass at
    every corner of the variant box (``_mass_truncated``) and as a temperature of what remains (``_residue_heated``)
    over every component the object can hold at any corner."""
    for recipe in cat.recipes:
        held: set[str] = set()
        for corner in _corners(recipe):
            largest = cat.feeds.largest(recipe.components, recipe.bulk_density_kg_m3, corner)
            _mass_truncated(cat.chemistry, largest, recipe.name)
            held |= {n for n, w in largest.items() if w > 0.0}
        _residue_heated(cat.chemistry, held, recipe.name)


def _mass_truncated(chem: Chemistry, largest: Mapping[str, float], recipe: str) -> None:
    """Σ w^min(n,1)·k(T_cut)·t of the object's mass within ``MAX_TRUNCATED_MASS``, w each reactant's largest share
    (``Feeds.largest``): a layer's rate is k·rho0·(rho/rho0)^n, so a component at share w loses at most k·w^n·t of the
    object for n < 1, and k·w·t for n ≥ 1 (Physics P2)."""
    terms = []
    for _, r in sorted(chem.reactions.items()):
        w = largest[r.reactant]
        terms.append(w ** min(r.n, 1.0) * r.rate_per_s(r.t_cut_k) * TRUNCATION_WINDOW_S if w > 0.0 else 0.0)
    if (mass := math.fsum(terms)) > MAX_TRUNCATED_MASS:
        message = f"recipe {recipe}: its cutoffs drop {mass:g} of its mass, over {MAX_TRUNCATED_MASS:g}"
        raise Refused(message, code=RefusalCode.CUTOFF_TRUNCATES, field="t_cut_k")


def _residue_heated(chem: Chemistry, held: set[str], recipe: str) -> None:
    """The heat the cutoffs leave unreleased, as a temperature of the mass that remains, within
    ``MAX_TRUNCATED_TEMPERATURE_K`` (owner, 2026-12-17, O190; Physics P3). Per kilogram of a remainder with shares s,
    it is Σ s·H / Σ s·c, H a component's Σ k(T_cut)·t·|ΔH| over its reactions and c its specific heat at T∞,max + δ;
    that ratio is largest at a remainder of one component, so the bound is the largest H/c over ``held``. k·t is a
    kilogram's loss at its initial density, which bounds it for n ≥ 1; below that, a nearly spent remainder can lose
    more (known gap ``cutoff-heat-bound-assumes-order-at-least-one``)."""
    low = chem.cutoff.lowest_cut_k
    heat: dict[str, list[float]] = {n: [] for n in sorted(held)}
    for _, r in sorted(chem.reactions.items()):
        if r.reactant in heat:
            heat[r.reactant].append(r.rate_per_s(r.t_cut_k) * TRUNCATION_WINDOW_S * abs(r.heat_of_reaction_j_kg))
    for name, terms in heat.items():
        rise = math.fsum(terms) / chem.property_at(name, "specific_heat", low)
        if rise > MAX_TRUNCATED_TEMPERATURE_K:
            limit = MAX_TRUNCATED_TEMPERATURE_K
            message = f"recipe {recipe}: its cutoffs leave {rise:g} K in a remainder of {name}, over {limit:g} K"
            raise Refused(message, code=RefusalCode.CUTOFF_TRUNCATES, field="t_cut_k")
