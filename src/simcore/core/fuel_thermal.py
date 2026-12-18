"""What fire's solid reads of a component's heat (fire_solid §4.1): conductivity and specific heat, each a cited
constant or a RAMP, FDS's piecewise-linear table of a quantity against temperature, held flat past its ends.

``thermal_property`` is the field a component writes for each quantity; ``RAMP`` and ``Ramp`` are the chemistry
file's RAMP table and its rows. Which RAMP a property names, and that it is of that quantity, is the chemistry's
cross-table rule (``simcore.core.chemistry``).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from simcore.core.checks import shown
from simcore.core.converters import Choice
from simcore.core.fuel_fields import KELVIN, NAME, PROVENANCE, checked
from simcore.core.materials import SPECIFIC_HEAT_J_KGK
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad, Field, Real, Schema, Tagged, item_count

Provenance = Mapping[str, object]

MAX_RAMP_POINTS = 64  # a budget before allocation (boundaries §5.4); FDS's published RAMPs hold a handful


@dataclass(frozen=True)
class RampPoints:
    """A RAMP's points, ``[[T_k, value], ...]``: 2 to ``max_points`` pairs, temperatures strictly rising within
    ``KELVIN``, each value read by ``value``. Counted before any pair is read."""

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
            t_k = KELVIN.convert(pair[0], f"{what}[{i}] temperature")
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
# Each quantity's units and its bounds, as a Real: a specific heat's floor is the material table's (100 J/(kg K)), so a
# value written in kJ, as FDS writes it, is refused rather than read a thousand times too small (Trust T3, Physics P9).
QUANTITIES = {
    "conductivity": ("W/(m K)", Real(lo=0.0, lo_open=True, hi=1e3)),
    "specific_heat": ("J/(kg K)", SPECIFIC_HEAT_J_KGK),
}
RAMP = Schema(
    (
        Field("quantity", Choice(tuple(QUANTITIES))),
        Field("points", RampPoints(Real(lo=0.0, lo_open=True, hi=1e5)), units="K, quantity", provenance=PROVENANCE),
    )
)


def thermal_property(quantity: str) -> Tagged:
    """A component's ``quantity``: a cited constant (``kind: constant``, the default) or a RAMP named by ``ramp``."""
    units, bounds = QUANTITIES[quantity]
    constant = Schema((Field("value", bounds, units=units, provenance=PROVENANCE),))
    return Tagged("kind", "constant", {"constant": constant, "ramp": Schema((Field("ramp", NAME),))})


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
        bounds = QUANTITIES[self.quantity][1]  # every point within its quantity's bounds, as a constant is (Trust T4)
        for i, (_, v) in enumerate(self.points):
            bounds.convert(v, f"{what} points[{i}] value")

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

    def integral(self, t0_k: float, t1_k: float) -> float:
        """∫ value dT from ``t0_k`` to ``t1_k`` kelvin, exactly for the piecewise-linear table held flat past its ends:
        for a specific heat, the sensible heat a kilogram takes between the two (fire_solid §5.1, Kirchhoff)."""
        return self._from_first(t1_k) - self._from_first(t0_k)

    def _from_first(self, t_k: float) -> float:
        """∫ value dT from the first point's temperature to ``t_k`` (negative below it), as a sum of trapezoids."""
        points = self.points
        if t_k <= points[0][0]:
            return points[0][1] * (t_k - points[0][0])
        parts: list[float] = []
        for i in range(1, len(points)):
            (t0, v0), (t1, v1) = points[i - 1], points[i]
            end = min(t_k, t1)
            parts.append((end - t0) * (v0 + (v0 + (v1 - v0) * (end - t0) / (t1 - t0))) / 2.0)
            if t_k <= t1:
                return math.fsum(parts)
        return math.fsum([*parts, points[-1][1] * (t_k - points[-1][0])])
