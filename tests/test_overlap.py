"""Exact overlap of axis-aligned solids in µm (fire_solid §1.3, subcell_solids §4.2, O267): each pair of kinds at its
boundary, and every pair against a brute-force search for a shared interior point."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import pytest
from hypothesis import given
from hypothesis import strategies as st

from simcore.core.overlap import Box, Cylinder, Solid, overlaps
from simcore.core.overlap_index import OverlapIndex, bounds_of

MM = 1000
TOL = 1 * MM  # fire_solid §1.3's 1 mm


def box(x: tuple[int, int], y: tuple[int, int], z: tuple[int, int]) -> Box:
    return Box((x, y, z))


@pytest.mark.parametrize(("depth_um", "expected"), [(0, False), (TOL, False), (TOL + 2, True), (-5, False)])
def test_two_boxes_overlap_only_past_the_tolerance_on_every_axis(depth_um: int, expected: bool) -> None:
    a = box((0, 10 * MM), (0, 10 * MM), (0, 10 * MM))
    b = box((10 * MM - depth_um, 20 * MM), (0, 10 * MM), (0, 10 * MM))
    assert overlaps(a, b, tol_um=TOL) is expected
    assert overlaps(b, a, tol_um=TOL) is expected


def test_a_box_inside_another_overlaps() -> None:
    outer, inner = box((0, 9 * MM), (0, 9 * MM), (0, 9 * MM)), box((3 * MM, 5 * MM), (3 * MM, 5 * MM), (3 * MM, 5 * MM))
    assert overlaps(outer, inner, tol_um=TOL)
    assert overlaps(inner, outer, tol_um=TOL)


def test_a_solid_thinner_than_the_tolerance_overlaps_nothing() -> None:
    thin = box((0, TOL), (0, 10 * MM), (0, 10 * MM))
    assert not overlaps(thin, box((0, 10 * MM), (0, 10 * MM), (0, 10 * MM)), tol_um=TOL)


@pytest.mark.parametrize(("radius_um", "expected"), [(TOL // 2 - 100, False), (TOL // 2, False), (TOL // 2 + 1, True)])
def test_a_rod_thinner_than_the_tolerance_overlaps_nothing(radius_um: int, expected: bool) -> None:
    """A rod is shrunk by half the tolerance too: one of radius 0.5 mm or less has nothing left, not a negative radius
    whose square looks like a rod (review E6; an authored scene post can be 0.4 mm, Ed5), one a micrometre thicker
    keeps a line inside the box it crosses."""
    rod = Cylinder(0, (0, 10 * MM), (5 * MM, 5 * MM), radius_um)
    assert overlaps(rod, box((0, 10 * MM), (0, 10 * MM), (0, 10 * MM)), tol_um=TOL) is expected


@pytest.mark.parametrize(("reach_um", "expected"), [(0, False), (1, True)])
@pytest.mark.parametrize("swap", [False, True])
def test_crossed_rods_whose_reach_is_spent_at_the_others_end_do_not_overlap(
    reach_um: int, expected: bool, swap: bool
) -> None:
    """Review E6: a rod along x whose axis lies exactly its radius before the end of a rod along y shares no point with
    it (``a2 == 0``, an empty set); a micrometre nearer, it does. Swapped, the same set is ``b2`` (delta 2, Ee2)."""
    r = 2 * MM
    along_x = Cylinder(0, (0, 10 * MM), (5 * MM, 0), r)
    along_y = Cylinder(1, (5 * MM + r - reach_um, 20 * MM), (5 * MM, 0), r)
    pair = (along_y, along_x) if swap else (along_x, along_y)
    assert overlaps(*pair, tol_um=0) is expected


@pytest.mark.parametrize(("gap_um", "expected"), [(TOL, False), (TOL - 2, False), (TOL + 2, True)])
def test_a_rod_beside_a_box_overlaps_by_its_disc_against_the_rectangle(gap_um: int, expected: bool) -> None:
    # a rod along x of radius 5 mm, its axis 5 mm - depth outside the box's y = 0 face
    rod = Cylinder(0, (0, 50 * MM), (-(5 * MM) + gap_um, 5 * MM), 5 * MM)
    assert overlaps(rod, box((0, 50 * MM), (0, 10 * MM), (0, 10 * MM)), tol_um=TOL) is expected


def test_a_rod_at_a_boxs_corner_is_judged_by_the_squared_distance() -> None:
    # centre 3 mm out on both axes: 4.24 mm from the corner, r = 6 mm: overlap 1.76 mm > 1 mm
    rod = Cylinder(2, (0, 10 * MM), (-3 * MM, -3 * MM), 6 * MM)
    assert overlaps(rod, box((0, 10 * MM), (0, 10 * MM), (0, 10 * MM)), tol_um=TOL)
    # 4.5 mm out: 6.36 mm from the corner, past the radius
    far = Cylinder(2, (0, 10 * MM), (-4500, -4500), 6 * MM)
    assert not overlaps(far, box((0, 10 * MM), (0, 10 * MM), (0, 10 * MM)), tol_um=0)


@pytest.mark.parametrize(("d_um", "expected"), [(9 * MM, False), (9 * MM - 2, True), (10 * MM, False)])
def test_parallel_rods_overlap_when_their_centres_are_closer_than_the_radii_less_the_tolerance(
    d_um: int, expected: bool
) -> None:
    a = Cylinder(1, (0, 10 * MM), (0, 0), 5 * MM)
    b = Cylinder(1, (0, 10 * MM), (d_um, 0), 5 * MM)
    assert overlaps(a, b, tol_um=TOL) is expected


def test_parallel_rods_end_to_end_do_not_overlap() -> None:
    a = Cylinder(0, (0, 10 * MM), (0, 0), 5 * MM)
    assert not overlaps(a, Cylinder(0, (10 * MM, 20 * MM), (0, 0), 5 * MM), tol_um=0)


@pytest.mark.parametrize(("d_um", "expected"), [(9 * MM, False), (9 * MM - 2, True)])
def test_crossed_rods_overlap_by_the_distance_between_their_axes(d_um: int, expected: bool) -> None:
    # one along x at z = 0, one along y at z = d: they cross; their axes are d apart
    a = Cylinder(0, (-50 * MM, 50 * MM), (0, 0), 5 * MM)
    b = Cylinder(1, (-50 * MM, 50 * MM), (0, d_um), 5 * MM)
    assert overlaps(a, b, tol_um=TOL) is expected


@pytest.mark.parametrize("swap", [False, True])
def test_crossed_rods_that_miss_each_others_ends_do_not_overlap(swap: bool) -> None:
    a = Cylinder(0, (0, 10 * MM), (0, 0), 5 * MM)  # along x from 0 to 10 mm
    b = Cylinder(2, (-20 * MM, 20 * MM), (30 * MM, 0), 5 * MM)  # along z at x = 30 mm, past a's end
    assert not overlaps(*((b, a) if swap else (a, b)), tol_um=0)


@pytest.mark.parametrize(("up_um", "expected"), [(9 * MM, False), (9 * MM - 2, True)])
@pytest.mark.parametrize("swap", [False, True])
def test_crossed_rods_near_an_end_are_judged_by_the_gap_to_that_end(up_um: int, expected: bool, swap: bool) -> None:
    # a: along x from 0 to 10 mm, radius 5 mm. b: along y at x = 13 mm (3 mm past a's end), radius 5 mm, raised up_um
    # in z. Nearest a's end, b's chord in z is sqrt(25 - 9) = 4 mm and a's is 5 mm: they touch at 9 mm up.
    a = Cylinder(0, (0, 10 * MM), (0, 0), 5 * MM)
    b = Cylinder(1, (-20 * MM, 20 * MM), (13 * MM, up_um), 5 * MM)
    assert overlaps(*((b, a) if swap else (a, b)), tol_um=0) is expected


def test_the_tolerance_must_be_even_and_non_negative() -> None:
    a = box((0, 10), (0, 10), (0, 10))
    with pytest.raises(ValueError, match="even"):
        overlaps(a, a, tol_um=3)
    with pytest.raises(ValueError, match="even"):
        overlaps(a, a, tol_um=-2)


# -- against brute force ---------------------------------------------------------------------------------------------

HALF = 2  # the lattice step is 1/HALF µm


def _inside(s: Solid, p: npt.NDArray[np.float64]) -> npt.NDArray[np.bool_]:
    """Which of the points ``p`` (n by 3, in µm) lie in ``s``'s interior."""
    if isinstance(s, Box):
        return np.all([(lo < p[:, i]) & (p[:, i] < hi) for i, (lo, hi) in enumerate(s.spans)], axis=0)
    o0, o1 = (i for i in range(3) if i != s.axis)
    d0, d1 = p[:, o0] - s.centre[0], p[:, o1] - s.centre[1]
    return (s.span[0] < p[:, s.axis]) & (p[:, s.axis] < s.span[1]) & (d0 * d0 + d1 * d1 < s.radius * s.radius)


def _bounds(s: Solid, i: int) -> tuple[int, int]:
    if isinstance(s, Box):
        return s.spans[i]
    if i == s.axis:
        return s.span
    c = s.centre[[j for j in range(3) if j != s.axis].index(i)]
    return c - s.radius, c + s.radius


def _shared_point(a: Solid, b: Solid) -> bool:
    """Whether some point on the 1/HALF µm lattice lies inside both: proof of a shared interior point."""
    axes = []
    for i in range(3):
        lo, hi = max(_bounds(a, i)[0], _bounds(b, i)[0]), min(_bounds(a, i)[1], _bounds(b, i)[1])
        if hi <= lo:
            return False
        axes.append(np.arange(lo * HALF, hi * HALF + 1) / HALF)
    p = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    return bool(np.any(_inside(a, p) & _inside(b, p)))


_SPAN = st.tuples(st.integers(-1, 25), st.integers(1, 10)).map(lambda t: (t[0], t[0] + t[1]))
_BOXES = st.builds(lambda x, y, z: Box((x, y, z)), _SPAN, _SPAN, _SPAN)
_CYLS = st.builds(
    lambda ax, span, c0, c1, r: Cylinder(ax, span, (c0, c1), r),
    st.integers(0, 2),
    _SPAN,
    st.integers(0, 25),
    st.integers(0, 25),
    st.integers(1, 7),
)


@given(_BOXES | _CYLS, _BOXES | _CYLS)
def test_overlap_agrees_with_a_brute_force_search_both_ways(a: Solid, b: Solid) -> None:
    # A lattice point inside both proves they share an interior point, so overlaps() must say so.
    if _shared_point(a, b):
        assert overlaps(a, b, tol_um=0)
    # And the other way: overlapping by more than 2 µm, each shrunk by 1 µm still shares a point p, so the ball of
    # radius 1 µm about p is inside both, and it holds a point of the half-µm lattice (half its diagonal is 0.43 µm).
    if overlaps(a, b, tol_um=2):
        assert _shared_point(a, b)


_CROSSED = st.tuples(
    st.permutations([0, 1, 2]),
    st.tuples(st.integers(0, 12), st.integers(1, 14)),
    st.tuples(st.integers(0, 12), st.integers(1, 14)),
    st.tuples(st.integers(-4, 24), st.integers(-4, 24), st.integers(-4, 24), st.integers(-4, 24)),
    st.integers(1, 7),
    st.integers(1, 7),
).map(
    lambda t: (
        Cylinder(t[0][0], (t[1][0], t[1][0] + t[1][1]), (t[3][0], t[3][1]), t[4]),
        Cylinder(t[0][1], (t[2][0], t[2][0] + t[2][1]), (t[3][2], t[3][3]), t[5]),
    )
)


@given(_CROSSED)
def test_crossed_rods_agree_with_a_brute_force_search_both_ways(pair: tuple[Cylinder, Cylinder]) -> None:
    # The crossed case's formula is the one without a textbook form; these pairs sit close enough to overlap often.
    a, b = pair
    if _shared_point(a, b):
        assert overlaps(a, b, tol_um=0)
    if overlaps(a, b, tol_um=2):
        assert _shared_point(a, b)


# -- the broad phase (`simcore.core.overlap_index`) -------------------------------------------------------------------


@given(st.lists(_BOXES | _CYLS, max_size=12), _BOXES | _CYLS, st.sampled_from([0, 2, 4, 6]))
def test_the_index_gives_the_exact_tests_first_overlap(placed: list[Solid], new: Solid, tol_um: int) -> None:
    """The box prefilter only skips pairs the exact test clears: the answer is the first solid the exact test names,
    whether the index is built at once or one solid at a time."""
    expected = next((i for i, s in enumerate(placed) if overlaps(new, s, tol_um=tol_um)), None)
    grown = OverlapIndex()
    for s in placed:
        grown = grown.with_solid(s)
    assert OverlapIndex(placed).first_overlap(new, tol_um=tol_um) == expected
    assert grown.first_overlap(new, tol_um=tol_um) == expected
    assert len(grown) == len(placed)


def test_a_solid_lies_inside_its_bounds() -> None:
    assert bounds_of(box((1, 2), (3, 4), (5, 6))) == ((1, 3, 5), (2, 4, 6))
    assert bounds_of(Cylinder(1, (0, 9), (4, 6), 2)) == ((2, 0, 4), (6, 9, 8))  # along y: centre (x 4, z 6)


def test_the_index_refuses_an_odd_or_negative_tolerance() -> None:
    for tol in (-2, 3):
        with pytest.raises(ValueError, match="even"):
            OverlapIndex().first_overlap(box((0, 1), (0, 1), (0, 1)), tol_um=tol)
