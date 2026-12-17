"""The field vocabulary fire's data files share (fire_solid §5.1): the chemistry file and the recipe files both name
entries, number them with u16 ids, cite where a value came from, and write amounts that sum to 1.

Here are the converters for those fields (``Element``, ``Amounts``, ``Citation``), the provenance record, and the rules
both files' constructors apply (``checked``, ``sums_to_one``, ``names_once``, ``duplicate_ids``, ``dangling``). It sits
below ``simcore.core.chemistry`` and ``simcore.core.fuel_catalogue``, which judge their own files' tables; it holds no
table of its own.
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
_SYMBOLS = (
    "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr "
    "Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir "
    "Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl "
    "Mc Lv Ts Og"
)
ELEMENTS = tuple(_SYMBOLS.split())
# A formula's atoms become mass by these: CIAAW's abridged standard atomic weights, 2024 (ciaaw.org, "Abridged
# Standard Atomic Weights 2024", from "Atomic Weights 2021" with Gd, Lu and Zr revised in 2024; read 2026-12-16). The
# 34 elements with no standard atomic weight (Tc, Pm, Po to Ac, Np onwards) have none here, so no formula names them.
_WEIGHTS = (
    "H 1.0080 He 4.0026 Li 6.94 Be 9.0122 B 10.81 C 12.011 N 14.007 O 15.999 F 18.998 Ne 20.180 Na 22.990 Mg 24.305 "
    "Al 26.982 Si 28.085 P 30.974 S 32.06 Cl 35.45 Ar 39.95 K 39.098 Ca 40.078 Sc 44.956 Ti 47.867 V 50.942 "
    "Cr 51.996 Mn 54.938 Fe 55.845 Co 58.933 Ni 58.693 Cu 63.546 Zn 65.38 Ga 69.723 Ge 72.630 As 74.922 Se 78.971 "
    "Br 79.904 Kr 83.798 Rb 85.468 Sr 87.62 Y 88.906 Zr 91.222 Nb 92.906 Mo 95.95 Ru 101.07 Rh 102.91 Pd 106.42 "
    "Ag 107.87 Cd 112.41 In 114.82 Sn 118.71 Sb 121.76 Te 127.60 I 126.90 Xe 131.29 Cs 132.91 Ba 137.33 La 138.91 "
    "Ce 140.12 Pr 140.91 Nd 144.24 Sm 150.36 Eu 151.96 Gd 157.25 Tb 158.93 Dy 162.50 Ho 164.93 Er 167.26 Tm 168.93 "
    "Yb 173.05 Lu 174.97 Hf 178.49 Ta 180.95 W 183.84 Re 186.21 Os 190.23 Ir 192.22 Pt 195.08 Au 196.97 Hg 200.59 "
    "Tl 204.38 Pb 207.2 Bi 208.98 Th 232.04 Pa 231.04 U 238.03"
)
ATOMIC_WEIGHTS: Mapping[str, float] = MappingProxyType(
    {s: float(w) for s, w in zip(_WEIGHTS.split()[::2], _WEIGHTS.split()[1::2], strict=True)}
)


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
