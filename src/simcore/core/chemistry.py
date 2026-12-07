"""Fire's material data as types: the chemistry file's components, species and reactions (fire_solid §5.1).

A chemistry document is read by ``CHEMISTRY`` and built by ``Chemistry.from_document``, which holds the file's own
rules: ids and names once each, every reaction's reactant a component and every yield a component or a species, yields
summing to 1, and a reacting component with exactly one composition. Recipes and the catalogue that judges the files
together are ``simcore.core.fuel_catalogue``'s. The core reads no files; ``simcore.adapters.loaders`` does.

Chemistry v0 is structural (owner, 2026-12-07): atom balance, the Hess solve, net-heat cycles, transitions and the RAMP
schema with the components' thermal properties arrive with chemistry v1, before 6.1. Their keys are reserved here, so a
file can't use them early.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from simcore.core.checks import shown
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Format, MapOf, Nested, Real, Schema, Text, Whole, item_count

# fire_model §9.1: yields and fractions sum to 1 within this, by math.fsum in key-sorted order, so the sum is one number
# whatever order the file wrote them in.
SUM_TOLERANCE = 1e-12
ID = Whole(0, 2**16 - 1)  # components, species and recipes are u16 ids (fire_solid §1.1's recipe_id)
NAME = Text()
MAX_ENTRIES = 1024  # per table: budgets before allocation (boundaries §5.4); the PMMA and pine sets need a handful
_SYMBOLS = (
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr "
    "Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir "
    "Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl "
    "Mc Lv Ts Og"
)
ELEMENTS = tuple(_SYMBOLS.split())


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
    """A mapping of names (read by ``key``) to numbers (read by ``value``), at most ``max_items`` of them: a
    formula's atom counts, a composition's fractions, a reaction's yields, a recipe's loadings."""

    key: Text | Element
    value: Real | Whole
    max_items: int = MAX_ENTRIES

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
        Field("density_kg_m3", Real(lo=0.05, hi=1e5), units="kg/m3", provenance=True),  # materials' validity bounds
        _FORMULA,
        _MASS,
    ),
    reserved={
        k: "thermal properties arrive with chemistry v1's RAMPs, before 6.1"
        for k in ("conductivity_w_mk", "specific_heat_j_kgk", "emissivity", "absorption_coefficient_per_m")
    },
)
SPECIES = Schema((Field("id", ID), _FORMULA))
# FDS's n-step Arrhenius (fire_solid §4.2): A > 0, E ≥ 0, n ≥ 0 (fire_model §9.1), each bounded past any published set.
REACTION = Schema(
    (
        Field("reactant", NAME),
        Field("a_per_s", Real(lo=0.0, lo_open=True, hi=1e40), units="1/s", provenance=True),
        Field("e_j_mol", Real(lo=0.0, hi=1e7), units="J/mol", provenance=True),
        Field("n", Real(lo=0.0, hi=100.0), units="1", provenance=True),
        Field("t_cut_k", Real(lo=0.0, lo_open=True, hi=1e4), units="K", provenance=True),
        Field("heat_of_reaction_j_kg", Real(lo=-1e9, hi=1e9), units="J/kg", provenance=True),
        Field("yields", Amounts(NAME, _FRACTION), units="kg/kg"),
    )
)
_IDS = Schema(
    tuple(
        Field(n, Amounts(NAME, ID), required=False, default=MappingProxyType({}), units="id")
        for n in ("components", "species", "recipes")
    )
)
CHEMISTRY = Format(
    "chemistry",
    0,
    Schema(
        (
            Field("components", MapOf(NAME, Nested(COMPONENT), MAX_ENTRIES)),
            Field("species", MapOf(NAME, Nested(SPECIES), MAX_ENTRIES)),
            Field("reactions", MapOf(NAME, Nested(REACTION), MAX_ENTRIES)),
            # ids no longer in use, by the name they had, never reused (as 5a's retired verbs); recipes have no file
            # once retired, so theirs are listed here too
            Field("retired", Nested(_IDS), required=False, default=MappingProxyType({})),
        ),
        reserved={k: "arrives with chemistry v1, before 6.1" for k in ("transitions", "ramps")},
    ),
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
        fields: dict[str, object] = {"id": self.id, "density_kg_m3": self.density_kg_m3, "formula": self.formula}
        fields |= {"mass_fractions": self.mass_fractions, "provenance": self.provenance}
        checked(self, COMPONENT, f"component {shown(self.name)}", fields)
        if self.formula is not None and self.mass_fractions is not None:
            message = f"component {self.name}: give a formula or mass_fractions, not both"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="mass_fractions")
        if self.mass_fractions is not None:
            sums_to_one(self.mass_fractions, f"component {self.name}", "mass_fractions")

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
        checked(self, SPECIES, f"species {shown(self.name)}", {"id": self.id, "formula": self.formula})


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
        fields: dict[str, object] = {
            "reactant": self.reactant,
            "a_per_s": self.a_per_s,
            "e_j_mol": self.e_j_mol,
            "n": self.n,
        }
        fields |= {"t_cut_k": self.t_cut_k, "heat_of_reaction_j_kg": self.heat_of_reaction_j_kg}
        checked(
            self,
            REACTION,
            f"reaction {shown(self.name)}",
            fields | {"yields": self.yields, "provenance": self.provenance},
        )
        sums_to_one(self.yields, f"reaction {self.name}", "yields")


@dataclass(frozen=True)
class Chemistry:
    """The chemistry file's tables, judged together: ids once per table and never a retired one, names once across
    components and species, each reaction's reactant a component and each yield a component or a species, and every
    reacting component with a composition (fire_model §9.1's per-file refusals, v0's structural part)."""

    components: Mapping[str, Component]
    species: Mapping[str, Species]
    reactions: Mapping[str, Reaction]
    retired: Mapping[str, Mapping[str, float]]

    def __post_init__(self) -> None:
        object.__setattr__(self, "components", MappingProxyType(dict(self.components)))
        object.__setattr__(self, "species", MappingProxyType(dict(self.species)))
        object.__setattr__(self, "reactions", MappingProxyType(dict(self.reactions)))
        object.__setattr__(self, "retired", MappingProxyType(dict(self.retired)))
        for check in (self._ids_once, self._names_once, self._references_resolve):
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
        return cls(**built, retired=doc["retired"])  # type: ignore[arg-type]

    def _ids_once(self) -> None:
        tables: tuple[tuple[str, Mapping[str, Component | Species]], ...] = (
            ("components", self.components),
            ("species", self.species),
        )
        for table, entries in tables:
            retired = {int(i): n for n, i in self.retired.get(table, {}).items()}
            duplicate_ids({n: e.id for n, e in entries.items()}, retired, f"chemistry {table}")

    def _names_once(self) -> None:
        if both := sorted(set(self.components) & set(self.species)):
            message = f"chemistry: {both} named as both a component and a species"
            raise Refused(message, code=RefusalCode.NAME_IN_TWO_NAMESPACES)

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


def duplicate_ids(ids: Mapping[str, int], retired: Mapping[int, str], what: str) -> None:
    """A Refused (``duplicate_id``) for two names with one id, or a name with an id ``retired`` lists."""
    seen: dict[int, str] = {}
    for name, value in sorted(ids.items()):
        if value in seen:
            raise Refused(f"{what}: {seen[value]} and {name} share id {value}", code=RefusalCode.DUPLICATE_ID)
        if value in retired:
            message = f"{what}: {name} takes id {value}, retired from {retired[value]}"
            raise Refused(message, code=RefusalCode.DUPLICATE_ID)
        seen[value] = name


def dangling(what: str, field: str, name: str, kind: str) -> Refused:
    """The refusal for a reference to a name no table holds."""
    message = f"{what}: {field} names {shown(name)}, which is no {kind}"
    return Refused(message, code=RefusalCode.DANGLING_REFERENCE, field=field)
