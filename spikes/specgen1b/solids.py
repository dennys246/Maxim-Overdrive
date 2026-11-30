"""Overlap, contact and the base between one spec's parts, in whole micrometres (subcell_solids.md §2.1, §4.1, §4.2,
§8.4 at the commit ``instrument.yaml`` names). Throwaway spike code: step 5's laws, which the plan check reuses.

Here a part is one primitive, as in the world's spec v1 (§11.2), so every index is a primitive index. Each primitive
is stage 1's ``geometry.Shape``: a box's integer bounds, or an upright cylinder's centre, radius and z range, each
quantized once from metres (§2.1). Every decision below is an integer comparison; no square root is ever taken.

How the cited laws are read for these shapes (the build checklist's mechanism, for review to judge):
- **Overlap** (§4.2): two upright prisms overlap beyond the tolerance when their z ranges overlap by more than it and
  their footprints' penetration depth (the least horizontal move that separates them) exceeds it; or one contains
  the other. For two upright prisms the 3D penetration depth is the smaller of those two, so this is §4.2's exact
  "overlap beyond the tolerance", per pair of kinds: box-box by axis intersections, box-cylinder by the disc's
  distance to the rectangle, cylinder-cylinder by centre distance squared.
- **Contact** (§4.1): separation within the tolerance, and overlap beyond it along each axis of the touching face.
  - Stacked (a horizontal face): the z gap is within the tolerance either way, and the footprints overlap by more
    than the tolerance, measured as their penetration depth (for two boxes, both axes' overlap: §4.1's words).
  - Side by side (a vertical face): the z ranges overlap by more than the tolerance; the footprints are within the
    tolerance of each other; and the patch along the face exceeds it. For two boxes the patch is the other horizontal
    axis's overlap. For a box and a cylinder it is the stretch of the box's face lying within the tolerance of the
    cylinder. For two cylinders it is each one's arc lying within the tolerance of the other.
  - Contact deeper than the tolerance is overlap (§4.2), never contact.
- **Joined:** in contact or overlapping. Connectivity (§8.4's "contact path") follows joined pairs: two overlapping
  parts are joined for ``parts_disconnected``, and ``parts_overlap`` reports their overlap.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from geometry import Shape  # stage 1's integer-micrometre primitive, read-only


@dataclass(frozen=True)
class Rect:
    x0: int
    y0: int
    x1: int
    y1: int


@dataclass(frozen=True)
class Disc:
    cx: int
    cy: int
    r: int


Footprint = Rect | Disc


def _footprint(s: Shape) -> Footprint:
    if s.box is not None:
        (x0, y0, _), (x1, y1, _) = s.box
        return Rect(x0, y0, x1, y1)
    assert s.cyl is not None
    return Disc(s.cyl[0], s.cyl[1], s.cyl[2])


def _z_overlap(a: Shape, b: Shape) -> int:
    """Positive: how far the z ranges overlap; negative: the gap between them."""
    return min(a.z[1], b.z[1]) - max(a.z[0], b.z[0])


def _rect_overlaps(a: Rect, b: Rect) -> tuple[int, int]:
    return min(a.x1, b.x1) - max(a.x0, b.x0), min(a.y1, b.y1) - max(a.y0, b.y0)


def _centre_sq(a: Disc, b: Disc) -> int:
    return (a.cx - b.cx) ** 2 + (a.cy - b.cy) ** 2


def _rect_disc_distance_sq(r: Rect, d: Disc) -> int | None:
    """Squared distance from the disc's centre to the rectangle, or None when the centre lies in it."""
    ex = max(r.x0 - d.cx, 0, d.cx - r.x1)
    ey = max(r.y0 - d.cy, 0, d.cy - r.y1)
    return None if ex == 0 and ey == 0 else ex * ex + ey * ey


def _ordered(a: Footprint, b: Footprint) -> tuple[Rect, Disc]:
    """A rectangle and a disc, in that order."""
    if isinstance(a, Rect) and isinstance(b, Disc):
        return a, b
    assert isinstance(b, Rect)
    assert isinstance(a, Disc)
    return b, a


def _pen_above(a: Footprint, b: Footprint, k: int) -> bool:
    """Whether the footprints' penetration depth exceeds ``k`` (``k`` >= 0)."""
    if isinstance(a, Rect) and isinstance(b, Rect):
        ox, oy = _rect_overlaps(a, b)
        return ox > k and oy > k
    if isinstance(a, Disc) and isinstance(b, Disc):
        s = a.r + b.r - k
        return s > 0 and _centre_sq(a, b) < s * s
    rect, disc = _ordered(a, b)
    dist_sq = _rect_disc_distance_sq(rect, disc)
    if dist_sq is None:  # centre inside: the depth is the radius plus the centre's distance to the nearest edge
        depth = disc.r + min(disc.cx - rect.x0, rect.x1 - disc.cx, disc.cy - rect.y0, rect.y1 - disc.cy)
        return depth > k
    s = disc.r - k
    return s > 0 and dist_sq < s * s


def _within(a: Footprint, b: Footprint, k: int) -> bool:
    """Whether the footprints are within ``k`` of each other (penetration depth at least -k)."""
    if isinstance(a, Rect) and isinstance(b, Rect):
        ox, oy = _rect_overlaps(a, b)
        if ox < 0 and oy < 0:
            return ox * ox + oy * oy <= k * k
        return min(ox, oy) >= -k
    if isinstance(a, Disc) and isinstance(b, Disc):
        s = a.r + b.r + k
        return _centre_sq(a, b) <= s * s
    rect, disc = _ordered(a, b)
    dist_sq = _rect_disc_distance_sq(rect, disc)
    return dist_sq is None or dist_sq <= (disc.r + k) ** 2


def _contains(outer: Shape, inner: Shape) -> bool:
    if not (outer.z[0] <= inner.z[0] and inner.z[1] <= outer.z[1]):
        return False
    o, i = _footprint(outer), _footprint(inner)
    if isinstance(o, Rect) and isinstance(i, Rect):
        return o.x0 <= i.x0 and o.y0 <= i.y0 and i.x1 <= o.x1 and i.y1 <= o.y1
    if isinstance(o, Disc) and isinstance(i, Disc):
        gap = o.r - i.r
        return gap >= 0 and _centre_sq(o, i) <= gap * gap
    if isinstance(o, Rect):  # a disc in a rectangle
        assert isinstance(i, Disc)
        return o.x0 <= i.cx - i.r and i.cx + i.r <= o.x1 and o.y0 <= i.cy - i.r and i.cy + i.r <= o.y1
    assert isinstance(i, Rect)  # a rectangle in a disc: every corner within it
    corners = ((i.x0, i.y0), (i.x0, i.y1), (i.x1, i.y0), (i.x1, i.y1))
    return all((x - o.cx) ** 2 + (y - o.cy) ** 2 <= o.r * o.r for x, y in corners)


def overlaps(a: Shape, b: Shape, *, tol: int) -> bool:
    """§4.2: an overlap beyond the tolerance, or containment."""
    if _z_overlap(a, b) > tol and _pen_above(_footprint(a), _footprint(b), tol):
        return True
    return _contains(a, b) or _contains(b, a)


def touches(a: Shape, b: Shape, *, tol: int) -> bool:
    """§4.1's contact between two parts that don't overlap: a stacked face or a side face."""
    if overlaps(a, b, tol=tol):
        return False
    oz = _z_overlap(a, b)
    fa, fb = _footprint(a), _footprint(b)
    if -tol <= oz <= tol:
        return _pen_above(fa, fb, tol)
    return oz > tol and _within(fa, fb, tol) and _side_patch_above(fa, fb, tol)


def joined(a: Shape, b: Shape, *, tol: int) -> bool:
    return overlaps(a, b, tol=tol) or touches(a, b, tol=tol)


def _side_patch_above(a: Footprint, b: Footprint, tol: int) -> bool:
    """Whether a side contact's patch exceeds the tolerance along the face (its z extent is checked by the caller)."""
    if isinstance(a, Rect) and isinstance(b, Rect):
        ox, oy = _rect_overlaps(a, b)
        return max(ox, oy) > tol
    if isinstance(a, Disc) and isinstance(b, Disc):
        return _arc_above(a, b, tol) and _arc_above(b, a, tol)
    rect, disc = _ordered(a, b)
    return any(_face_patch_above(face, disc, tol) for face in _faces(rect))


Face = tuple[int, int, int, int, int]


def _faces(r: Rect) -> tuple[Face, ...]:
    """Each vertical face as (axis, plane, outward sign, span lo, span hi): axis 0 is a face of constant x."""
    return ((0, r.x1, 1, r.y0, r.y1), (0, r.x0, -1, r.y0, r.y1), (1, r.y1, 1, r.x0, r.x1), (1, r.y0, -1, r.x0, r.x1))


def _face_patch_above(face: Face, d: Disc, tol: int) -> bool:
    """The stretch of a box's face within ``tol`` of the cylinder exceeds ``tol``. A face point at tangential
    coordinate u is within it when (u - c)² + D² <= (r + tol)², D being the centre's distance outside the face."""
    axis, plane, sign, lo, hi = face
    normal, c = (d.cx, d.cy) if axis == 0 else (d.cy, d.cx)
    dist = (normal - plane) * sign
    if dist <= 0:
        return False  # the centre is not outside this face
    w_sq = (d.r + tol) ** 2 - dist * dist
    return w_sq >= 0 and _clipped_extent_above(c, w_sq, lo, hi, tol)


def _clipped_extent_above(c: int, w_sq: int, lo: int, hi: int, k: int) -> bool:
    """Whether [c - w, c + w] ∩ [lo, hi] is longer than ``k``, with w = √w_sq, decided in integers."""
    upper_clipped = _w_at_least(w_sq, hi - c)  # c + w >= hi
    lower_clipped = _w_at_least(w_sq, c - lo)  # c - w <= lo
    if upper_clipped and lower_clipped:
        return hi - lo > k
    if upper_clipped:  # hi - (c - w) > k
        return _w_above(w_sq, k - (hi - c))
    if lower_clipped:  # (c + w) - lo > k
        return _w_above(w_sq, k - (c - lo))
    return 4 * w_sq > k * k  # the band lies inside the span: 2w > k


def _w_at_least(w_sq: int, m: int) -> bool:
    return m <= 0 or w_sq >= m * m


def _w_above(w_sq: int, m: int) -> bool:
    return m < 0 or w_sq > m * m


def _arc_above(a: Disc, b: Disc, tol: int) -> bool:
    """The arc of a's circle lying within ``tol`` of b's is longer (as a chord) than ``tol``. With R = r_b + tol and
    d the centre distance, the chord's half-length h obeys 4·d²·h² = 4·d²·r_a² - (d² + r_a² - R²)²."""
    d_sq = _centre_sq(a, b)
    big_r = b.r + tol
    four_d_sq_h_sq = 4 * d_sq * a.r**2 - (d_sq + a.r**2 - big_r**2) ** 2
    return d_sq > 0 and four_d_sq_h_sq > d_sq * tol * tol


@dataclass(frozen=True)
class Structure:
    """One spec's parts judged together: each overlapping pair, the base and the parts with no path to it."""

    overlapping: tuple[tuple[int, int], ...]
    base: frozenset[int]
    disconnected: tuple[int, ...]
    components: int  # connected components of the joined graph, the floor ignored (brief §4, E3)


def judge(shapes: Sequence[Shape], *, tol: int) -> Structure:
    """Every pair once, in index order; then §8.4's base and every part with no joined path to it."""
    n = len(shapes)
    parent = list(range(n))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    pairs = []
    for i in range(n):
        for j in range(i + 1, n):
            if overlaps(shapes[i], shapes[j], tol=tol):
                pairs.append((i, j))
                parent[find(i)] = find(j)
            elif touches(shapes[i], shapes[j], tol=tol):
                parent[find(i)] = find(j)
    base = base_of(shapes, tol=tol)
    grounded = {find(i) for i in base}
    return Structure(
        overlapping=tuple(pairs),
        base=base,
        disconnected=tuple(i for i in range(n) if find(i) not in grounded),
        components=len({find(i) for i in range(n)}),
    )


def base_of(shapes: Sequence[Shape], *, tol: int) -> frozenset[int]:
    """§8.4: every part whose lowest point lies within the tolerance of the spec's lowest point."""
    if not shapes:
        return frozenset()
    lowest = min(s.z[0] for s in shapes)
    return frozenset(i for i, s in enumerate(shapes) if s.z[0] - lowest <= tol)
