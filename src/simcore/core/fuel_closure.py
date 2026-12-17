"""fire_model §9.1's closure checks over the chemistry file's moves: every reaction and transition moves a kilogram of
its reactant into its products, so atoms and heat must both close over them.

A move is the reactant at coefficient -1 and each product at its yield (a transition's product at 1). **Atoms:** each
component and species has an elemental mass composition, given (a formula by ``ATOMIC_WEIGHTS``, or mass fractions)
or ``solved``. A move with exactly one solved name fixes it; the loader repeats that until nothing changes, then
refuses a move still holding two solved names, a solved name no move reaches, a solved composition with a negative
element, and a move whose elements don't close. **Heat:** each move's heat is the enthalpy its products gain per
kilogram of reactant, Σ y·h_p - h_r = ΔH (positive endothermic, FDS's sign; a latent heat is a melt's or an
evaporation's ΔH). Enthalpies h exist for those heats only if every cycle of moves (a combination that returns its
names to where they started) carries no net heat, which is the Hess cycle's closure; the solve is refused when it is
ill-conditioned past ``_conditioned``'s bound. The file declares no heats of formation, so the enthalpies are
fixed only up to what no move can tell apart, and no check reads them.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

import numpy as np

from simcore.core.checks import shown
from simcore.core.fuel_fields import ATOMIC_WEIGHTS, ELEMENTS, PROVENANCE, SUM_TOLERANCE, Amounts, Element, sums_to_one
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Real, Schema, Tagged

# A move's element closes within this per kilogram of reactant: each composition is exact only to the SUM_TOLERANCE
# its sum is held to, and a move weighs its compositions by 1 + Σ y = 2, while its yields' own sum slips by at most
# SUM_TOLERANCE times a fraction ≤ 1; formulas are converted exactly, to a float's rounding.
ATOM_TOLERANCE = 3 * SUM_TOLERANCE
# fire_solid §4.6 quotes FDS's surface-T spread to 0.1 K (348.0 to 351.1 °C at 25 kW/m², 300 s); half that digit is
# the smallest temperature the verification ladder resolves, 1/240 of its 12 K tolerance. §4.2's truncation bound and
# the Hess tolerance below are both this, as heat over the least specific heat a component has at T∞,max + δ.
SURFACE_T_HALF_DIGIT_K = 0.05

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


@dataclass(frozen=True)
class Move:
    """A reaction or a transition as the checks read it: what it is called in a refusal, its reactant, its products by
    yield, and its heat per kilogram of reactant."""

    name: str
    reactant: str
    products: Mapping[str, float]
    heat_j_kg: float

    @property
    def coefficients(self) -> Mapping[str, float]:
        return MappingProxyType({self.reactant: -1.0, **self.products})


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


def atoms_close(given: Mapping[str, Composition | None], moves: Sequence[Move]) -> Mapping[str, Composition]:
    """Every name's composition, the solved ones solved from ``moves``, once every move's atoms close, or a Refused
    (``atom_balance``)."""
    known: dict[str, Composition | None] = dict(given)
    progress = True
    while progress:
        progress = False
        for move in moves:
            unknown = [n for n in move.coefficients if known[n] is None]
            if len(unknown) == 1:
                known[unknown[0]] = _solved(move, unknown[0], known)
                progress = True
    for move in moves:
        if unknown := sorted(n for n in move.coefficients if known[n] is None):
            message = f"{move.name}: {' and '.join(unknown)} are both solved, and one move solves one composition"
            raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")
    if left := sorted(n for n, c in known.items() if c is None):
        message = f"{shown(left[0])}'s composition is solved, but no reaction or transition solves it"
        raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")
    for move in moves:
        _closes(move, known)
    return MappingProxyType({n: c for n, c in known.items() if c is not None})


def _solved(move: Move, name: str, known: Mapping[str, Composition | None]) -> Composition:
    """``name``'s composition from ``move``, every other name of which is known: refused if an element comes out
    negative past what ``ATOM_TOLERANCE`` allows it."""
    coefficients = move.coefficients
    others = {n: c for n, c in sorted(coefficients.items()) if n != name}
    elements = sorted({e for n in others for e in known[n] or {}})
    out = {}
    for element in elements:
        rest = math.fsum(c * (known[n] or {}).get(element, 0.0) for n, c in others.items())
        out[element] = -rest / coefficients[name]
        if out[element] < -ATOM_TOLERANCE / abs(coefficients[name]):
            message = f"{move.name}: solving {shown(name)} leaves it {out[element]:g} of {element}"
            raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")
    return MappingProxyType(out)


def _closes(move: Move, known: Mapping[str, Composition | None]) -> None:
    coefficients = sorted(move.coefficients.items())
    for element in sorted({e for n, _ in coefficients for e in known[n] or {}}):
        residual = math.fsum(c * (known[n] or {}).get(element, 0.0) for n, c in coefficients)
        if abs(residual) > ATOM_TOLERANCE:
            message = f"{move.name}: {element} doesn't close, {residual:g} per kg of {move.reactant}"
            raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")


def heats_close(moves: Sequence[Move], tolerance_j_kg: float) -> None:
    """Enthalpies exist that give every move its heat within ``tolerance_j_kg`` per kilogram, and the solve that finds
    them is conditioned within ``_conditioned``'s bound, or a Refused (``heat_balance``)."""
    if not moves:
        return
    names = sorted({n for m in moves for n in m.coefficients})
    a = np.array([[m.coefficients.get(n, 0.0) for n in names] for m in moves], dtype=np.float64)
    b = np.array([m.heat_j_kg for m in moves], dtype=np.float64)
    try:
        u, s, vt = np.linalg.svd(a, full_matrices=False)
    except np.linalg.LinAlgError as error:  # LAPACK's SVD did not converge: refused, as every closure failure is
        raise Refused(f"chemistry heats: the Hess solve failed, {error}", code=RefusalCode.HEAT_BALANCE) from error
    keep = s > s[0] * SUM_TOLERANCE
    _conditioned(float(s[0] / s[keep][-1]), float(np.max(np.abs(b))), tolerance_j_kg)
    h = vt[keep].T @ ((u[:, keep].T @ b) / s[keep])
    residual = b - a @ h
    if off := [m.name for m, r in zip(moves, residual, strict=True) if abs(r) > tolerance_j_kg]:
        worst = float(np.max(np.abs(residual)))
        message = f"{', '.join(off)}: a cycle of moves carries net heat, {worst:g} J/kg past what closes"
        raise Refused(message, code=RefusalCode.HEAT_BALANCE, field="heat_of_reaction_j_kg")


def _conditioned(kappa: float, largest_heat: float, tolerance_j_kg: float) -> None:
    """The conditioning bound: a yield may be off by ``SUM_TOLERANCE``, and a solve whose condition number is κ can
    move a heat by κ times that relative error of the largest heat; past ``tolerance_j_kg`` the check can't tell a
    cycle that closes from one that doesn't."""
    if kappa * SUM_TOLERANCE * largest_heat > tolerance_j_kg:
        message = (
            f"chemistry heats: the Hess solve's condition number {kappa:.3g} is past {tolerance_j_kg:g} J/kg's bound"
        )
        raise Refused(message, code=RefusalCode.HEAT_BALANCE, field="yields")
