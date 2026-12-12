"""Distances the view prints (brief §5, item 2): the gap between two primitives that don't touch, and how deep two
overlapping ones overlap, in micrometres. Display only: whether two primitives touch or overlap is decided by stage
1b's ``solids`` (step 5's contact rule), never here.

Each primitive is an upright prism (a box, or an upright cylinder): a footprint times a z range. So the gap between
two is exact as the hypotenuse of the footprints' distance and the z ranges' gap, and an overlap's depth is the
smaller of the z overlap and the footprints' penetration depth (the least horizontal move that separates them). For
one primitive inside another that depth is a lower bound, which is enough to show it.
"""

from __future__ import annotations

import math

from geometry import Shape  # stage 1's, read-only
from specgen1b.solids import Disc, Rect


def footprint(s: Shape) -> Rect | Disc:
    if s.box is not None:
        (x0, y0, _), (x1, y1, _) = s.box
        return Rect(x0, y0, x1, y1)
    assert s.cyl is not None
    return Disc(s.cyl[0], s.cyl[1], s.cyl[2])


def bounds(s: Shape) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
    """The axis-aligned bounds, in micrometres."""
    if s.box is not None:
        return s.box
    assert s.cyl is not None
    cx, cy, r, z0, z1 = s.cyl
    return (cx - r, cy - r, z0), (cx + r, cy + r, z1)


def _rect_disc_centre_distance(r: Rect, d: Disc) -> float:
    ex = max(r.x0 - d.cx, 0, d.cx - r.x1)
    ey = max(r.y0 - d.cy, 0, d.cy - r.y1)
    return math.hypot(ex, ey)


def _flat_gap(a: Rect | Disc, b: Rect | Disc) -> float:
    """The footprints' distance, 0 when they meet."""
    if isinstance(a, Rect) and isinstance(b, Rect):
        return math.hypot(max(0, b.x0 - a.x1, a.x0 - b.x1), max(0, b.y0 - a.y1, a.y0 - b.y1))
    if isinstance(a, Disc) and isinstance(b, Disc):
        return max(0.0, math.hypot(a.cx - b.cx, a.cy - b.cy) - a.r - b.r)
    rect, disc = (a, b) if isinstance(a, Rect) else (b, a)
    assert isinstance(rect, Rect)
    assert isinstance(disc, Disc)
    return max(0.0, _rect_disc_centre_distance(rect, disc) - disc.r)


def _z_overlap(a: Shape, b: Shape) -> int:
    return min(a.z[1], b.z[1]) - max(a.z[0], b.z[0])


def gap_um(a: Shape, b: Shape) -> float:
    return math.hypot(_flat_gap(footprint(a), footprint(b)), max(0, -_z_overlap(a, b)))


def _flat_depth(a: Rect | Disc, b: Rect | Disc) -> float:
    if isinstance(a, Rect) and isinstance(b, Rect):
        return min(min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0))
    if isinstance(a, Disc) and isinstance(b, Disc):
        return a.r + b.r - math.hypot(a.cx - b.cx, a.cy - b.cy)
    rect, disc = (a, b) if isinstance(a, Rect) else (b, a)
    assert isinstance(rect, Rect)
    assert isinstance(disc, Disc)
    inside = rect.x0 <= disc.cx <= rect.x1 and rect.y0 <= disc.cy <= rect.y1
    if inside:
        return disc.r + min(disc.cx - rect.x0, rect.x1 - disc.cx, disc.cy - rect.y0, rect.y1 - disc.cy)
    return disc.r - _rect_disc_centre_distance(rect, disc)


def depth_um(a: Shape, b: Shape) -> float:
    """How deep two overlapping primitives overlap (callers ask only of a pair ``solids.overlaps`` holds)."""
    return min(float(_z_overlap(a, b)), _flat_depth(footprint(a), footprint(b)))


def cm(um: float) -> str:
    """Centimetres to one decimal, a whole number without its ".0"."""
    text = f"{um / 10_000:.1f}"
    return text[:-2] if text.endswith(".0") else text
