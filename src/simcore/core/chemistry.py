"""Fire's material data as types: the chemistry file's components, species, reactions, transitions and RAMPs
(fire_solid §5.1).

A chemistry document is read by ``CHEMISTRY`` and built by ``Chemistry.from_document``, which holds the file's own
rules: ids and names once each (under Maxim's name rule) and never a retired one, every reaction's and transition's
reactant a component, every yield a component or a species, a melt's product a component and an evaporation's a
species, yields summing to 1, each thermal property a constant or a RAMP of its own quantity, each cutoff at least the
declared ambient cap plus its margin (fire_solid §4.2, O179), and fire_model §9.1's atom and heat closure over every
reaction and transition (``simcore.core.fuel_closure``, which also reads each composition).
The truncation bounds weigh a cut reaction by its component's mass fraction, a recipe's, so ``FuelCatalogue`` holds
them, as it holds the retention caps. The field vocabulary both fuel files share is ``simcore.core.fuel_fields``'s.
The core reads no files; ``simcore.adapters.loaders`` does.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any

from simcore.core.checks import shown
from simcore.core.converters import Choice
from simcore.core.fuel_closure import (
    COMPOSITION,
    SURFACE_T_HALF_DIGIT_K,
    Move,
    atoms_close,
    elemental,
    fractions_sum,
    heats_close,
)
from simcore.core.fuel_fields import (
    ID,
    MAX_ENTRIES,
    NAME,
    PROVENANCE,
    Amounts,
    checked,
    dangling,
    duplicate_ids,
    names_once,
    sums_to_one,
)
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Format, MapOf, Nested, Real, Schema, Tagged, item_count

GAS_CONSTANT_J_MOLK = 8.314462618  # the SI value (exact since 2019)
ZERO_C_K = 273.15
MAX_RAMP_POINTS = 64  # a budget before allocation (boundaries §5.4); FDS's published RAMPs hold a handful
_KELVIN = Real(lo=0.0, lo_open=True, hi=1e4)


@dataclass(frozen=True)
class RampPoints:
    """A RAMP's points, ``[[T_k, value], ...]``: 2 to ``max_points`` pairs, temperatures strictly rising within
    ``_KELVIN``, each value read by ``value``. Counted before any pair is read."""

    value: Real
    max_points: int = MAX_RAMP_POINTS

    def convert(self, value: object, what: str) -> tuple[tuple[float, float], ...]:
        if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
            raise Refused(f"{what} must be a list of points, got {shown(value)}", code=RefusalCode.BAD_SHAPE)
        if not 2 <= item_count(value) <= self.max_points:
            code = RefusalCode.OVER_BUDGET if item_count(value) > self.max_points else RefusalCode.BAD_SHAPE
            raise Refused(f"{what} must be a list of 2 to {self.max_points} points", code=code)
        points: list[tuple[float, float]] = []
        for i, pair in enumerate(value):
            if not isinstance(pair, Sequence) or isinstance(pair, (str, bytes)) or item_count(pair) != 2:
                raise Refused(f"{what}[{i}] must be [T_k, value], got {shown(pair)}", code=RefusalCode.BAD_SHAPE)
            t_k = _KELVIN.convert(pair[0], f"{what}[{i}] temperature")
            if points and t_k <= points[-1][0]:
                message = f"{what}[{i}]: temperatures must rise, got {t_k!r} after {points[-1][0]!r}"
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE)
            points.append((t_k, self.value.convert(pair[1], f"{what}[{i}] value")))
        return tuple(points)

    @property
    def bad(self) -> Bad:
        too_many = [[300.0 + i, 1.0] for i in range(self.max_points + 1)]
        shapes: Bad = (({}, RefusalCode.BAD_SHAPE), ([[300.0, 1.0]], RefusalCode.BAD_SHAPE))
        pairs: Bad = (([[1.0], [2.0]], RefusalCode.BAD_SHAPE), ([[400.0, 1.0], [300.0, 1.0]], RefusalCode.OUT_OF_RANGE))
        return (*shapes, *pairs, (too_many, RefusalCode.OVER_BUDGET))


# fire_solid §4.1: k(T) and c(T) are constants or RAMPs, FDS's piecewise-linear tables, held flat past their ends. The
# solid's matrix is strictly diagonally dominant for positive k and c, so every value is positive.
_QUANTITIES = {"conductivity": ("W/(m K)", 1e3), "specific_heat": ("J/(kg K)", 1e5)}
RAMP = Schema(
    (
        Field("quantity", Choice(tuple(_QUANTITIES))),
        Field("points", RampPoints(Real(lo=0.0, lo_open=True, hi=1e5)), units="K, quantity", provenance=PROVENANCE),
    )
)


def _property(quantity: str) -> Tagged:
    """A component's ``quantity``: a cited constant (``kind: constant``, the default) or a RAMP named by ``ramp``."""
    units, hi = _QUANTITIES[quantity]
    constant = Schema((Field("value", Real(lo=0.0, lo_open=True, hi=hi), units=units, provenance=PROVENANCE),))
    return Tagged("kind", "constant", {"constant": constant, "ramp": Schema((Field("ramp", NAME),))})


_FRACTION = Real(lo=0.0, lo_open=True, hi=1.0)
COMPONENT = Schema(
    (
        Field("id", ID),
        Field("density_kg_m3", Real(lo=0.05, hi=1e5), units="kg/m3", provenance=PROVENANCE),  # materials' bounds
        # fire_solid §4.1: what the solid reads of every component, the liquid a melt makes included
        Field("conductivity", _property("conductivity")),
        Field("specific_heat", _property("specific_heat")),
        Field("emissivity", Real(lo=0.0, lo_open=True, hi=1.0), units="1", provenance=PROVENANCE),
        # in-depth absorption (§4.1); a large coefficient recovers surface absorption, as pine's opaque sets use
        Field("absorption_coefficient_per_m", Real(lo=0.0, lo_open=True, hi=1e9), units="1/m", provenance=PROVENANCE),
        COMPOSITION,
    )
)
SPECIES = Schema((Field("id", ID), COMPOSITION))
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
# fire_model §2.3: a melt moves a component to its liquid (a component) at t_k, an evaporation moves it to a species;
# each absorbs its latent heat per kilogram moved, and a melt runs back the same way when the liquid cools (one entry).
TRANSITION_KINDS = ("evaporation", "melt")
TRANSITION = Schema(
    (
        Field("kind", Choice(TRANSITION_KINDS)),
        Field("reactant", NAME),
        Field("product", NAME),
        Field("t_k", _KELVIN, units="K", provenance=PROVENANCE),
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
            Field("transitions", MapOf(NAME, Nested(TRANSITION), MAX_ENTRIES)),
            Field("ramps", MapOf(NAME, Nested(RAMP), MAX_ENTRIES)),
            # ids no longer in use, by the name they had, never reused (as 5a's retired verbs); recipes have no file
            # once retired, so theirs are listed here too (owner, 2026-12-07)
            Field("retired", Nested(RETIRED), required=False, default=_NONE_RETIRED),
        ),
    ),
    refused={0: _V0_REFUSED},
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

    def __post_init__(self) -> None:
        what = f"species {NAME.convert(self.name, 'a species name')}"
        checked(self, SPECIES, what, {"id": self.id, "composition": self.composition})
        fractions_sum(self.composition, what)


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
        if self.reactant in self.yields:
            message = f"{what}: yields its own reactant {shown(self.reactant)}"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="yields")

    def rate_per_s(self, t_k: float) -> float:
        """k(T) = A e^(-E/(R T)) at ``t_k`` kelvin, and exactly 0 below the cutoff (fire_solid §4.2). At T_cut it is
        k(T_cut), the largest rate the cutoff ever zeroes, which the truncation bound reads."""
        if t_k < self.t_cut_k:
            return 0.0
        return self.a_per_s * math.exp(-self.e_j_mol / (GAS_CONSTANT_J_MOLK * t_k))


@dataclass(frozen=True)
class Ramp:
    """A property against temperature (fire_solid §4.1), FDS's RAMP: linear between its points, flat past its ends."""

    name: str
    quantity: str
    points: tuple[tuple[float, float], ...]
    provenance: Provenance

    def __post_init__(self) -> None:
        what = f"ramp {NAME.convert(self.name, 'a ramp name')}"
        checked(self, RAMP, what, {"quantity": self.quantity, "points": self.points, "provenance": self.provenance})

    def value(self, t_k: float) -> float:
        """The property at ``t_k`` kelvin."""
        points = self.points
        if t_k <= points[0][0]:
            return points[0][1]
        for i in range(1, len(points)):
            (t0, v0), (t1, v1) = points[i - 1], points[i]
            if t_k <= t1:
                return v0 + (v1 - v0) * (t_k - t0) / (t1 - t0)
        return points[-1][1]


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
    and each yield a component or a species, each transition's reactant a component and its product of its kind, each
    thermal property a constant or a RAMP of its quantity, each cutoff above the ambient cap plus its margin, and atoms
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
        for rule in (_transitions_resolve, _properties_resolve, _cuts_clear, _balances_close):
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

    def property_at(self, component: str, quantity: str, t_k: float) -> float:
        """``component``'s ``quantity`` (conductivity or specific_heat) at ``t_k`` kelvin: its constant, or its RAMP
        there."""
        prop = self.components[component].properties[quantity]
        return float(prop["value"]) if prop["kind"] == "constant" else self.ramps[prop["ramp"]].value(t_k)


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
    """A property given as a RAMP names a RAMP of that quantity: a conductivity never reads a specific heat's table."""
    for name, component in sorted(chem.components.items()):
        for quantity in _QUANTITIES:
            prop = component.properties[quantity]
            if prop["kind"] == "ramp":
                ramp = chem.ramps.get(prop["ramp"])
                if ramp is None or ramp.quantity != quantity:
                    raise dangling(f"component {name}", quantity, prop["ramp"], f"{quantity} ramp")


def _cuts_clear(chem: Chemistry) -> None:
    """Each cutoff at or above T∞,max + δ (O179 R1): one at or below the ambient never fires, since a cooling surface
    only approaches it, so the reaction it cuts would run forever at its ambient rate."""
    lowest = chem.cutoff.lowest_cut_k
    for name, reaction in sorted(chem.reactions.items()):
        if reaction.t_cut_k < lowest:
            message = f"reaction {name}: t_cut_k {reaction.t_cut_k!r} is below cap plus margin, {lowest!r}"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="t_cut_k")


def _balances_close(chem: Chemistry) -> None:
    """fire_model §9.1's closure over every reaction and transition: atoms, then heats (``fuel_closure``), the heats
    to within the heat that moves a kilogram of the least specific heat at T∞,max + δ by ``SURFACE_T_HALF_DIGIT_K``."""
    moves = [
        Move(f"reaction {n}", r.reactant, r.yields, r.heat_of_reaction_j_kg) for n, r in sorted(chem.reactions.items())
    ]
    for name, t in sorted(chem.transitions.items()):
        moves.append(Move(f"transition {name}", t.reactant, {t.product: 1.0}, t.latent_heat_j_kg))
    tables: tuple[Mapping[str, Component | Species], ...] = (chem.components, chem.species)
    atoms_close({n: elemental(e.composition) for table in tables for n, e in table.items()}, moves)
    if chem.components:
        low = chem.cutoff.lowest_cut_k
        c_min = min(chem.property_at(n, "specific_heat", low) for n in sorted(chem.components))
        heats_close(moves, SURFACE_T_HALF_DIGIT_K * c_min)
