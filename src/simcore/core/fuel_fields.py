"""The field vocabulary fire's data files share (fire_solid §5.1): the chemistry file and the recipe files both name
entries, number them with u16 ids, cite where a value came from, and write amounts that sum to 1.

Here are the converters for those fields (``Element``, ``Amounts``, ``Citation``), the provenance record, and the rules
both files' constructors apply (``checked``, ``sums_to_one``, ``names_once``, ``duplicate_ids``, ``dangling``), and the
tolerances more than one fuel module reads (``SUM_TOLERANCE``, ``SURFACE_T_HALF_DIGIT_K``, ``AUTHORED_RELATIVE_ERROR``,
``KELVIN``), so none imports another's checks for a constant. ``Element`` is here because ``Amounts`` keys by it; only
compositions (``simcore.core.fuel_composition``) use it. It sits below ``simcore.core.chemistry`` and
``simcore.core.fuel_catalogue``, which judge their own files' tables; it holds no table of its own.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.checks import entity_key, shown
from simcore.core.converters import Choice
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Real, Schema, Text, Whole, item_count

# fire_model §9.1: yields and fractions sum to 1 within this, by math.fsum in key-sorted order, so the sum is one number
# whatever order the file wrote them in.
SUM_TOLERANCE = 1e-12
ID = Whole(0, 2**16 - 1)  # components, species and recipes are u16 ids (fire_solid §1.1's recipe_id)
NAME = Text()
# Budgets before allocation (boundaries §5.4), each a product bound: a table of MAX_ENTRIES rows, each holding at most
# MAX_PARTS names, converts at most 8,192 names per table. The PMMA and pine sets need a handful of each.
MAX_ENTRIES = 256
MAX_PARTS = 32
# fire_solid §4.6 quotes FDS's surface-T spread to 0.1 K (348.0 to 351.1 °C at 25 kW/m², 300 s); half that digit is
# the smallest temperature the verification ladder resolves, 1/240 of its 12 K tolerance. §4.2's truncation bound and
# the Hess tolerance are both this, as heat over a least specific heat.
SURFACE_T_HALF_DIGIT_K = 0.05
# An authored value carries six significant figures: at worst a leading 1, so each is within this, relative, of what
# its author meant (half a unit in the sixth figure of 1.00000; fire data delta, Physics D1).
AUTHORED_RELATIVE_ERROR = 5e-6
KELVIN = Real(lo=0.0, lo_open=True, hi=1e4)  # a temperature in kelvin: a RAMP's, a transition's
_SYMBOLS = (
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr "
    "Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir "
    "Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl "
    "Mc Lv Ts Og"
)
ELEMENTS = tuple(_SYMBOLS.split())


@dataclass(frozen=True)
class Element:
    """A chemical element's symbol, as the periodic table writes it, among ``symbols``."""

    symbols: tuple[str, ...] = ELEMENTS

    def convert(self, value: object, what: str) -> str:
        if type(value) is not str or value not in self.symbols:
            raise Refused(f"{what} must be an element's symbol, got {shown(value)}", code=RefusalCode.UNKNOWN_KIND)
        return value

    @property
    def bad(self) -> Bad:
        outside = tuple((s, RefusalCode.UNKNOWN_KIND) for s in ELEMENTS if s not in self.symbols)[:1]
        return (
            ("Xx", RefusalCode.UNKNOWN_KIND),
            ("c", RefusalCode.UNKNOWN_KIND),
            (7, RefusalCode.UNKNOWN_KIND),
            *outside,
        )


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


def checked(value: object, schema: Schema, what: str, fields: Mapping[str, object]) -> None:
    """A validating constructor's one step: ``fields`` (each of ``schema``'s fields of ``value``, a frozen dataclass,
    named explicitly by its caller) converted by the schema's rule and set back, so a hand-built value meets the file's
    rules."""
    for name, converted in schema.check(fields, what).items():
        object.__setattr__(value, name, converted)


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
