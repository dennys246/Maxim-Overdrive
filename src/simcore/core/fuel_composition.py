"""What a fuel component or species is made of (fire_model §9.1, fire_solid §5.1): the chemistry file's
``composition`` field and its elemental mass fractions.

A composition is a formula over elements with a standard atomic weight (``ATOMIC_WEIGHTS``), elemental mass
fractions, or ``solved``, which ``simcore.core.fuel_closure``'s atom balance fixes from the one move that leaves it the
only unknown. This module holds the field and the conversion only; the checks over moves are ``fuel_closure``'s.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any

from simcore.core.fuel_fields import ELEMENTS, PROVENANCE, Amounts, Element, sums_to_one
from simcore.core.schema import Field, Real, Schema, Tagged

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
_FRACTION = Real(lo=0.0, lo_open=True, hi=1.0)
_COUNT = Real(lo=0.0, lo_open=True, hi=1e6)  # atoms per formula unit; a polymer's repeat unit may be fractional
# fire_model §9.1, fire_solid §5.1: every component and species has a composition, cited where it is given: a formula
# (``kind: formula``, the default) over elements with a standard atomic weight, elemental mass fractions summing to 1,
# or ``solved``, which the atom balance fixes from the one move that leaves it the only unknown (fuel_closure).
COMPOSITION = Field(
    "composition",
    Tagged(
        "kind",
        "formula",
        {
            "formula": Schema((Field("atoms", Amounts(Element(tuple(ATOMIC_WEIGHTS)), _COUNT, len(ATOMIC_WEIGHTS)),
                                     units="atoms", provenance=PROVENANCE),)),
            "mass_fractions": Schema((Field("fractions", Amounts(Element(), _FRACTION, len(ELEMENTS)), units="1",
                                            provenance=PROVENANCE),)),
            "solved": Schema(()),
        },
    ),
)  # fmt: skip


def fractions_sum(composition: Mapping[str, Any], what: str) -> None:
    """Mass fractions sum to 1 (fire_model §9.1); a formula's atoms and a solved composition need no sum."""
    if composition["kind"] == "mass_fractions":
        sums_to_one(composition["fractions"], what, "composition")


Composition = Mapping[str, float]


def elemental(composition: Mapping[str, Any]) -> Composition | None:
    """A ``composition`` field's elemental mass fractions: a formula's by ``ATOMIC_WEIGHTS``, mass fractions as given,
    and ``None`` when it is solved."""
    if composition["kind"] == "solved":
        return None
    if composition["kind"] == "mass_fractions":
        return MappingProxyType(dict(composition["fractions"]))
    masses = {e: n * ATOMIC_WEIGHTS[e] for e, n in sorted(composition["atoms"].items())}
    total = math.fsum(masses.values())
    return MappingProxyType({e: m / total for e, m in masses.items()})
