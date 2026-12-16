"""Fire's material data as types: the chemistry file's components, species and reactions (fire_solid §5.1).

A chemistry document is read by ``CHEMISTRY`` and built by ``Chemistry.from_document``, which holds the file's own
rules: ids and names once each (under Maxim's name rule) and never a retired one, every reaction's reactant a component
and every yield a component or a species, yields summing to 1, a reacting component with exactly one composition, and
each cutoff at least the declared ambient cap plus its margin (fire_solid §4.2, O179). The truncation bound weighs a
cut reaction by its component's mass fraction, a recipe's, so ``FuelCatalogue`` holds it. Recipes and the catalogue
that judges the files together are ``simcore.core.fuel_catalogue``'s. The core reads no files;
``simcore.adapters.loaders`` does.

Chemistry v0 is structural (owner, 2026-12-07): atom balance, the Hess solve, net-heat cycles, transitions and the RAMP
schema with the components' thermal properties arrive with chemistry v1, before 6.1. Their keys are reserved here, so a
file can't use them early. The helpers both fuel modules share (``checked``, ``sums_to_one``, ``duplicate_ids``,
``dangling``, the provenance record) live here, the lower of the two.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

from simcore.core.checks import entity_key, shown
from simcore.core.converters import Choice
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Format, MapOf, Nested, Real, Schema, Text, Whole, item_count

# fire_model §9.1: yields and fractions sum to 1 within this, by math.fsum in key-sorted order, so the sum is one number
# whatever order the file wrote them in.
SUM_TOLERANCE = 1e-12
ID = Whole(0, 2**16 - 1)  # components, species and recipes are u16 ids (fire_solid §1.1's recipe_id)
NAME = Text()
# Budgets before allocation (boundaries §5.4), each a product bound: a table of MAX_ENTRIES rows, each holding at most
# MAX_PARTS names, converts at most 8,192 names per table. The PMMA and pine sets need a handful of each.
MAX_ENTRIES = 256
MAX_PARTS = 32
_SYMBOLS = (
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr "
    "Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir "
    "Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl "
    "Mc Lv Ts Og"
)
ELEMENTS = tuple(_SYMBOLS.split())
GAS_CONSTANT_J_MOLK = 8.314462618  # the SI value (exact since 2019)
ZERO_C_K = 273.15


@dataclass(frozen=True)
class Element:
    """A chemical element's symbol, as the periodic table writes it."""

    def convert(self, value: object, what: str) -> str:
        if type(value) is not str or value not in ELEMENTS:
            raise Refused(f"{what} must be an element's symbol, got {shown(value)}", code=RefusalCode.UNKNOWN_KIND)
        return value

    @property
    def bad(self) -> Bad:
        return (("Xx", RefusalCode.UNKNOWN_KIND), ("c", RefusalCode.UNKNOWN_KIND), (7, RefusalCode.UNKNOWN_KIND))


@dataclass(frozen=True)
class Amounts:
    """A mapping of names (read by ``key``) to numbers (read by ``value``), at most ``max_items`` of them, key-sorted:
    a formula's atom counts, a composition's fractions, a reaction's yields, a recipe's loadings."""

    key: Text | Element
    value: Real | Whole
    max_items: int = MAX_PARTS

    def convert(self, value: object, what: str) -> Mapping[str, float]:
        if not isinstance(value, Mapping):
            raise Refused(f"{what} must be a mapping, got {type(value).__name__}", code=RefusalCode.BAD_SHAPE)
        if item_count(value) > self.max_items:
            raise Refused(f"{what} holds at most {self.max_items} entries", code=RefusalCode.OVER_BUDGET)
        out = {self.key.convert(k, f"a name in {what}"): v for k, v in value.items()}
        return MappingProxyType({k: self.value.convert(v, f"{what} {k}") for k, v in sorted(out.items())})

    @property
    def bad(self) -> Bad:
        key = "C" if isinstance(self.key, Element) else "x"
        value, code = self.value.bad[0]
        return (([], RefusalCode.BAD_SHAPE), ({7: 1.0}, self.key.bad[0][1]), ({key: value}, code))


@dataclass(frozen=True)
class Citation:
    """Where a value came from: printable text of 1 to ``max_chars`` characters with no outer spaces. Never shown to
    an agent, so punctuation is fine; a control or bidi character (``str.isprintable``) is still refused."""

    max_chars: int = 512

    def convert(self, value: object, what: str) -> str:
        ok = type(value) is str and 0 < len(value) <= self.max_chars and value.isprintable() and value == value.strip()
        if not ok:
            rule = f"printable text of 1 to {self.max_chars} characters with no outer spaces"
            raise Refused(f"{what} must be {rule}, got {shown(value)}", code=RefusalCode.BAD_TEXT)
        return str(value)

    @property
    def bad(self) -> Bad:
        return tuple((v, RefusalCode.BAD_TEXT) for v in (7, "", " x", "a\u202eb", "x" * (self.max_chars + 1)))


# A cited value's record (fire_model §9.1; tile §5.1). The tags are fire_solid's evidence tags V, S and D spelt out,
# plus `[engineering]`, the tag its tables give a chosen number; M is not one: a value from memory is verified before
# it enters data/, so `memory` is refused as an unknown kind.
PROVENANCE_TAGS = ("derived", "engineering", "primary", "secondhand")
PROVENANCE = Schema((Field("tag", Choice(PROVENANCE_TAGS)), Field("source", Citation())))


def sums_to_one(amounts: Mapping[str, float], what: str, field: str) -> None:
    """``amounts`` sum to 1 within ``SUM_TOLERANCE`` by ``math.fsum`` in key-sorted order, or a Refused naming
    ``field``."""
    total = math.fsum(amounts[k] for k in sorted(amounts))
    if abs(total - 1.0) > SUM_TOLERANCE:
        message = f"{what}: {field} must sum to 1 within {SUM_TOLERANCE:g}, got {total!r}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field=field)


_FRACTION = Real(lo=0.0, lo_open=True, hi=1.0)
_COUNT = Real(lo=0.0, lo_open=True, hi=1e6)  # atoms per formula unit; a polymer's repeat unit may be fractional
_FORMULA = Field("formula", Amounts(Element(), _COUNT, len(ELEMENTS)), required=False, nullable=True, units="atoms")
_MASS = Field("mass_fractions", Amounts(Element(), _FRACTION, len(ELEMENTS)), required=False, nullable=True, units="1")
COMPONENT = Schema(
    (
        Field("id", ID),
        Field("density_kg_m3", Real(lo=0.05, hi=1e5), units="kg/m3", provenance=PROVENANCE),  # materials' bounds
        _FORMULA,
        _MASS,
    ),
    reserved={
        k: "thermal properties arrive with chemistry v1's RAMPs, before 6.1"
        for k in ("conductivity_w_mk", "specific_heat_j_kgk", "emissivity", "absorption_coefficient_per_m")
    },
)
SPECIES = Schema((Field("id", ID), _FORMULA))
# FDS's n-step Arrhenius (fire_solid §4.2): A > 0, E ≥ 0, n ≥ 0 (fire_model §9.1). n stops at 10, past every published
# set: the exact update raises a remaining fraction to 1 - n, which overflows a float below 7.7e-4 at n = 100. The heat
# of reaction is per kilogram of reactant consumed, positive when the reaction absorbs heat (FDS's sign).
REACTION = Schema(
    (
        Field("reactant", NAME),
        Field("a_per_s", Real(lo=0.0, lo_open=True, hi=1e40), units="1/s", provenance=PROVENANCE),
        Field("e_j_mol", Real(lo=0.0, hi=1e7), units="J/mol", provenance=PROVENANCE),
        Field("n", Real(lo=0.0, hi=10.0), units="1", provenance=PROVENANCE),
        Field("t_cut_k", Real(lo=0.0, lo_open=True, hi=1e4), units="K", provenance=PROVENANCE),
        Field("heat_of_reaction_j_kg", Real(lo=-1e9, hi=1e9), units="J/kg reactant", provenance=PROVENANCE),
        Field("yields", Amounts(NAME, _FRACTION), units="kg/kg reactant", provenance=PROVENANCE),
    )
)
# fire_solid §4.2 (O179): a cooling surface only approaches the ambient, so a cutoff fires only above the warmest
# ambient a scene may have, T∞,max, by a margin δ that cooling crosses. Both are declared here, with provenance.
CUTOFF = Schema(
    (
        Field("ambient_cap_c", Real(lo=-ZERO_C_K, lo_open=True, hi=3000.0), units="C", provenance=PROVENANCE),
        Field("margin_k", Real(lo=0.0, lo_open=True, hi=1000.0), units="K", provenance=PROVENANCE),
    )
)
_NO_IDS: Mapping[str, int] = MappingProxyType({})
RETIRED = Schema(
    tuple(
        Field(n, Amounts(NAME, ID, MAX_ENTRIES), required=False, default=_NO_IDS, units="id")
        for n in ("components", "species", "recipes")
    )
)
# Leaving `retired:` out and writing it empty read as one value, so the two spellings digest alike (Wire S1).
_NONE_RETIRED: Mapping[str, Mapping[str, int]] = MappingProxyType(
    dict.fromkeys(("components", "species", "recipes"), _NO_IDS)
)
_V0_REFUSED = (
    "v0 bounded each cutoff by a 1e-9 /s rate, which put T_cut below room temperature for real kinetics; v1 declares "
    "cutoff: {ambient_cap_c, margin_k} and holds each t_cut_k at or above their sum (fire_solid §4.2, O179)"
)
CHEMISTRY = Format(
    "chemistry",
    1,
    Schema(
        (
            Field("cutoff", Nested(CUTOFF)),
            Field("components", MapOf(NAME, Nested(COMPONENT), MAX_ENTRIES)),
            Field("species", MapOf(NAME, Nested(SPECIES), MAX_ENTRIES)),
            Field("reactions", MapOf(NAME, Nested(REACTION), MAX_ENTRIES)),
            # ids no longer in use, by the name they had, never reused (as 5a's retired verbs); recipes have no file
            # once retired, so theirs are listed here too (owner, 2026-12-07)
            Field("retired", Nested(RETIRED), required=False, default=_NONE_RETIRED),
        ),
        reserved={k: "arrives with chemistry v1, before 6.1" for k in ("transitions", "ramps")},
    ),
    refused={0: _V0_REFUSED},
)


def checked(value: object, schema: Schema, what: str, fields: Mapping[str, object]) -> None:
    """A validating constructor's one step: ``fields`` (each of ``schema``'s fields of ``value``, a frozen dataclass,
    named explicitly by its caller) converted by the schema's rule and set back, so a hand-built value meets the file's
    rules."""
    for name, converted in schema.check(fields, what).items():
        object.__setattr__(value, name, converted)


Composition = Mapping[str, float] | None
Provenance = Mapping[str, object]


@dataclass(frozen=True)
class Component:
    """A condensed-phase component (virgin wood, char, PMMA, paraffin): its id, its density, and the composition a
    reacting component must carry (a formula or elemental mass fractions, never both)."""

    name: str
    id: int
    density_kg_m3: float
    provenance: Provenance
    formula: Composition = None
    mass_fractions: Composition = None

    def __post_init__(self) -> None:
        what = f"component {NAME.convert(self.name, 'a component name')}"
        fields: dict[str, object] = {"id": self.id, "density_kg_m3": self.density_kg_m3, "formula": self.formula}
        checked(self, COMPONENT, what, fields | {"mass_fractions": self.mass_fractions, "provenance": self.provenance})
        if self.formula is not None and self.mass_fractions is not None:
            raise Refused(f"{what}: give a formula or mass_fractions, not both", code=RefusalCode.BAD_SHAPE,
                          field="mass_fractions")  # fmt: skip
        if self.mass_fractions is not None:
            sums_to_one(self.mass_fractions, what, "mass_fractions")

    @property
    def has_composition(self) -> bool:
        return self.formula is not None or self.mass_fractions is not None


@dataclass(frozen=True)
class Species:
    """A gas-phase product (MMA vapour, CO2, H2O), which leaves to the outside reservoir in Phase 1."""

    name: str
    id: int
    formula: Composition = None

    def __post_init__(self) -> None:
        what = f"species {NAME.convert(self.name, 'a species name')}"
        checked(self, SPECIES, what, {"id": self.id, "formula": self.formula})


@dataclass(frozen=True)
class Reaction:
    """One Arrhenius step on one component (fire_solid §4.2), with its cutoff and what a kilogram of it yields."""

    name: str
    reactant: str
    a_per_s: float
    e_j_mol: float
    n: float
    t_cut_k: float
    heat_of_reaction_j_kg: float
    yields: Mapping[str, float]
    provenance: Provenance

    def __post_init__(self) -> None:
        what = f"reaction {NAME.convert(self.name, 'a reaction name')}"
        fields: dict[str, object] = {"reactant": self.reactant, "a_per_s": self.a_per_s, "e_j_mol": self.e_j_mol}
        fields |= {"n": self.n, "t_cut_k": self.t_cut_k, "heat_of_reaction_j_kg": self.heat_of_reaction_j_kg}
        checked(self, REACTION, what, fields | {"yields": self.yields, "provenance": self.provenance})
        sums_to_one(self.yields, what, "yields")

    def rate_per_s(self, t_k: float) -> float:
        """k(T) = A e^(-E/(R T)) at ``t_k`` kelvin, and exactly 0 below the cutoff (fire_solid §4.2). At T_cut it is
        k(T_cut), the largest rate the cutoff ever zeroes, which the truncation bound reads."""
        if t_k < self.t_cut_k:
            return 0.0
        return self.a_per_s * math.exp(-self.e_j_mol / (GAS_CONSTANT_J_MOLK * t_k))


@dataclass(frozen=True)
class Cutoff:
    """The declared ambient cap T∞,max (°C) and the margin δ (K) every cutoff clears (fire_solid §4.2, O179)."""

    ambient_cap_c: float
    margin_k: float
    provenance: Provenance

    def __post_init__(self) -> None:
        fields = {"ambient_cap_c": self.ambient_cap_c, "margin_k": self.margin_k, "provenance": self.provenance}
        checked(self, CUTOFF, "chemistry cutoff", fields)

    @property
    def lowest_cut_k(self) -> float:
        """T∞,max + δ in kelvin: no cutoff may sit below it, and a cut reaction's rate is read there."""
        return self.ambient_cap_c + ZERO_C_K + self.margin_k


@dataclass(frozen=True)
class Chemistry:
    """The chemistry file's tables, judged together: each entry keyed by its own name, names once across components and
    species under Maxim's name rule, ids once per table and never a retired one, each reaction's reactant a component
    and each yield a component or a species, every reacting component with a composition (fire_model §9.1's per-file
    refusals, v0's structural part)."""

    components: Mapping[str, Component]
    species: Mapping[str, Species]
    reactions: Mapping[str, Reaction]
    retired: Mapping[str, Mapping[str, int]] = _NONE_RETIRED
    cutoff: Cutoff = field(kw_only=True)  # required: forgetting it is a TypeError, never a default cap

    def __post_init__(self) -> None:
        object.__setattr__(self, "components", MappingProxyType(dict(self.components)))
        object.__setattr__(self, "species", MappingProxyType(dict(self.species)))
        object.__setattr__(self, "reactions", MappingProxyType(dict(self.reactions)))
        object.__setattr__(self, "retired", RETIRED.read(self.retired, "chemistry retired"))
        if type(self.cutoff) is not Cutoff:  # exactly: a subclass could skip its checks (as imagination's primitives)
            message = f"chemistry cutoff must be a Cutoff, got {type(self.cutoff).__name__}"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="cutoff")
        checks = (self._keys_are_names, self._names_once, self._ids_once, self._references_resolve, self._cuts_clear)
        for check in checks:
            check()

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> Chemistry:
        """The chemistry from a document ``CHEMISTRY`` has read."""
        tables: dict[str, type[Component | Species | Reaction]] = {
            "components": Component,
            "species": Species,
            "reactions": Reaction,
        }
        rows: dict[str, Mapping[str, Mapping[str, Any]]] = {t: doc[t] for t in tables}  # type: ignore[misc]
        built = {t: {n: make(name=n, **v) for n, v in rows[t].items()} for t, make in tables.items()}
        cutoff = Cutoff(**doc["cutoff"])  # type: ignore[arg-type]  # CHEMISTRY read it: a mapping of its fields
        return cls(**built, cutoff=cutoff, retired=doc["retired"])  # type: ignore[arg-type]

    def _keys_are_names(self) -> None:
        tables: tuple[Mapping[str, Component | Species | Reaction], ...] = (
            self.components,
            self.species,
            self.reactions,
        )
        for table in tables:
            for key, entry in table.items():
                if key != entry.name:
                    message = f"chemistry: {shown(key)} holds the entry named {shown(entry.name)}"
                    raise Refused(message, code=RefusalCode.BAD_NAME, field="name")

    def _names_once(self) -> None:
        names_once((("component", list(self.components)), ("species", list(self.species))), "chemistry")

    def _ids_once(self) -> None:
        tables: tuple[tuple[str, Mapping[str, Component | Species]], ...] = (
            ("components", self.components),
            ("species", self.species),
        )
        for table, entries in tables:
            duplicate_ids({n: e.id for n, e in entries.items()}, self.retired[table], f"chemistry {table}")

    def _references_resolve(self) -> None:
        for name, reaction in sorted(self.reactions.items()):
            if reaction.reactant not in self.components:
                raise dangling(f"reaction {name}", "reactant", reaction.reactant, "component")
            if not self.components[reaction.reactant].has_composition:
                message = f"component {reaction.reactant} reacts, so it needs a formula or mass_fractions"
                raise Refused(message, code=RefusalCode.MISSING_FIELD, field="formula")
            for product in reaction.yields:
                if product not in self.components and product not in self.species:
                    raise dangling(f"reaction {name}", "yields", product, "component or species")

    def _cuts_clear(self) -> None:
        """Each cutoff at or above T∞,max + δ (O179 R1): one at or below the ambient never fires, since a cooling
        surface only approaches it, so the reaction it cuts would run forever at its ambient rate."""
        lowest = self.cutoff.lowest_cut_k
        for name, reaction in sorted(self.reactions.items()):
            if reaction.t_cut_k < lowest:
                message = f"reaction {name}: t_cut_k {reaction.t_cut_k!r} is below cap plus margin, {lowest!r}"
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="t_cut_k")


def names_once(spaces: Sequence[tuple[str, Sequence[str]]], what: str) -> None:
    """The one name rule (Architecture S5, delta D-S2): names compared as Maxim resolves them (``entity_key``), so two
    names in one namespace that are one name are ``name_taken``, and in two namespaces ``name_in_two_namespaces``."""
    owners: dict[str, tuple[str, str]] = {}
    for space, names in spaces:
        for name in names:
            key = entity_key(name)
            if key in owners:
                other_space, other = owners[key]
                code = RefusalCode.NAME_TAKEN if other_space == space else RefusalCode.NAME_IN_TWO_NAMESPACES
                message = f"{what}: {space} {shown(name)} and {other_space} {shown(other)} are one name"
                raise Refused(message, code=code, field="name")
            owners[key] = (space, name)


def duplicate_ids(ids: Mapping[str, int], retired: Mapping[str, int], what: str) -> None:
    """A Refused (``duplicate_id``) for two names with one id, a name with an id ``retired`` lists, a retired name
    still in use, or two retired names on one id."""
    by_id: dict[int, str] = {}
    live = {entity_key(n) for n in ids}
    for name, value in sorted(retired.items()):
        if entity_key(name) in live or value in by_id:
            message = f"{what}: retired {shown(name)} (id {value}) is still in use or shares its id"
            raise Refused(message, code=RefusalCode.DUPLICATE_ID)
        by_id[value] = f"retired {name}"
    for name, value in sorted(ids.items()):
        if value in by_id:
            message = f"{what}: {shown(name)} takes id {value}, already {shown(by_id[value])}"
            raise Refused(message, code=RefusalCode.DUPLICATE_ID)
        by_id[value] = name


def dangling(what: str, field: str, name: str, kind: str) -> Refused:
    """The refusal for a reference to a name no table holds."""
    message = f"{what}: {field} names {shown(name)}, which is no {kind}"
    return Refused(message, code=RefusalCode.DANGLING_REFERENCE, field=field)
