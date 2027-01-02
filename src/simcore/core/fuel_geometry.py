"""How a fuel object is cut into segments and nodes (fire_solid §1.2), from its recipe and its size alone.

A segment is a strip ``strip_length_m`` long along a rod's axis or a slab's length, from the origin, the last the
remainder, counted in whole micrometres (F13), so the cut is the same integers on every machine. A part's nodes run
from its exposed face inward: the first ``first_node_m`` thick, each next ``stretch`` times the last, until they reach
the part's depth (a slab's thickness, a rod's radius); the last is the remainder, so the thicknesses sum to the depth.
The catalogue has already judged that ``max_nodes_per_part`` of them reach the deepest admitted part
(``fuel_catalogue._nodes_reach``), so no admitted object needs more.

Pure arithmetic over numbers: no table, no window and no world. ``simcore.core.fuel`` builds rows from it.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from simcore.core.checks import finite_real, finite_vector, shown
from simcore.core.geometry import MAX_LENGTH_M, UM_PER_M, Point, whole_micrometres
from simcore.core.overlap import Box, Cylinder, Solid
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.regions import Footprint


def strips_um(length_m: float, strip_m: float) -> tuple[int, ...]:
    """The strips' lengths in whole micrometres along ``length_m``: ceil(L / strip) of them, each ``strip_m`` but the
    last, which is the remainder (fire_solid §1.2). Integer division only, so the count never depends on rounding."""
    total = whole_micrometres(length_m, "an object's length")
    strip = whole_micrometres(strip_m, "a recipe's strip length")
    full, rest = divmod(total, strip)
    return (strip,) * full + ((rest,) if rest else ())


def node_thicknesses_m(depth_m: float, first_m: float, stretch: float, most: int) -> tuple[float, ...]:
    """A part's node thicknesses from its face inward: ``first_m``, then each ``stretch`` times the last, the last
    node the remainder so they sum to ``depth_m`` (fire_solid §1.2). The running sum is by repeated multiplication,
    as ``fuel_catalogue.node_reach_m`` judges reach, never ``pow``. More than ``most`` nodes is a programming error:
    the catalogue refuses a recipe whose ``most`` nodes don't reach its deepest part."""
    if not depth_m > 0.0 or not first_m > 0.0:
        raise TypeError(f"a part's depth and first node must be positive, got {depth_m!r} and {first_m!r}")
    nodes: list[float] = []
    reach, node = 0.0, first_m
    while reach + node < depth_m:
        nodes.append(node)
        reach += node
        node *= stretch
    nodes.append(depth_m - reach)
    if len(nodes) > most:
        raise TypeError(f"{len(nodes)} nodes reach {depth_m!r} m, past the recipe's {most}: the catalogue admits none")
    return tuple(nodes)


ROD, SLAB = "rod", "slab"
AXES = ("x", "y", "z")
_SIZES = ("length", "second", "third")
OVERLAP_TOLERANCE_UM = 1000  # fire_solid §1.3: overlap past 1 mm is space taken (subcell_solids §4.1's tolerance)
# fire_solid §1.3: every extent overlap judges (a fuel object's, a solid primitive's) exceeds this, so it sees
# containment: shrunk by half the tolerance on each side, an extent s keeps s - tol inside; twice that is the margin
SEEN_EXTENT_UM = 2 * OVERLAP_TOLERANCE_UM


@dataclass(frozen=True)
class Axis:
    """A signed coordinate axis (O267: every fuel object's axes lie along ±x, ±y or ±z): ``index`` 0, 1 or 2 and
    ``sign`` +1 or -1."""

    index: int
    sign: int

    @property
    def unit(self) -> tuple[float, float, float]:
        out = [0.0, 0.0, 0.0]
        out[self.index] = float(self.sign)
        return out[0], out[1], out[2]


def axis_of(vector: Sequence[float], what: str) -> Axis:
    """``vector``, a finite non-zero direction, as the signed axis it lies along, or ``bad_axis``: a zero vector, or
    one off the coordinate axes, which O267 leaves out of 6.0b (no exact overlap test for a tilted slab, or for a rod
    against a box). Only the direction counts: (0, 0, 2) is +z."""
    v = finite_vector(vector, 3, what)
    nonzero = [i for i, c in enumerate(v) if c != 0.0]
    if len(nonzero) != 1:
        rule = "a non-zero vector along x, y or z (O267: no tilted fuel objects yet)"
        raise Refused(f"{what} must be {rule}, got {shown(vector)}", code=RefusalCode.BAD_AXIS)
    i = nonzero[0]
    return Axis(i, 1 if v[i] > 0.0 else -1)


@dataclass(frozen=True)
class Placement:
    """Where one fuel object is, and its size (fire_solid §1.1, O267): a rod's origin is its axis's start, ``axes`` its
    one axis and ``size_m`` (length, radius); a slab's origin is a corner, ``axes`` its length and width axes, which
    differ, and ``size_m`` (length, width, thickness), its segments on the face ``thickness`` along the cross product of
    length and width.
    Every length and coordinate is a whole number of micrometres (F13)."""

    kind: str
    origin_m: tuple[float, float, float]
    axes: tuple[Axis, ...]
    size_m: tuple[float, ...]

    def __post_init__(self) -> None:
        arity = {ROD: (1, 2), SLAB: (2, 3)}[self.kind]
        if (len(self.axes), len(self.size_m)) != arity:
            raise TypeError(f"a {self.kind} takes {arity[0]} axes and {arity[1]} sizes")
        if self.kind == SLAB and self.axes[0].index == self.axes[1].index:
            message = f"a slab's length and width axes must differ, got two along {AXES[self.axes[0].index]}"
            raise Refused(message, code=RefusalCode.BAD_AXIS)
        origin = (coordinate_um(c, f"a fuel object's origin_m[{i}]") for i, c in enumerate(self.origin_m))
        sizes = (whole_micrometres(s, f"a {self.kind}'s {n} size") for n, s in zip(_SIZES, self.size_m, strict=False))
        # held as their whole micrometres in metres, so two spellings of one placement are one placement, and every
        # row built from it (geometry, strips, nodes, areas) is the same bytes (6.0b PR (2) review, D4 and Pd1)
        object.__setattr__(self, "origin_m", tuple(um / UM_PER_M for um in origin))
        object.__setattr__(self, "size_m", tuple(um / UM_PER_M for um in sizes))

    @property
    def length_m(self) -> float:
        return self.size_m[0]

    @property
    def depth_m(self) -> float:
        """How deep its nodes reach (fire_solid §1.2): a slab's thickness, a rod's radius."""
        return self.size_m[-1]

    @property
    def face_axis(self) -> Axis:
        """A slab's exposed face normal, the length axis cross the width axis; a rod has none, and its strips'
        orientation is its axis (§1.1's ``orientation`` column)."""
        if self.kind == ROD:
            return self.axes[0]
        (a, b) = self.axes
        third = 3 - a.index - b.index
        cyclic = 1 if (b.index - a.index) % 3 == 1 else -1  # x cross y = +z, y cross z = +x, z cross x = +y
        return Axis(third, a.sign * b.sign * cyclic)

    @property
    def footprint(self) -> Footprint:
        """Its region's footprint (§1.3): its box in metres, and the box's centre, which is a rod's or a slab's
        centroid."""
        lo, hi = self.box_um()
        lo_m = (lo[0] / UM_PER_M, lo[1] / UM_PER_M, lo[2] / UM_PER_M)
        hi_m = (hi[0] / UM_PER_M, hi[1] / UM_PER_M, hi[2] / UM_PER_M)
        mid = tuple((a + b) / (2 * UM_PER_M) for a, b in zip(lo, hi, strict=True))
        return Footprint((lo_m, hi_m), (mid[0], mid[1], mid[2]))

    def box_um(self) -> tuple[tuple[int, int, int], tuple[int, int, int]]:
        """Its axis-aligned box in whole micrometres, ``(lo, hi)``: a rod's is its cylinder's, a slab's its own."""
        lo = [coordinate_um(c, "origin") for c in self.origin_m]
        hi = list(lo)
        if self.kind == ROD:
            (ax,), (length, radius) = self.axes, (whole_micrometres(s, "size") for s in self.size_m)
            hi[ax.index] = lo[ax.index] + ax.sign * length
            for i in range(3):
                if i != ax.index:
                    lo[i], hi[i] = lo[i] - radius, lo[i] + radius
        else:
            spans = zip((*self.axes, self.face_axis), self.size_m, strict=True)
            for ax, size in spans:
                hi[ax.index] = lo[ax.index] + ax.sign * whole_micrometres(size, "size")
        pairs = [tuple(sorted(p)) for p in zip(lo, hi, strict=True)]
        return (pairs[0][0], pairs[1][0], pairs[2][0]), (pairs[0][1], pairs[1][1], pairs[2][1])


MAX_COORDINATE_UM = round(MAX_LENGTH_M * UM_PER_M)


def coordinate_um(value_m: float, what: str) -> int:
    """A coordinate in metres as whole micrometres, within ±``MAX_LENGTH_M``, or refused (F13: positions in
    integers)."""
    v = finite_real(value_m, what)
    um = round(v * UM_PER_M) if abs(v) <= MAX_LENGTH_M else None
    if um is None or abs(v * UM_PER_M - um) > 1e-3:
        message = f"{what} must be a whole number of micrometres within ±{MAX_LENGTH_M:g} m, got {value_m!r}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE)
    return um


def solid_of(p: Placement) -> Solid:
    """``p`` as the overlap test's shape (`simcore.core.overlap`): a rod is a cylinder along its axis, a slab a box."""
    lo, hi = p.box_um()
    if p.kind == SLAB:
        return Box(((lo[0], hi[0]), (lo[1], hi[1]), (lo[2], hi[2])))
    (ax,) = p.axes
    centre = tuple((lo[i] + hi[i]) // 2 for i in range(3) if i != ax.index)
    radius = (hi[(ax.index + 1) % 3] - lo[(ax.index + 1) % 3]) // 2
    return Cylinder(ax.index, (lo[ax.index], hi[ax.index]), (centre[0], centre[1]), radius)


def holds_m(shape: Solid, point: Point) -> bool:
    """Whether ``point``, in metres, lies in ``shape`` or on its surface (O299): a box's intervals, a cylinder's span
    and disc. Judged in metres against the shape's whole-micrometre bounds, as footprints are, so the point is never
    rounded: a flat face is exact against the float nearest its micrometre bound (sub-nanometre off the bound itself,
    delta D-N2), a cylinder's curved side to the rounding of a squared distance. Squares are products,
    never ``**``, which reaches the platform's ``pow`` (B28) and could decide a point differently on another machine
    (review D1); a huge coordinate squares to inf, and compares False."""
    if isinstance(shape, Box):
        return all(lo / UM_PER_M <= p <= hi / UM_PER_M for (lo, hi), p in zip(shape.spans, point, strict=True))
    lo, hi = shape.span
    off = [x for i, x in enumerate(point) if i != shape.axis]
    across = [p - c / UM_PER_M for p, c in zip(off, shape.centre, strict=True)]
    r = shape.radius / UM_PER_M
    return lo / UM_PER_M <= point[shape.axis] <= hi / UM_PER_M and sum(d * d for d in across) <= r * r


def holds_um(shape: Solid, point_um: tuple[int, int, int]) -> bool:
    """``holds_m`` for a point in whole micrometres, as a kindle's whole-millimetre point is (O299): exact in integers,
    a cylinder's curved side included, since the shape's bounds are whole micrometres too (delta 4, SF1)."""
    if isinstance(shape, Box):
        return all(lo <= p <= hi for (lo, hi), p in zip(shape.spans, point_um, strict=True))
    lo, hi = shape.span
    off = [x for i, x in enumerate(point_um) if i != shape.axis]
    across = [p - c for p, c in zip(off, shape.centre, strict=True)]
    r = shape.radius
    return lo <= point_um[shape.axis] <= hi and sum(d * d for d in across) <= r * r
