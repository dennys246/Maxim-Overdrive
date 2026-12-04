"""Step 5's laws against subcell_solids.md §4.1, §4.2 and §8.4, on hand-built parts (the build checklist's item)."""

from __future__ import annotations

import pytest
from geometry import Shape
from hypothesis import given, settings
from hypothesis import strategies as st
from specgen1b import solids
from specgen1b.instrument import load_instrument

TOL = load_instrument().contact_tolerance_um
CM = 10_000  # micrometres per centimetre


def box_um(lo: tuple[int, int, int], hi: tuple[int, int, int]) -> Shape:
    return Shape((lo, hi), None)


def box(lo: tuple[int, int, int], hi: tuple[int, int, int]) -> Shape:
    return box_um(tuple(v * CM for v in lo), tuple(v * CM for v in hi))  # type: ignore[arg-type]


def cyl_um(cx: int, cy: int, r: int, z0: int, z1: int) -> Shape:
    return Shape(None, (cx, cy, r, z0, z1))


def cyl(cx: int, cy: int, r: int, z0: int, z1: int) -> Shape:
    return cyl_um(cx * CM, cy * CM, r * CM, z0 * CM, z1 * CM)


def relation(a: Shape, b: Shape) -> str:
    if solids.overlaps(a, b, tol=TOL):
        return "overlap"
    return "touch" if solids.touches(a, b, tol=TOL) else "apart"


SEAT = box((0, 0, 30), (40, 40, 34))
LEG = box((0, 0, 0), (4, 4, 30))


@pytest.mark.parametrize(
    ("a", "b", "want"),
    [
        # Boxes: axis intersections (§4.2), face contact with overlap along each face axis (§4.1).
        (SEAT, LEG, "touch"),  # a seat on a leg: stacked, 4 x 4 cm face
        (box((0, 0, 31), (40, 40, 35)), LEG, "apart"),  # 1 cm above the leg
        (box((4, 0, 0), (8, 40, 30)), box((0, 0, 0), (4, 40, 30)), "touch"),  # side by side, flush
        (box((4, 4, 0), (8, 8, 30)), box((0, 0, 0), (4, 4, 30)), "apart"),  # a vertical edge only
        (box((4, 4, 30), (8, 8, 34)), box((0, 0, 0), (4, 4, 30)), "apart"),  # a corner only
        (box((4, 0, 30), (8, 4, 34)), box((0, 0, 0), (4, 4, 30)), "apart"),  # a horizontal edge only
        (box((3, 0, 0), (8, 4, 30)), box((0, 0, 0), (4, 4, 30)), "overlap"),  # 1 cm into it
        (box((1, 1, 1), (3, 3, 3)), box((0, 0, 0), (4, 4, 4)), "overlap"),  # contained
        # A box and an upright cylinder: the disc's distance to the rectangle.
        (cyl(20, 20, 10, 34, 60), SEAT, "touch"),  # a cylinder standing on the seat
        (cyl(50, 20, 10, 0, 30), box((0, 0, 0), (40, 40, 30)), "touch"),  # tangent to a side face
        (cyl(51, 20, 10, 0, 30), box((0, 0, 0), (40, 40, 30)), "apart"),  # 1 cm off it
        (cyl(49, 20, 10, 0, 30), box((0, 0, 0), (40, 40, 30)), "overlap"),  # 1 cm into it
        (cyl(48, 48, 10, 0, 30), box((0, 0, 0), (40, 40, 30)), "apart"),  # off a corner, 11.3 cm away
        (cyl(20, 20, 5, 5, 10), box((0, 0, 0), (40, 40, 30)), "overlap"),  # a cylinder inside a box
        (box((-3, -3, 0), (3, 3, 10)), cyl(0, 0, 10, 0, 20), "overlap"),  # a box inside a cylinder
        # Two upright cylinders: centre distance squared.
        (cyl(30, 30, 30, 70, 80), cyl(30, 30, 12, 0, 70), "touch"),  # stage 1's birdbath: stacked
        (cyl(0, 0, 30, 0, 50), cyl(30, 40, 20, 0, 50), "touch"),  # side tangent, d = 50 = 30 + 20
        (cyl(0, 0, 30, 0, 50), cyl(30, 41, 20, 0, 50), "apart"),  # d = 50.6
        (cyl(0, 0, 30, 0, 50), cyl(30, 39, 20, 0, 50), "overlap"),  # d = 49.2
        (cyl(0, 0, 30, 0, 50), cyl(5, 0, 10, 10, 20), "overlap"),  # contained
        (cyl(0, 0, 30, 50, 60), cyl(40, 0, 10, 0, 50), "apart"),  # stacked, but the discs only meet at a point
    ],
)
def test_pairs_of_every_kind_relate_as_the_cited_laws_say(a: Shape, b: Shape, want: str) -> None:
    assert relation(a, b) == want
    assert relation(b, a) == want


# The tolerance's edges, in micrometres: the 1 mm of §4.1 decides each case at exactly 1,000 and 1,001.
LOW = box_um((0, 0, 0), (100_000, 100_000, 100_000))


@pytest.mark.parametrize(
    ("other", "want"),
    [
        (box_um((0, 0, 101_000), (100_000, 100_000, 200_000)), "touch"),  # gap of exactly the tolerance
        (box_um((0, 0, 101_001), (100_000, 100_000, 200_000)), "apart"),  # 1 µm more
        (box_um((0, 0, 99_000), (100_000, 100_000, 200_000)), "touch"),  # 1 mm into it is still contact
        (box_um((0, 0, 98_999), (100_000, 100_000, 200_000)), "overlap"),  # 1 µm more is overlap
        (box_um((99_000, 0, 100_000), (200_000, 100_000, 200_000)), "apart"),  # stacked over a 1 mm strip
        (box_um((98_999, 0, 100_000), (200_000, 100_000, 200_000)), "touch"),  # over a 1.001 mm strip
        (box_um((100_000, 99_000, 0), (200_000, 200_000, 100_000)), "apart"),  # side by side on a 1 mm strip
        (box_um((100_000, 98_999, 0), (200_000, 200_000, 100_000)), "touch"),
        # A cylinder beside a face: at a gap of exactly 1 mm the face's stretch within 1 mm of the curved side has no
        # width, so it isn't overlap "along each face axis"; the stretch first exceeds 1 mm at a 997 µm gap.
        (cyl_um(160_997, 50_000, 60_000, 0, 100_000), "touch"),
        (cyl_um(160_998, 50_000, 60_000, 0, 100_000), "apart"),
        (cyl_um(161_000, 50_000, 60_000, 0, 100_000), "apart"),
        (cyl_um(159_000, 50_000, 60_000, 0, 100_000), "touch"),  # 1 mm into a face is still contact
        (cyl_um(158_999, 50_000, 60_000, 0, 100_000), "overlap"),
    ],
)
def test_the_tolerance_decides_at_exactly_one_millimetre(other: Shape, want: str) -> None:
    assert relation(LOW, other) == want
    assert relation(other, LOW) == want


def test_containment_is_overlap_even_where_the_overlap_is_thinner_than_the_tolerance() -> None:
    # §4.2: "an overlap beyond the tolerance, or containment". A 0.5 mm sheet inside a block overlaps it by 0.5 mm,
    # under the tolerance; only containment refuses it. (Whole-centimetre replies can't reach this; the law can.)
    block = box_um((0, 0, 0), (100_000, 100_000, 100_000))
    sheet = box_um((10_000, 10_000, 50_000), (90_000, 90_000, 50_500))
    assert relation(block, sheet) == relation(sheet, block) == "overlap"
    coin = cyl_um(50_000, 50_000, 20_000, 50_000, 50_500)
    assert relation(block, coin) == "overlap"
    assert relation(cyl_um(50_000, 50_000, 40_000, 0, 100_000), coin) == "overlap"
    assert (
        relation(cyl_um(50_000, 50_000, 40_000, 0, 100_000), box_um((40_000, 40_000, 50_000), (60_000, 60_000, 50_500)))
        == "overlap"
    )


def test_two_cylinders_side_by_side_touch_only_while_each_arc_within_the_tolerance_exceeds_it() -> None:
    a = cyl_um(0, 0, 300_000, 0, 500_000)
    assert relation(a, cyl_um(500_000, 0, 200_000, 0, 500_000)) == "touch"  # tangent
    assert relation(a, cyl_um(501_000, 0, 200_000, 0, 500_000)) == "apart"  # exactly 1 mm apart: no arc at all
    assert relation(a, cyl_um(500_990, 0, 200_000, 0, 500_000)) == "touch"  # 0.99 mm: both arcs still exceed 1 mm


def test_a_side_contact_needs_the_patch_along_the_face_to_exceed_the_tolerance() -> None:
    # A cylinder beside a box's face, its tangent point moved toward the face's end: the stretch of the face within
    # 1 mm of the cylinder shrinks until it no longer exceeds 1 mm.
    face_box = box_um((0, 0, 0), (100_000, 100_000, 100_000))
    r = 50_000
    # Tangent (gap 0), the stretch within 1 mm is 2 · 10,050 µm wide, centred on the tangent point's y.
    beside = [cyl_um(100_000 + r, y, r, 0, 100_000) for y in (50_000, 100_000, 109_000, 109_100)]
    assert [relation(face_box, c) for c in beside] == ["touch", "touch", "touch", "apart"]  # 1,050 µm, then 950


def test_a_side_contact_needs_the_z_ranges_to_overlap_beyond_the_tolerance() -> None:
    a = box((0, 0, 0), (40, 40, 30))
    assert relation(a, box((40, 0, 30), (80, 40, 60))) == "apart"  # diagonal neighbours: a horizontal edge only
    assert relation(a, box_um((400_000, 0, 299_000), (800_000, 400_000, 600_000))) == "apart"  # 1 mm of z
    assert relation(a, box_um((400_000, 0, 298_999), (800_000, 400_000, 600_000))) == "touch"  # 1.001 mm


def test_the_base_is_every_part_within_the_tolerance_of_the_lowest_point() -> None:
    parts = [
        box_um((0, 0, 50_000), (10, 10, 60_000)),
        box_um((0, 0, 51_000), (10, 10, 60_000)),  # 1 mm above the lowest point: in the base
        box_um((0, 0, 51_001), (10, 10, 60_000)),  # 1.001 mm above: not
    ]
    assert solids.base_of(parts, tol=TOL) == frozenset({0, 1})  # judged in the spec's frame, not at z = 0
    assert solids.base_of([], tol=TOL) == frozenset()


FOOTSTOOL = [SEAT, LEG, box((36, 0, 0), (40, 4, 30)), box((0, 36, 0), (4, 40, 30)), box((36, 36, 0), (40, 40, 30))]


def test_a_spec_with_a_floating_part_names_that_part_disconnected() -> None:
    floating = [box((0, 0, 31), (40, 40, 35)), *FOOTSTOOL[1:]]
    judged = solids.judge(floating, tol=TOL)
    assert judged.disconnected == (0,)
    assert judged.base == frozenset({1, 2, 3, 4})
    assert judged.overlapping == ()


def test_parts_that_each_stand_on_the_floor_are_connected_but_counted_apart() -> None:
    # E3's grounded but detached case: §8.4 can't see it, the diagnostic's component count does.
    two = [box((0, 0, 0), (10, 10, 50)), box((20, 0, 0), (30, 10, 50))]
    judged = solids.judge(two, tol=TOL)
    assert judged.disconnected == ()
    assert judged.components == 2


def test_overlap_is_reported_per_pair_and_still_joins_the_parts() -> None:
    parts = [box((0, 0, 0), (10, 10, 50)), box((5, 0, 40), (20, 10, 60)), box((0, 0, 40), (10, 10, 60))]
    judged = solids.judge(parts, tol=TOL)
    assert judged.overlapping == ((0, 1), (0, 2), (1, 2))
    assert judged.disconnected == ()
    assert judged.components == 1


def test_stage_1s_four_examples_hold_every_rule() -> None:
    import protocol  # noqa: PLC0415 - stage 1's module, on the path once specgen1b is imported
    from geometry import shape  # noqa: PLC0415

    for ex in protocol.load_arms()["examples"]:
        prims = protocol.authored(protocol.convert(ex["reply"], protocol.load_arms()))
        assert prims is not None
        judged = solids.judge([shape(p) for p in prims], tol=TOL)
        assert (judged.overlapping, judged.disconnected, judged.components) == ((), (), 1), ex["prompt"]


_cm = st.integers(min_value=0, max_value=60)


@st.composite
def shapes(draw: st.DrawFn) -> Shape:
    z0 = draw(_cm)
    z1 = z0 + draw(st.integers(1, 40))
    if draw(st.booleans()):
        x0, y0 = draw(_cm), draw(_cm)
        return box((x0, y0, z0), (x0 + draw(st.integers(1, 40)), y0 + draw(st.integers(1, 40)), z1))
    return cyl(draw(_cm), draw(_cm), draw(st.integers(1, 30)), z0, z1)


_TRIPLES = ((3, 4, 5), (5, 12, 13), (8, 15, 17), (6, 8, 10), (0, 1, 1))


@st.composite
def flush_pairs(draw: st.DrawFn) -> tuple[Shape, Shape]:
    """Two parts placed against each other (stacked, or side by side), then nudged by up to ±1.5 mm: the contact
    cases a uniform draw almost never reaches (measured: 3 of 400)."""
    a = draw(shapes())
    lo_z, hi_z = a.z
    nudge = draw(st.integers(-1_500, 1_500))
    if a.box is not None and draw(st.booleans()):  # a box beside a box, flush on +x
        (x0, y0, _), (x1, y1, _) = a.box
        y = y0 + draw(st.integers(-20, 20)) * CM
        return a, box_um(
            (x1 + nudge, y, lo_z), (x1 + nudge + draw(st.integers(1, 30)) * CM, y + draw(st.integers(1, 30)) * CM, hi_z)
        )
    if a.cyl is not None and draw(st.booleans()):  # a cylinder beside a cylinder, tangent on a Pythagorean line
        cx, cy, r, _, _ = a.cyl
        p, q, h = draw(st.sampled_from(_TRIPLES))
        k = draw(st.integers(1, 6))
        r2 = max(1, h * k * CM - r)
        d = r + r2
        return a, cyl_um(cx + p * d // h + nudge, cy + q * d // h, r2, lo_z, hi_z)
    b = draw(shapes())  # anything stacked on top
    top = hi_z + nudge
    if b.box is not None:
        (x0, y0, z0), (x1, y1, z1) = b.box
        return a, box_um((x0, y0, top), (x1, y1, top + z1 - z0))
    assert b.cyl is not None
    cx, cy, r, z0, z1 = b.cyl
    return a, cyl_um(cx, cy, r, top, top + z1 - z0)


@settings(max_examples=400, deadline=None)
@given(
    st.one_of(st.tuples(shapes(), shapes()), flush_pairs()),
    st.integers(-30, 30),
    st.integers(-30, 30),
    st.integers(-30, 30),
)
def test_the_relation_is_symmetric_exclusive_and_moves_with_the_parts(
    pair: tuple[Shape, Shape], dx: int, dy: int, dz: int
) -> None:
    a, b = pair
    assert solids.overlaps(a, b, tol=TOL) == solids.overlaps(b, a, tol=TOL)
    assert solids.touches(a, b, tol=TOL) == solids.touches(b, a, tol=TOL)
    assert not (solids.overlaps(a, b, tol=TOL) and solids.touches(a, b, tol=TOL))

    def moved(s: Shape) -> Shape:
        if s.box is not None:
            (x0, y0, z0), (x1, y1, z1) = s.box
            d = (dx * CM, dy * CM, dz * CM)
            return box_um((x0 + d[0], y0 + d[1], z0 + d[2]), (x1 + d[0], y1 + d[1], z1 + d[2]))
        assert s.cyl is not None
        cx, cy, r, z0, z1 = s.cyl
        return cyl_um(cx + dx * CM, cy + dy * CM, r, z0 + dz * CM, z1 + dz * CM)

    assert relation(moved(a), moved(b)) == relation(a, b)
