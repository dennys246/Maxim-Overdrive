"""fire_model §9.1's closure checks over the chemistry file's moves: every reaction and transition moves a kilogram of
its reactant into its products, so atoms and heat must both close over them.

A move is the reactant at coefficient -1 and each product at its yield (a transition's product at 1). **Atoms:** each
component and species has an elemental mass composition (``simcore.core.fuel_composition``), given or ``solved``. A
move with exactly one solved name fixes it; the loader repeats that until nothing changes, then refuses a move still
holding two solved names, a solved name no move reaches, a solved composition with a negative element, and a move
whose elements don't close. **Heat:** each move's heat is the enthalpy its products gain per
kilogram of reactant at the temperature T the heat is given at (a reaction's ``heat_reference_k``, a transition's
``t_k``): Σ y·h_p(T) - h_r(T) = ΔH (positive endothermic, FDS's sign), with h_i(T) = h_i + ∫c_i dT from one reference
temperature, Kirchhoff's law (FDS's Technical Reference Guide, eqs. P.3 and P.4). The sensible terms are known, so
the solve is for one constant h_i per name: those exist only if every cycle of moves (a combination that returns its
names to where they started) carries no net heat, the Hess cycle's closure; it is refused when a cycle is
ill-conditioned past ``_conditioned``'s bound. The file declares no heats of formation, so the h_i are fixed only up
to what no move can tell apart, and no check reads them.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from functools import cached_property
from types import MappingProxyType

import numpy as np

from simcore.core.checks import shown
from simcore.core.fuel_composition import Composition
from simcore.core.fuel_fields import AUTHORED_RELATIVE_ERROR, SUM_TOLERANCE
from simcore.core.refusals import RefusalCode, Refused

# A move's element closes within this per kilogram of reactant: each composition is exact only to the SUM_TOLERANCE
# its sum is held to, and a move weighs its compositions by 1 + Σ y = 2, while its yields' own sum slips by at most
# SUM_TOLERANCE times a fraction ≤ 1; formulas are converted exactly, to a float's rounding.
ATOM_TOLERANCE = 3 * SUM_TOLERANCE


@dataclass(frozen=True)
class Move:
    """A reaction or a transition as the checks read it: what it is called in a refusal, its reactant, its products by
    yield, its heat per kilogram of reactant, and the temperature that heat is given at."""

    name: str
    reactant: str
    products: Mapping[str, float]
    heat_j_kg: float
    t_k: float

    @cached_property
    def coefficients(self) -> Mapping[str, float]:
        """The reactant at -1 and each product at its yield, built once (the solves read it per move per pass)."""
        return MappingProxyType({self.reactant: -1.0, **self.products})


def atoms_close(given: Mapping[str, Composition | None], moves: Sequence[Move]) -> Mapping[str, Composition]:
    """Every name's composition, the solved ones solved from ``moves`` (``_solve_all``), once every move's atoms
    close, or a Refused (``atom_balance``)."""
    known = _solve_all(given, moves)
    for move in moves:
        if unknown := sorted(n for n in move.coefficients if known[n] is None):
            message = f"{move.name}: {', '.join(unknown)} are all solved, and one move solves one composition"
            raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")
    if left := sorted(n for n, c in known.items() if c is None):
        message = f"{shown(left[0])}'s composition is solved, but no reaction or transition solves it"
        raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")
    for move in moves:
        _closes(move, known)
    return MappingProxyType({n: c for n, c in known.items() if c is not None})


def _solve_all(given: Mapping[str, Composition | None], moves: Sequence[Move]) -> dict[str, Composition | None]:
    """Solve, in waves, each solved name from the move that leaves it the only unknown and knows it best: its error
    bound (``_error``) is the move's ``ATOM_TOLERANCE`` plus every solved name it reads, weighted, over the name's
    coefficient, so error carried down a chain of solves is counted (Trust DT1). A solve coarser than an authored
    composition's precision (``AUTHORED_RELATIVE_ERROR``) waits, since a later move may know the name better; when no
    solve is that precise and one is still possible, the best is refused (Physics DP1: names never decide which)."""
    known: dict[str, Composition | None] = dict(given)
    error = {n: 0.0 for n, c in given.items() if c is not None}  # a given composition's error is in ATOM_TOLERANCE
    while True:
        best: dict[str, tuple[float, Move]] = {}
        for move in moves:
            if len(unknown := [n for n in move.coefficients if known[n] is None]) == 1:
                bound = _error(move, unknown[0], error)
                if unknown[0] not in best or bound < best[unknown[0]][0]:
                    best[unknown[0]] = (bound, move)
        precise = {n: b for n, b in best.items() if b[0] <= AUTHORED_RELATIVE_ERROR}
        if not precise:
            if best:  # a solve is possible but none is precise enough: refuse the best of them
                name, (bound, move) = min(best.items(), key=lambda item: (item[1][0], item[0]))
                message = f"{move.name}: {shown(name)}'s yield {move.coefficients[name]:g} solves it only to {bound:g}"
                raise Refused(message, code=RefusalCode.ATOM_BALANCE, field="composition")
            return known
        for name, (bound, move) in sorted(precise.items()):
            known[name], error[name] = _solved(move, name, known, bound), bound


def _error(move: Move, name: str, error: Mapping[str, float]) -> float:
    """How well ``move`` knows ``name``'s mass fractions: (``ATOM_TOLERANCE`` + Σ |c|·error of each other name) over
    ``name``'s |coefficient|."""
    carried = math.fsum(abs(c) * error[n] for n, c in sorted(move.coefficients.items()) if n != name)
    return (ATOM_TOLERANCE + carried) / abs(move.coefficients[name])


def _solved(move: Move, name: str, known: Mapping[str, Composition | None], bound: float) -> Composition:
    """``name``'s composition from ``move``, every other name of which is known, to within ``bound``: refused when an
    element comes out negative past it (Trust T1, Executor E1)."""
    coefficients = move.coefficients
    others = {n: c for n, c in sorted(coefficients.items()) if n != name}
    elements = sorted({e for n in others for e in known[n] or {}})
    out = {}
    for element in elements:
        rest = math.fsum(c * (known[n] or {}).get(element, 0.0) for n, c in others.items())
        out[element] = -rest / coefficients[name]
        if out[element] < -bound:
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


Sensible = Callable[[str, float], float]


def heats_close(moves: Sequence[Move], tolerance_j_kg: float, sensible: Sensible) -> None:
    """Enthalpies exist that give every move its heat within ``tolerance_j_kg`` per kilogram, each at its move's
    temperature, with ``sensible(name, t_k)`` a kilogram of ``name``'s ∫c dT from the reference temperature to
    ``t_k``; and the solve that finds them is conditioned within ``_conditioned``'s bound; or a Refused
    (``heat_balance``)."""
    if not moves:
        return
    names = sorted({n for m in moves for n in m.coefficients})
    a = np.array([[m.coefficients.get(n, 0.0) for n in names] for m in moves], dtype=np.float64)
    b = np.array([m.heat_j_kg - _carried(m, sensible) for m in moves], dtype=np.float64)
    try:
        u, s, vt = np.linalg.svd(a, full_matrices=False)
    except np.linalg.LinAlgError as error:  # LAPACK's SVD did not converge: refused, as every closure failure is
        raise Refused(f"chemistry heats: the Hess solve failed, {error}", code=RefusalCode.HEAT_BALANCE) from error
    keep = s > s[0] * SUM_TOLERANCE
    if int(np.sum(keep)) < len(moves):  # a cycle: only then can a residual exist, and move with the yields (P4)
        _conditioned(float(s[0] / s[keep][-1]), float(np.linalg.norm(b)), tolerance_j_kg)
    h = vt[keep].T @ ((u[:, keep].T @ b) / s[keep])
    residual = b - a @ h
    if off := [m.name for m, r in zip(moves, residual, strict=True) if abs(r) > tolerance_j_kg]:
        worst = float(np.max(np.abs(residual)))
        message = f"{', '.join(off)}: a cycle of moves carries net heat, {worst:g} J/kg past what closes"
        raise Refused(message, code=RefusalCode.HEAT_BALANCE, field="heat_of_reaction_j_kg")


def _carried(move: Move, sensible: Sensible) -> float:
    """The part of ``move``'s heat its names' sensible heats carry, Σ y·∫c_p - ∫c_r to its temperature, in key
    order."""
    return math.fsum(c * sensible(n, move.t_k) for n, c in sorted(move.coefficients.items()))


def _conditioned(kappa: float, heats_norm: float, tolerance_j_kg: float) -> None:
    """The conditioning bound, for a set of moves with a cycle: a yield may be off by ``SUM_TOLERANCE``, and a
    least-squares residual whose matrix has condition number κ moves by up to κ times that relative error of the
    heats' 2-norm; past ``tolerance_j_kg`` the check can't tell a cycle that closes from one that doesn't."""
    if kappa * SUM_TOLERANCE * heats_norm > tolerance_j_kg:
        message = (
            f"chemistry heats: the Hess solve's condition number {kappa:.3g} is past {tolerance_j_kg:g} J/kg's bound"
        )
        raise Refused(message, code=RefusalCode.HEAT_BALANCE, field="yields")
