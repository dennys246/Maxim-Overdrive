"""The text view (brief §5, T3): ``view-1`` and ``view-1a`` as pure functions of a converted spec and its plan parts;
the occupancy and tie rules of the three grids; and one text under two ``PYTHONHASHSEED``s, in two processes."""

from __future__ import annotations

import math
import os
import subprocess
import sys
from pathlib import Path

import pytest
from _support1c import INST, STOOL_LIST, STOOL_PRIMS, box, checked, cyl, parts_text, plan, r1, r1p
from geometry import Shape
from specgen1b.reply import Converted, PlanPart
from specgen1c import grids, measure, view
from specgen1c.parts import PartsList, check_list, insert

from simcore.core.imagination import DEFAULT_BUDGET

TOL = INST.contact_tolerance_um
SPIKES = Path(__file__).resolve().parents[2]
ROOT = SPIKES.parent


def _stool() -> PartsList:
    found = check_list(parts_text(*STOOL_LIST), "stop")
    assert isinstance(found, PartsList)
    return found


STOOL = _stool()

# view-1's whole text for one object, every fixed line written out, the legend included: the pipeline digest names a
# view by its version (O181), so a change to any of this text is a new version in view.VERSIONS, never an edit
# under the old name (S-3 N4).
LEGEND_1 = (
    "Views: after its label, a row is one character per 10 cm cell, a space between cells, each the part nearest"
    " the viewer (0 to 9, then a to f for parts 10 to 15) or . where the cell is empty. A part thinner than a cell"
    " still fills it; the extents give true sizes. Each row's label is its cells' lower edge in cm."
)
STOOL_VIEW = f"""\
Parts:
part 0 seat (seat): primitives 0; 1 built, at least 1 listed
part 1 legs (leg): primitives 1, 2; 2 built, at least 2 listed
Contacts:
parts 0 and 1: touch
Not reaching the floor: none
Extents in cm, (x, y, z) low corner to high corner:
object: (0, 0, 0) to (40, 40, 34)
part 0 seat: (0, 0, 30) to (40, 40, 34)
part 1 legs: (0, 0, 0) to (40, 40, 30)
{LEGEND_1}
Top (from above; x right, y up)
 30 0 0 0 0
 20 0 0 0 0
 10 0 0 0 0
  0 0 0 0 0
Front (from -y; x right, z up)
 30 0 0 0 0
 20 1 . . 1
 10 1 . . 1
  0 1 . . 1
Side (from +x; y right, z up)
 30 0 0 0 0
 20 1 1 1 1
 10 1 1 1 1
  0 1 1 1 1"""

# A table: a top on two legs, a lamp on the top, a shelf 2 cm short of each leg, a peg 2 cm into the top.
TABLE_PLAN = [
    plan("top", [1], "top"),
    plan("legs", ["floor"], "leg"),
    plan("lamp", [0]),
    plan("shelf", [1], "shelf"),
    plan("peg", [0]),
]
TABLE_PRIMS = [
    box([0, 0, 70], [100, 60, 74], 0),
    box([0, 0, 0], [5, 60, 70], 1),
    box([95, 0, 0], [100, 60, 70], 1),
    cyl([50, 30], 10, [74, 80], 2),
    box([7, 0, 20], [93, 60, 22], 3),
    box([40, 20, 60], [60, 40, 72], 4),
]
TABLE = r1(TABLE_PLAN, *TABLE_PRIMS)


def _converted(content: str) -> Converted:
    c = checked(content)
    assert c.converted is not None
    return c.converted


def test_the_stool_under_t2_reads_as_the_brief_lists_it() -> None:
    converted = _converted(insert(r1p(*STOOL_PRIMS), STOOL, grammar=True))
    assert view.render(view.VIEW_1, converted, tol=TOL, listed=STOOL) == STOOL_VIEW
    assert (
        view.render(view.VIEW_1A, converted, tol=TOL, listed=STOOL) == STOOL_VIEW.split("\n" + LEGEND_1, maxsplit=1)[0]
    )


def test_contacts_name_touches_overlaps_gaps_up_to_5_cm_and_each_floating_primitive() -> None:
    text = view.render(view.VIEW_1A, _converted(TABLE), tol=TOL)
    contacts = text.split("Contacts:\n")[1].split("\nExtents")[0]
    assert contacts == (
        "parts 0 and 1: touch\nparts 0 and 2: touch\nparts 0 and 4: overlap by 2 cm\nparts 1 and 3: 2 cm apart\n"
        "parts 2 and 4: 2 cm apart\nNot reaching the floor:\n"
        "primitive 4 (part 3 shelf): no chain of contacts down to the floor"
    )
    assert "part 2 lamp: (40, 20, 74) to (60, 40, 80)" in text


def test_a_floating_primitive_inside_a_grounded_part_is_shown() -> None:
    """The prompt review's B-1: one leg of four floats 5 cm up. Step 5 finds it, and so must the view; the part's other
    primitives reach the floor, so a part-level chain would have called it grounded."""
    legs = [box([0, 0, 0], [4, 4, 30], 1), box([36, 0, 0], [40, 4, 30], 1), box([0, 36, 0], [4, 40, 30], 1)]
    floating = r1(
        [plan("seat", [1], "seat"), plan("legs", ["floor"], "leg")],
        box([0, 0, 30], [40, 40, 34], 0),
        *legs,
        box([36, 36, 5], [40, 40, 25], 1),
    )
    c = checked(floating)
    assert [f.code for f in c.rule_faults] == ["parts_disconnected"]
    assert c.converted is not None
    text = view.render(view.VIEW_1A, c.converted, tol=TOL)
    assert "primitive 4 (part 1 legs): no chain of contacts down to the floor" in text


def test_two_parts_meeting_only_at_an_edge_are_named_as_not_in_contact() -> None:
    """The prompt review's N-1: an edge reads as "0 cm apart" otherwise, which looks like touching."""
    edge = r1(
        [plan("a", ["floor"]), plan("b", ["floor"])], box([0, 0, 0], [10, 10, 10], 0), box([10, 10, 0], [20, 20, 10], 1)
    )
    text = view.render(view.VIEW_1A, _converted(edge), tol=TOL)
    assert "parts 0 and 1: meet only at an edge or corner, which is not contact" in text


def test_a_gap_past_5_cm_one_part_alone_and_an_overlap_within_a_part() -> None:
    far = r1(
        [plan("a", ["floor"]), plan("b", ["floor"])], box([0, 0, 0], [10, 10, 10], 0), box([16, 0, 0], [26, 10, 10], 1)
    )
    assert "no two parts touch, overlap or come within 5 cm" in view.render(view.VIEW_1A, _converted(far), tol=TOL)
    near = r1(
        [plan("a", ["floor"]), plan("b", ["floor"])], box([0, 0, 0], [10, 10, 10], 0), box([15, 0, 0], [25, 10, 10], 1)
    )
    assert "parts 0 and 1: 5 cm apart" in view.render(view.VIEW_1A, _converted(near), tol=TOL)
    one = r1([plan("a", ["floor"])], box([0, 0, 0], [10, 10, 10], 0), box([5, 0, 0], [20, 10, 10], 0))
    text = view.render(view.VIEW_1A, _converted(one), tol=TOL)
    assert "part 0: primitives 0 and 1 overlap by 5 cm" in text


def _object(shapes: list[Shape], owners: list[int], n: int) -> view.Object:
    names = tuple(f"p{i}" for i in range(n))
    return view.Object(tuple(shapes), tuple(owners), names, ("other",) * n, None)


def test_a_pair_of_parts_overlapping_twice_prints_the_deeper_overlap() -> None:
    shapes = [
        _box((0, 0, 0), (100, 100, 10)),  # part 0, a slab
        _box((0, 0, 8), (10, 10, 20)),  # part 1, 2 cm into it
        _box((50, 50, 6), (60, 60, 20)),  # part 1 again, 4 cm into it
    ]
    pairs = view.contacts(_object(shapes, [0, 1, 1], 2), TOL)
    assert any(line.startswith("parts 0 and 1:") and line.endswith("overlap by 4 cm") for line in pairs), pairs


def test_a_part_with_no_primitive_shows_none_and_no_extent() -> None:
    plan_ = (PlanPart("a", "top", ("floor",)), PlanPart("b", "leg", ("floor",)))
    converted = Converted(_converted(TABLE).spec, plan_, (0,) * len(TABLE_PRIMS))
    text = view.render(view.VIEW_1A, converted, tol=TOL)
    assert "part 1 b (leg): no primitives\n" in text
    assert "part 1 b: none" in text


# --- the grids ------------------------------------------------------------------------------------------------------


def _grids(content: str) -> list[list[str]]:
    """The top, front and side views' rows."""
    text = view.render(view.VIEW_1, _converted(content), tol=TOL).split(grids.LEGEND + "\n")[1]
    found: list[list[str]] = []
    for line in text.split("\n"):
        if line.startswith(("Top", "Front", "Side")):
            found.append([])
        else:
            found[-1].append(_cells(line))
    return found


def _cells(row: str) -> str:
    """A row's cells without its lower-edge label, each cell held to one character with one space between (S-3)."""
    cells = row[grids.LABEL_WIDTH + 1 :].split(" ")
    assert all(len(c) == 1 for c in cells), row
    return "".join(cells)


def test_a_1_cm_part_marks_a_cell_in_every_view_and_only_where_it_has_area() -> None:
    # a 1 cm post standing in the second column, beside a 20 cm block; it touches the first column only at its edge
    thin = r1(
        [plan("block", ["floor"]), plan("post", ["floor"])],
        box([0, 0, 0], [10, 20, 20], 0),
        box([10, 0, 0], [11, 1, 20], 1),
    )
    top, front, side = _grids(thin)
    assert top == ["0.", "01"]
    assert front == ["01", "01"]  # the post at x 10-11 cm is in the second column, never the first
    assert side == ["10", "10"]  # from +x the post's face at x 11 cm is nearer than the block's at 10
    disc = r1(
        [plan("block", ["floor"]), plan("pin", ["floor"])], box([0, 0, 0], [20, 20, 10], 0), cyl([25, 5], 1, [0, 10], 1)
    )
    assert _grids(disc)[0] == ["00.", "001"]  # a 1 cm radius pin marks its cell from above


def test_where_parts_share_a_cell_the_nearest_shows_then_the_lowest_index() -> None:
    low_first = r1(
        [plan("a", ["floor"]), plan("b", [0])], box([0, 0, 0], [10, 10, 5], 0), box([0, 0, 5], [10, 10, 10], 1)
    )
    assert _grids(low_first)[0] == ["1"]  # from above the higher part is nearer
    twins = r1(
        [plan("a", ["floor"]), plan("b", ["floor"])], box([0, 0, 0], [5, 10, 10], 0), box([5, 0, 0], [10, 10, 10], 1)
    )
    assert _grids(twins)[0] == ["0"]  # one cell, both tops at 10 cm: the lower index shows
    assert _grids(twins)[1] == ["0"]  # from the front, both faces at y 0: the lower index again
    assert _grids(twins)[2] == ["1"]  # from +x the part at greater x is nearer


def test_a_disc_marks_only_the_cells_it_meets_inside_its_bounding_square() -> None:
    """Brief §5 item 4: positive area. A 50 cm disc at (50, 50): the corner cells stay empty, and a cell the disc
    meets at one point (its corner 50 cm from the centre: 30, 40, 50) is not marked."""
    disc = _cyl(50, 50, 50, 0, 10)
    top = _rows([disc], [0], grids.VIEWS[0])
    assert top[0] == top[-1] == "..000000.."
    assert top[1] == top[-2] == ".00000000."
    assert all(row == "0000000000" for row in top[3:7])


def test_from_the_front_and_the_side_the_face_nearer_the_viewer_shows() -> None:
    """Two parts one behind the other in one cell: the nearer face shows, not the lower index."""
    far, near = _box((0, 50, 0), (10, 60, 10)), _box((0, 0, 0), (10, 10, 10))
    assert _rows([far, near], [0, 1], grids.VIEWS[1]) == ["1"]  # from -y the least y is nearer
    low_x, high_x = _box((0, 0, 0), (10, 10, 10)), _box((50, 0, 0), (60, 10, 10))
    assert _rows([low_x, high_x], [0, 1], grids.VIEWS[2]) == ["1"]  # from +x the greatest x is nearer
    assert _rows([high_x, low_x], [0, 1], grids.VIEWS[2]) == ["0"]


def test_the_legend_tells_the_model_the_cells_are_spaced() -> None:  # S-3 review, N1
    assert "one character per 10 cm cell, a space between cells" in grids.LEGEND


def _rows(shapes: list[Shape], owners: list[int], v: grids.Projection) -> list[str]:
    return [_cells(row) for row in grids.grid(shapes, owners, v)]


def test_each_row_is_led_by_its_cells_lower_edge_in_cm() -> None:
    """The prompt review's S-3: rows print top first, so the model needn't count to find a row's height."""
    tall = _box((0, 20, 15), (10, 30, 45))
    assert grids.grid([tall], [0], grids.VIEWS[1]) == [" 35 0", " 25 0", " 15 0"]  # from the object's lowest corner
    assert grids.grid([tall], [0], grids.VIEWS[0]) == [" 20 0"]


def test_every_object_m1_can_pass_fits_the_grids() -> None:
    """Architecture N5: the 30-cell cap is the brief's; M1's extent limit must stay inside it, or render would raise
    on an M1 pass partway through a round."""
    assert math.ceil(round(DEFAULT_BUDGET.max_extent_m * 1_000_000) / grids.CELL_UM) <= grids.MAX_CELLS


def test_an_object_wider_than_30_cells_is_refused() -> None:
    wide = Shape(((0, 0, 0), (3_010_000, 100_000, 100_000)), None)
    with pytest.raises(ValueError, match="past 30"):
        grids.grid([wide], [0], grids.VIEWS[0])
    full = Shape(((0, 0, 0), (3_000_000, 100_000, 100_000)), None)
    assert len(_rows([full], [0], grids.VIEWS[0])[0]) == 30


# --- refusals -------------------------------------------------------------------------------------------------------


def test_the_view_refuses_an_unknown_version_and_an_object_it_cant_read() -> None:
    converted = _converted(TABLE)
    with pytest.raises(ValueError, match="no view 'view-2'"):
        view.render("view-2", converted, tol=TOL)
    with pytest.raises(ValueError, match="primitives build"):
        view.render(view.VIEW_1, Converted({"primitives": [{"kind": "sphere"}]}, converted.plan, (0,)), tol=TOL)
    with pytest.raises(ValueError, match="primitives build"):
        view.render(view.VIEW_1, Converted(converted.spec, None, None), tol=TOL)
    with pytest.raises(ValueError, match="plan index"):
        view.render(view.VIEW_1, Converted(converted.spec, converted.plan, (9,) * len(TABLE_PRIMS)), tol=TOL)
    with pytest.raises(ValueError, match="the list's"):
        view.render(view.VIEW_1, converted, tol=TOL, listed=STOOL)


# --- the measures ---------------------------------------------------------------------------------------------------

CM = 10_000


def _box(lo: tuple[int, int, int], hi: tuple[int, int, int]) -> Shape:
    return Shape((tuple(v * CM for v in lo), tuple(v * CM for v in hi)), None)  # type: ignore[arg-type]


def _cyl(cx: int, cy: int, r: int, z0: int, z1: int) -> Shape:
    return Shape(None, (cx * CM, cy * CM, r * CM, z0 * CM, z1 * CM))


@pytest.mark.parametrize(
    ("a", "b", "gap_cm"),
    [
        (_box((0, 0, 0), (10, 10, 10)), _box((13, 14, 0), (20, 20, 10)), 5.0),  # a corner, 3 and 4 cm off
        (_box((0, 0, 0), (10, 10, 10)), _box((0, 0, 12), (10, 10, 20)), 2.0),  # above
        (_cyl(0, 0, 5, 0, 10), _cyl(13, 0, 5, 0, 10), 3.0),
        (_box((0, 0, 0), (10, 10, 10)), _cyl(14, 5, 2, 0, 10), 2.0),
        (_cyl(14, 5, 2, 0, 10), _box((0, 0, 0), (10, 10, 10)), 2.0),
        (_box((0, 0, 0), (10, 10, 10)), _box((5, 5, 5), (20, 20, 20)), 0.0),
    ],
)
def test_the_gap_between_two_upright_prisms(a: Shape, b: Shape, gap_cm: float) -> None:
    assert measure.gap_um(a, b) == pytest.approx(gap_cm * CM)


@pytest.mark.parametrize(
    ("a", "b", "depth_cm"),
    [
        (_box((0, 0, 0), (10, 10, 10)), _box((7, 0, 0), (20, 10, 10)), 3.0),
        (_cyl(0, 0, 5, 0, 10), _cyl(8, 0, 5, 0, 10), 2.0),
        (_box((0, 0, 0), (10, 10, 10)), _cyl(12, 5, 4, 0, 10), 2.0),  # the disc's centre outside the box
        (_cyl(8, 5, 4, 0, 10), _box((0, 0, 0), (10, 10, 10)), 6.0),  # inside: its radius and 2 cm to the edge
        (_box((0, 0, 0), (10, 10, 10)), _box((0, 0, 9), (10, 10, 20)), 1.0),  # the z overlap is the smaller
    ],
)
def test_the_depth_of_two_overlapping_upright_prisms(a: Shape, b: Shape, depth_cm: float) -> None:
    assert measure.depth_um(a, b) == pytest.approx(depth_cm * CM)


def test_centimetres_print_whole_or_to_one_decimal() -> None:
    assert (measure.cm(20_000), measure.cm(15_000), measure.cm(14_142.1)) == ("2", "1.5", "1.4")


# --- one text under two hash seeds ----------------------------------------------------------------------------------

_PROBE = """
import sys
sys.path.insert(0, sys.argv[1])
from specgen1b.arms import ARMS
from specgen1b.check import check_attempt
from specgen1b.instrument import load_instrument
import protocol
from specgen1c import view
from specgen1c.parts import check_list, insert
inst = load_instrument()
def checked(text):
    return check_attempt(text, None, arm=ARMS["B2"], grammar=True, inst=inst, arms_yaml=protocol.load_arms())
listed = check_list(sys.argv[3], "stop")
under_t2 = checked(insert(sys.argv[4], listed, grammar=True)).converted
sys.stdout.write(view.render("view-1", checked(sys.argv[2]).converted, tol=inst.contact_tolerance_um))
sys.stdout.write(view.render("view-1", under_t2, tol=inst.contact_tolerance_um, listed=listed))
"""


def test_the_view_is_one_text_under_two_hash_seeds(tmp_path: Path) -> None:
    """Brief §5: no set or dict order reaches the text. Two processes, PYTHONHASHSEED 1 and 2, and this one agree, on
    the table without a list and on the stool under T2 (its list's coverage path)."""
    texts = []
    for seed in ("1", "2"):
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(tmp_path),
            "PYTHONPATH": str(ROOT / "src"),
            "PYTHONHASHSEED": seed,
        }
        done = subprocess.run(
            [sys.executable, "-c", _PROBE, str(SPIKES), TABLE, parts_text(*STOOL_LIST), r1p(*STOOL_PRIMS)],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert done.returncode == 0, done.stderr
        texts.append(done.stdout)
    here = view.render(view.VIEW_1, _converted(TABLE), tol=TOL) + STOOL_VIEW
    assert texts[0] == texts[1] == here
