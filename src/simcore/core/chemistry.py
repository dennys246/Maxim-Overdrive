"""Fire's material data as types: the chemistry file's components, species, reactions, transitions and RAMPs
(fire_solid §5.1).

A chemistry document is read by ``CHEMISTRY`` and built by ``Chemistry.from_document``, which holds the file's own
rules: ids and names once each (under Maxim's name rule) and never a retired one, every reaction's and transition's
reactant a component, every yield a component or a species, a melt's product a component and an evaporation's a
species, yields summing to 1, each thermal property a constant or a RAMP of its own quantity, each reaction's validity
floor at least the declared ambient cap plus its margin (``docs/design/validity_floor.md``, O197), and fire_model
§9.1's atom and heat closure over every reaction and transition (``simcore.core.fuel_closure``, which also reads each
composition). The retention caps weigh a component by a recipe's mass fractions, so ``FuelCatalogue`` holds them. The
field vocabulary both fuel files share is ``simcore.core.fuel_fields``'s.
The core reads no files; ``simcore.adapters.loaders`` does.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

from simcore.core.checks import shown
from simcore.core.converters import Choice
from simcore.core.fuel_closure import Move, atoms_close, heats_close
from simcore.core.fuel_composition import COMPOSITION, elemental, fractions_sum
from simcore.core.fuel_fields import (
    ID,
    KELVIN,
    MAX_ENTRIES,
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
from simcore.core.fuel_thermal import RAMP, Ramp, thermal_property
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, MapOf, Nested, Real, Schema

GAS_CONSTANT_J_MOLK = 8.314462618  # the SI value (exact since 2019)
ZERO_C_K = 273.15


_FRACTION = Real(lo=0.0, lo_open=True, hi=1.0)
COMPONENT = Schema(
    (
        Field("id", ID),
        Field("density_kg_m3", Real(lo=0.05, hi=1e5), units="kg/m3", provenance=PROVENANCE),  # materials' bounds
        # fire_solid §4.1: what the solid reads of every component, the liquid a melt makes included
        Field("conductivity", thermal_property("conductivity")),
        Field("specific_heat", thermal_property("specific_heat")),
        Field("emissivity", Real(lo=0.0, lo_open=True, hi=1.0), units="1", provenance=PROVENANCE),
        # in-depth absorption (§4.1); a large coefficient recovers surface absorption, as pine's opaque sets use
        Field("absorption_coefficient_per_m", Real(lo=0.0, lo_open=True, hi=1e9), units="1/m", provenance=PROVENANCE),
        COMPOSITION,
    )
)
# A species' specific heat carries its sensible heat between the temperatures the moves it is in are given at (the
# Hess solve's Kirchhoff terms, fire_solid §5.1) and, in 6.1, the gas products' enthalpy out (§5.4).
SPECIES = Schema((Field("id", ID), Field("specific_heat", thermal_property("specific_heat")), COMPOSITION))
# FDS's n-step Arrhenius (fire_solid §4.2): A > 0, E ≥ 0, n ≥ 0 (fire_model §9.1). n stops at 10, past every published
# set: the exact update raises a remaining fraction to 1 - n, which overflows a float below 7.7e-4 at n = 100. The heat
# of reaction is per kilogram of reactant consumed, positive when the reaction absorbs heat (FDS's sign).
REACTION = Schema(
    (
        Field("reactant", NAME),
        Field("a_per_s", Real(lo=0.0, lo_open=True, hi=1e40), units="1/s", provenance=PROVENANCE),
        Field("e_j_mol", Real(lo=0.0, hi=1e7), units="J/mol", provenance=PROVENANCE),
        Field("n", Real(lo=0.0, hi=10.0), units="1", provenance=PROVENANCE),
        # its validity floor: the rate is exactly 0 below it (validity_floor.md §1, O197)
        Field("t_valid_k", Real(lo=0.0, lo_open=True, hi=1e4), units="K", provenance=PROVENANCE),
        Field("heat_of_reaction_j_kg", Real(lo=-1e9, hi=1e9), units="J/kg reactant", provenance=PROVENANCE),
        # the temperature its heat is given at (FDS's reference temperature; owner, 2026-12-17, O190)
        Field("heat_reference_k", KELVIN, units="K", provenance=PROVENANCE),
        Field("yields", Amounts(NAME, _FRACTION), units="kg/kg reactant", provenance=PROVENANCE),
    )
)
# fire_solid §4.2 (O179): a cooling surface only approaches the ambient, so a floor holds only above the warmest
# ambient a scene may have, T∞,max, by a margin δ that cooling crosses. Both are declared here, with provenance.
CUTOFF = Schema(
    (
        Field("ambient_cap_c", Real(lo=-ZERO_C_K, lo_open=True, hi=3000.0), units="celsius", provenance=PROVENANCE),
        Field("margin_k", Real(lo=0.0, lo_open=True, hi=1000.0), units="K", provenance=PROVENANCE),
    )
)
# fire_model §2.3: a melt moves a component to its liquid (a component) at t_k, an evaporation moves it to a species;
# each absorbs its latent heat per kilogram moved, and a melt runs back the same way when the liquid cools (one entry).
TRANSITION_KINDS = ("evaporation", "melt")
TRANSITION = Schema(
    (
        Field("kind", Choice(TRANSITION_KINDS)),
        Field("reactant", NAME),
        Field("product", NAME),
        Field("t_k", KELVIN, units="K", provenance=PROVENANCE),
        Field("latent_heat_j_kg", Real(lo=0.0, lo_open=True, hi=1e8), units="J/kg", provenance=PROVENANCE),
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
    "cutoff: {ambient_cap_c, margin_k} and holds each reaction's floor, now t_valid_k, at or above their sum "
    "(fire_solid §4.2, O179)"
)
_V1_REFUSED = (
    "v1 cut each reaction at a temperature whose truncation the catalogue bounded at load; v2 cites each reaction's "
    "validity floor, t_valid_k, below which its rate is exactly 0, and bounds nothing (validity_floor.md, O197)"
)
CHEMISTRY = Format(
    "chemistry",
    2,
    Schema(
        (
            Field("cutoff", Nested(CUTOFF)),
            Field("components", MapOf(NAME, Nested(COMPONENT), MAX_ENTRIES)),
            Field("species", MapOf(NAME, Nested(SPECIES), MAX_ENTRIES)),
            Field("reactions", MapOf(NAME, Nested(REACTION), MAX_ENTRIES)),
            Field("transitions", MapOf(NAME, Nested(TRANSITION), MAX_ENTRIES)),
            Field("ramps", MapOf(NAME, Nested(RAMP), MAX_ENTRIES)),
            # ids no longer in use, by the name they had, never reused (as 5a's retired verbs); recipes have no file
            # once retired, so theirs are listed here too (owner, 2026-12-07)
            Field("retired", Nested(RETIRED), required=False, default=_NONE_RETIRED),
        ),
    ),
    refused={0: _V0_REFUSED, 1: _V1_REFUSED},
)


Provenance = Mapping[str, object]


@dataclass(frozen=True)
class Component:
    """A condensed-phase component (virgin wood, char, PMMA, paraffin, its liquid): its id, its density, what the solid
    reads of it (fire_solid §4.1: conductivity and specific heat, each a constant or a RAMP, emissivity and in-depth
    absorption), and its composition (a formula, mass fractions or solved; fire_model §9.1)."""

    name: str
    id: int
    density_kg_m3: float
    provenance: Provenance
    # required, keyword-only: forgetting one is a TypeError, never a default property
    composition: Mapping[str, Any] = field(kw_only=True)
    conductivity: Mapping[str, Any] = field(kw_only=True)
    specific_heat: Mapping[str, Any] = field(kw_only=True)
    emissivity: float = field(kw_only=True)
    absorption_coefficient_per_m: float = field(kw_only=True)

    def __post_init__(self) -> None:
        what = f"component {NAME.convert(self.name, 'a component name')}"
        fields: dict[str, object] = {"id": self.id, "density_kg_m3": self.density_kg_m3}
        fields |= {"conductivity": self.conductivity, "specific_heat": self.specific_heat}
        fields |= {"emissivity": self.emissivity, "absorption_coefficient_per_m": self.absorption_coefficient_per_m}
        checked(self, COMPONENT, what, fields | {"composition": self.composition, "provenance": self.provenance})
        fractions_sum(self.composition, what)

    @property
    def properties(self) -> Mapping[str, Mapping[str, Any]]:
        """The properties that may be RAMPs, by quantity: each ``{kind: constant, value}`` or ``{kind: ramp, ramp}``."""
        return MappingProxyType({"conductivity": self.conductivity, "specific_heat": self.specific_heat})


@dataclass(frozen=True)
class Species:
    """A gas-phase product (MMA vapour, CO2, H2O), which leaves to the outside reservoir in Phase 1, and its
    composition."""

    name: str
    id: int
    composition: Mapping[str, Any] = field(kw_only=True)
    specific_heat: Mapping[str, Any] = field(kw_only=True)

    def __post_init__(self) -> None:
        what = f"species {NAME.convert(self.name, 'a species name')}"
        fields = {"id": self.id, "composition": self.composition, "specific_heat": self.specific_heat}
        checked(self, SPECIES, what, fields)
        fractions_sum(self.composition, what)

    @property
    def properties(self) -> Mapping[str, Mapping[str, Any]]:
        """The properties that may be RAMPs, by quantity: a species' specific heat."""
        return MappingProxyType({"specific_heat": self.specific_heat})


@dataclass(frozen=True)
class Reaction:
    """One Arrhenius step on one component (fire_solid §4.2), with its validity floor and what a kilogram of it
    yields."""

    name: str
    reactant: str
    a_per_s: float
    e_j_mol: float
    n: float
    t_valid_k: float
    heat_of_reaction_j_kg: float
    yields: Mapping[str, float]
    provenance: Provenance
    heat_reference_k: float = field(kw_only=True)

    def __post_init__(self) -> None:
        what = f"reaction {NAME.convert(self.name, 'a reaction name')}"
        fields: dict[str, object] = {"reactant": self.reactant, "a_per_s": self.a_per_s, "e_j_mol": self.e_j_mol}
        fields |= {"n": self.n, "t_valid_k": self.t_valid_k, "heat_of_reaction_j_kg": self.heat_of_reaction_j_kg}
        fields |= {"heat_reference_k": self.heat_reference_k}
        checked(self, REACTION, what, fields | {"yields": self.yields, "provenance": self.provenance})
        sums_to_one(self.yields, what, "yields")
        if self.reactant in self.yields:
            message = f"{what}: yields its own reactant {shown(self.reactant)}"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="yields")

    def rate_per_s(self, t_k: float) -> float:
        """k(T) = A e^(-E/(R T)) at ``t_k`` kelvin at or above the validity floor, and exactly 0 below it
        (validity_floor.md §1): the fitted law is not claimed below the temperature its source supports."""
        if t_k < self.t_valid_k:
            return 0.0
        return self.a_per_s * math.exp(-self.e_j_mol / (GAS_CONSTANT_J_MOLK * t_k))


@dataclass(frozen=True)
class Transition:
    """A phase move on one component (fire_model §2.3): a ``melt`` to its liquid or an ``evaporation`` to a species,
    at ``t_k``, absorbing ``latent_heat_j_kg`` per kilogram moved."""

    name: str
    kind: str
    reactant: str
    product: str
    t_k: float
    latent_heat_j_kg: float
    provenance: Provenance

    def __post_init__(self) -> None:
        what = f"transition {NAME.convert(self.name, 'a transition name')}"
        fields = {"kind": self.kind, "reactant": self.reactant, "product": self.product, "t_k": self.t_k}
        checked(
            self, TRANSITION, what, fields | {"latent_heat_j_kg": self.latent_heat_j_kg, "provenance": self.provenance}
        )
        if self.product == self.reactant:
            message = f"{what}: moves {shown(self.reactant)} to itself"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="product")


@dataclass(frozen=True)
class Cutoff:
    """The declared ambient cap T∞,max (°C) and the margin δ (K) every validity floor clears (fire_solid §4.2, O179)."""

    ambient_cap_c: float
    margin_k: float
    provenance: Provenance

    def __post_init__(self) -> None:
        fields = {"ambient_cap_c": self.ambient_cap_c, "margin_k": self.margin_k, "provenance": self.provenance}
        checked(self, CUTOFF, "chemistry cutoff", fields)

    @property
    def lowest_floor_k(self) -> float:
        """T∞,max + δ in kelvin: no validity floor may sit below it; the Hess solve's sensible heats start there, and
        ``fuel_catalogue.first_node_m`` sizes a recipe's first node there."""
        return self.ambient_cap_c + ZERO_C_K + self.margin_k


@dataclass(frozen=True)
class Chemistry:
    """The chemistry file's tables, judged together: each entry keyed by its own name, names once across components and
    species under Maxim's name rule, ids once per table and never a retired one, each reaction's reactant a component
    and each yield a component or a species, each transition's reactant a component and its product of its kind, each
    thermal property a constant or a RAMP of its quantity, each floor above the ambient cap plus its margin, and atoms
    and heats closing over every move (fire_model §9.1's per-file refusals that need no recipe)."""

    components: Mapping[str, Component]
    species: Mapping[str, Species]
    reactions: Mapping[str, Reaction]
    retired: Mapping[str, Mapping[str, int]] = _NONE_RETIRED
    # required, keyword-only: forgetting one is a TypeError, never a default cap or an empty table
    cutoff: Cutoff = field(kw_only=True)
    transitions: Mapping[str, Transition] = field(kw_only=True)
    ramps: Mapping[str, Ramp] = field(kw_only=True)

    def __post_init__(self) -> None:
        object.__setattr__(self, "components", MappingProxyType(dict(self.components)))
        object.__setattr__(self, "species", MappingProxyType(dict(self.species)))
        object.__setattr__(self, "reactions", MappingProxyType(dict(self.reactions)))
        object.__setattr__(self, "transitions", MappingProxyType(dict(self.transitions)))
        object.__setattr__(self, "ramps", MappingProxyType(dict(self.ramps)))
        object.__setattr__(self, "retired", RETIRED.read(self.retired, "chemistry retired"))
        if type(self.cutoff) is not Cutoff:  # exactly: a subclass could skip its checks (as imagination's primitives)
            message = f"chemistry cutoff must be a Cutoff, got {type(self.cutoff).__name__}"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="cutoff")
        for check in (self._keys_are_names, self._names_once, self._ids_once, self._references_resolve):
            check()
        for rule in (_transitions_resolve, _properties_resolve, _floors_clear, _balances_close):
            rule(self)

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> Chemistry:
        """The chemistry from a document ``CHEMISTRY`` has read."""
        tables: dict[str, type[Component | Species | Reaction | Transition | Ramp]] = {
            "components": Component,
            "species": Species,
            "reactions": Reaction,
            "transitions": Transition,
            "ramps": Ramp,
        }
        rows: dict[str, Mapping[str, Mapping[str, Any]]] = {t: doc[t] for t in tables}  # type: ignore[misc]
        built = {t: {n: make(name=n, **v) for n, v in rows[t].items()} for t, make in tables.items()}
        cutoff = Cutoff(**doc["cutoff"])  # type: ignore[arg-type]  # CHEMISTRY read it: a mapping of its fields
        return cls(**built, cutoff=cutoff, retired=doc["retired"])  # type: ignore[arg-type]

    def _keys_are_names(self) -> None:
        tables: tuple[Mapping[str, Component | Species | Reaction | Transition | Ramp], ...] = (
            self.components,
            self.species,
            self.reactions,
            self.transitions,
            self.ramps,
        )
        for table in tables:
            for key, entry in table.items():
                if key != entry.name:
                    message = f"chemistry: {shown(key)} holds the entry named {shown(entry.name)}"
                    raise Refused(message, code=RefusalCode.BAD_NAME, field="name")

    def _names_once(self) -> None:
        names_once((("component", list(self.components)), ("species", list(self.species))), "chemistry")
        names_once((("reaction", list(self.reactions)), ("transition", list(self.transitions))), "chemistry")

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
            for product in reaction.yields:
                if product not in self.components and product not in self.species:
                    raise dangling(f"reaction {name}", "yields", product, "component or species")

    def property_at(self, name: str, quantity: str, t_k: float) -> float:
        """A component's ``quantity`` (conductivity or specific_heat), or a species' specific heat, at ``t_k`` kelvin:
        its constant, or its RAMP there."""
        prop = self._entry(name).properties[quantity]
        return float(prop["value"]) if prop["kind"] == "constant" else self.ramps[prop["ramp"]].value(t_k)

    def sensible_j_kg(self, name: str, t0_k: float, t1_k: float) -> float:
        """∫ c dT from ``t0_k`` to ``t1_k`` for a component or a species: the heat a kilogram of it takes between the
        two, exactly for a constant or a RAMP (Kirchhoff's terms in the Hess solve)."""
        prop = self._entry(name).properties["specific_heat"]
        if prop["kind"] == "constant":
            return float(prop["value"]) * (t1_k - t0_k)
        return self.ramps[prop["ramp"]].integral(t0_k, t1_k)

    def _entry(self, name: str) -> Component | Species:
        return self.components[name] if name in self.components else self.species[name]


def _transitions_resolve(chem: Chemistry) -> None:
    """Each transition's reactant is a component, a melt's product a component and an evaporation's a species, and
    a component has at most one transition of each kind, so the temperature it moves at is one number."""
    seen: dict[tuple[str, str], str] = {}
    for name, t in sorted(chem.transitions.items()):
        if t.reactant not in chem.components:
            raise dangling(f"transition {name}", "reactant", t.reactant, "component")
        table, kind = (chem.components, "component") if t.kind == "melt" else (chem.species, "species")
        if t.product not in table:
            raise dangling(f"transition {name}", "product", t.product, kind)
        if (t.reactant, t.kind) in seen:
            message = f"transitions {shown(seen[t.reactant, t.kind])} and {shown(name)}: two {t.kind}s of {t.reactant}"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="reactant")
        seen[t.reactant, t.kind] = name


def _properties_resolve(chem: Chemistry) -> None:
    """A property given as a RAMP names a RAMP of that quantity: a conductivity never reads a specific heat's table.
    A component's and a species' alike."""
    entries: list[tuple[str, Component | Species]] = [(f"component {n}", c) for n, c in sorted(chem.components.items())]
    entries += [(f"species {n}", s) for n, s in sorted(chem.species.items())]
    for what, entry in entries:
        for quantity, prop in entry.properties.items():
            if prop["kind"] == "ramp":
                ramp = chem.ramps.get(prop["ramp"])
                if ramp is None or ramp.quantity != quantity:
                    raise dangling(what, quantity, prop["ramp"], f"{quantity} ramp")


def _floors_clear(chem: Chemistry) -> None:
    """Each validity floor at or above T∞,max + δ (O179 R1, O197): one at or below the ambient is never crossed, since a
    cooling surface only approaches it, so the reaction would run forever at its ambient rate."""
    lowest = chem.cutoff.lowest_floor_k
    for name, reaction in sorted(chem.reactions.items()):
        if reaction.t_valid_k < lowest:
            message = f"reaction {name}: t_valid_k {reaction.t_valid_k!r} is below cap plus margin, {lowest!r}"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="t_valid_k")


def _balances_close(chem: Chemistry) -> None:
    """fire_model §9.1's closure over every reaction and transition: atoms, then heats (``fuel_closure``), each heat at
    its own temperature (a reaction's ``heat_reference_k``, a transition's ``t_k``) with every name's sensible heat
    from T∞,max + δ (Kirchhoff), to within the heat that moves a kilogram of the least specific heat any component has
    at T∞,max + δ by ``SURFACE_T_HALF_DIGIT_K``."""
    moves = [
        Move(f"reaction {n}", r.reactant, r.yields, r.heat_of_reaction_j_kg, r.heat_reference_k)
        for n, r in sorted(chem.reactions.items())
    ]
    for name, t in sorted(chem.transitions.items()):
        moves.append(Move(f"transition {name}", t.reactant, {t.product: 1.0}, t.latent_heat_j_kg, t.t_k))
    tables: tuple[Mapping[str, Component | Species], ...] = (chem.components, chem.species)
    atoms_close({n: elemental(e.composition) for table in tables for n, e in table.items()}, moves)
    if chem.components:
        low = chem.cutoff.lowest_floor_k
        c_min = min(chem.property_at(n, "specific_heat", low) for n in sorted(chem.components))
        heats_close(moves, SURFACE_T_HALF_DIGIT_K * c_min, lambda n, t_k: chem.sensible_j_kg(n, low, t_k))
