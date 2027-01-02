"""Whether two axis-aligned solids overlap by more than a tolerance, exactly, in whole micrometres (fire_solid §1.3;
`subcell_solids.md` §4.2; O267).

A solid here is a box (a slab, a scene box) or a cylinder along x, y or z (a rod, a scene cylinder, which is a rod
along z). Two solids overlap by more than ``tol_um`` when each, shrunk by half of it (a box's faces moved in, a
cylinder's radius and ends), still shares an interior point with the other. Between two boxes that is §4.2's rule,
an intersection longer than the tolerance on every axis; between parallel cylinders it is their centres closer than
the radii's sum less the tolerance. Containment is overlap for a solid thicker than the tolerance; the fuel
catalogue admits no thinner one (fire_solid §1.3). Every comparison is between integers (squares of µm
differences), so the answer is the same on every machine: no square root, no float.

Pure arithmetic over integers: no grid, no table.
"""

from __future__ import annotations

from dataclasses import dataclass

Interval = tuple[int, int]  # [lo, hi] in µm, lo < hi


@dataclass(frozen=True)
class Box:
    """An axis-aligned box: one interval per axis, in µm."""

    spans: tuple[Interval, Interval, Interval]


@dataclass(frozen=True)
class Cylinder:
    """A cylinder along ``axis`` (0, 1 or 2): its ``span`` along that axis, and its centre's two other coordinates in
    axis order (for z: x then y), with ``radius``, all in µm."""

    axis: int
    span: Interval
    centre: tuple[int, int]
    radius: int


Solid = Box | Cylinder


def _others(axis: int) -> tuple[int, int]:
    return tuple(i for i in range(3) if i != axis)  # type: ignore[return-value]  # always two


def _shrunk(s: Solid, half: int) -> Solid | None:
    """``s`` with each face moved in by ``half`` µm, or None when nothing is left of it."""
    if isinstance(s, Box):
        spans = tuple((lo + half, hi - half) for lo, hi in s.spans)
        return Box(spans) if all(lo < hi for lo, hi in spans) else None  # type: ignore[arg-type]  # three spans
    span, radius = (s.span[0] + half, s.span[1] - half), s.radius - half
    return Cylinder(s.axis, span, s.centre, radius) if span[0] < span[1] and radius > 0 else None


def _gap(lo: int, hi: int, x: int) -> int:
    """How far ``x`` lies outside the open interval ``(lo, hi)``, 0 inside it."""
    return lo - x if x <= lo else x - hi if x >= hi else 0


def _apart(a: Interval, b: Interval) -> bool:
    """Whether two open intervals share no point."""
    return a[1] <= b[0] or b[1] <= a[0]


def _box_box(a: Box, b: Box) -> bool:
    return not any(_apart(p, q) for p, q in zip(a.spans, b.spans, strict=True))


def _box_cylinder(b: Box, c: Cylinder) -> bool:
    """The disc against the box's rectangle across the axis (§4.2), and the spans along it: two open sets share a point
    exactly when the disc's centre is closer than its radius to the closed rectangle."""
    if _apart(b.spans[c.axis], c.span):
        return False
    g0, g1 = (_gap(*b.spans[i], x) for i, x in zip(_others(c.axis), c.centre, strict=True))
    return g0 * g0 + g1 * g1 < c.radius * c.radius


def _parallel(a: Cylinder, b: Cylinder) -> bool:
    if _apart(a.span, b.span):
        return False
    d0, d1 = a.centre[0] - b.centre[0], a.centre[1] - b.centre[1]
    r = a.radius + b.radius
    return d0 * d0 + d1 * d1 < r * r


def _crossed(a: Cylinder, b: Cylinder) -> bool:
    """Cylinders on different axes. A point of both picks its coordinate along each axis independently, so the best
    choice puts a's centre line as near b's span along b's axis as it can (gap ``ga``), and b's likewise (``gb``).
    What is left is the third axis ``s``: a point of both exists exactly when some ``s`` is within √(ra² - ga²) of a's
    centre and within √(rb² - gb²) of b's, compared through squares only (``_within_sum``)."""
    s = 3 - a.axis - b.axis
    a_at = dict(zip(_others(a.axis), a.centre, strict=True))
    b_at = dict(zip(_others(b.axis), b.centre, strict=True))
    ga = _gap(*b.span, a_at[b.axis])  # a's centre line against b's extent along b's own axis
    gb = _gap(*a.span, b_at[a.axis])
    a2, b2 = a.radius * a.radius - ga * ga, b.radius * b.radius - gb * gb
    if a2 <= 0 or b2 <= 0:
        return False
    return _within_sum(a_at[s] - b_at[s], a2, b2)


def _within_sum(d: int, a2: int, b2: int) -> bool:
    """Whether ``|d| < √a2 + √b2`` for positive ``a2``, ``b2``, in integers: d² - a2 - b2 < 2√(a2·b2)."""
    lhs = d * d - a2 - b2
    return lhs < 0 or lhs * lhs < 4 * a2 * b2


def overlaps(a: Solid, b: Solid, *, tol_um: int) -> bool:
    """Whether ``a`` and ``b`` overlap by more than ``tol_um`` (an even number of µm, halved exactly)."""
    if tol_um < 0 or tol_um % 2:
        raise ValueError(f"the tolerance must be a non-negative even number of µm, got {tol_um!r}")
    sa, sb = _shrunk(a, tol_um // 2), _shrunk(b, tol_um // 2)
    if sa is None or sb is None:
        return False
    if isinstance(sa, Box) and isinstance(sb, Box):
        return _box_box(sa, sb)
    if isinstance(sa, Box) or isinstance(sb, Box):
        box, cyl = (sa, sb) if isinstance(sa, Box) else (sb, sa)
        return _box_cylinder(box, cyl)  # type: ignore[arg-type]  # the other is the cylinder
    assert isinstance(sa, Cylinder)
    assert isinstance(sb, Cylinder)
    return _parallel(sa, sb) if sa.axis == sb.axis else _crossed(sa, sb)
