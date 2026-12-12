"""The view's item 4 (brief §5): top, front and side views as character grids at 10 cm, at most 30 x 30 each.

- **Cells** start at the object's own lowest corner on each axis, 10 cm each, as many as cover its extent.
- **A part marks** every cell its projection overlaps by any positive area, so no part with a primitive is missing,
  however thin: a box's projection is a rectangle, an upright cylinder's a disc from above and a rectangle from the
  side. Decided in integer micrometres (a disc meets a cell's interior when its centre lies within its radius of the
  cell, strictly).
- **Where parts share a cell,** the one nearest the viewer shows, then the lowest index. Nearness is the covering
  primitive's face towards the viewer: its top from above, its front face (least y) from the front, its right face
  (greatest x) from the side.
- **Orientation:** from above, x runs right and y up the page; from the front (looking along +y), x right and z up;
  from the right side (looking along -x), y right and z up. A part shows as its index (0-9, then a-f); an empty cell
  as ".".
- **Reading aids** (O165a; the prompt review's S-3): a legend line, and each row led by its cells' lower edge in cm
  on the up axis, right-aligned to three characters. Cells are one space apart: unspaced, the served tokenizer
  merges runs of "." (up to 24 cells a token) and of a to f, hiding cells in 237 of 300 random rows; spaced, no token
  covers two cells in 691 rows (step 2's S-3 check, measured on the mini at engine-1).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from geometry import Shape  # stage 1's, read-only

from specgen1c.measure import bounds, cm

CELL_UM = 100_000  # 10 cm
MAX_CELLS = 30
SYMBOLS = "0123456789abcdef"  # r1 holds at most 16 parts
EMPTY = "."
LABEL_WIDTH = 3  # 300 cm, the widest an M1 pass can be
LEGEND = (
    "Views: after its label, a row is one character per 10 cm cell, a space between cells, each the part nearest"
    " the viewer (0 to 9, then a to f for parts 10 to 15) or . where the cell is empty. A part thinner than a cell"
    " still fills it; the extents give true sizes. Each row's label is its cells' lower edge in cm."
)


@dataclass(frozen=True)
class Projection:
    """One view: the two axes it draws (across, up) and which way its viewer looks along the third."""

    title: str
    across: int
    up: int
    depth: int
    from_high: bool  # the viewer sits on the high side of the depth axis


VIEWS = (
    Projection("Top (from above; x right, y up)", 0, 1, 2, True),
    Projection("Front (from -y; x right, z up)", 0, 2, 1, False),
    Projection("Side (from +x; y right, z up)", 1, 2, 0, True),
)


def _cells(lo: int, hi: int) -> int:
    n = max(1, -(-(hi - lo) // CELL_UM))
    if n > MAX_CELLS:
        raise ValueError(f"an object {hi - lo} um across needs {n} cells, past {MAX_CELLS}: not an object M1 passed")
    return n


def _meets(s: Shape, v: Projection, cell: tuple[int, int, int, int]) -> bool:
    """Whether the primitive's projection overlaps the cell (u0, w0, u1, w1) by a positive area."""
    u0, w0, u1, w1 = cell
    if s.cyl is not None and v.depth == 2:
        cx, cy, r, _, _ = s.cyl
        ex = max(u0 - cx, 0, cx - u1)
        ey = max(w0 - cy, 0, cy - w1)
        return ex * ex + ey * ey < r * r
    lo, hi = bounds(s)
    return lo[v.across] < u1 and u0 < hi[v.across] and lo[v.up] < w1 and w0 < hi[v.up]


def _nearness(s: Shape, v: Projection) -> int:
    """Smaller is nearer the viewer."""
    lo, hi = bounds(s)
    return -hi[v.depth] if v.from_high else lo[v.depth]


def grid(shapes: Sequence[Shape], owners: Sequence[int], v: Projection) -> list[str]:
    """One view's rows, the top row first, each led by its lower edge in cm."""
    lo = [min(bounds(s)[0][a] for s in shapes) for a in range(3)]
    hi = [max(bounds(s)[1][a] for s in shapes) for a in range(3)]
    across, up = _cells(lo[v.across], hi[v.across]), _cells(lo[v.up], hi[v.up])
    rows = []
    for j in reversed(range(up)):
        w0 = lo[v.up] + j * CELL_UM
        row = []
        for i in range(across):
            u0 = lo[v.across] + i * CELL_UM
            cell = (u0, w0, u0 + CELL_UM, w0 + CELL_UM)
            hits = [(_nearness(s, v), owners[k]) for k, s in enumerate(shapes) if _meets(s, v, cell)]
            row.append(SYMBOLS[min(hits)[1]] if hits else EMPTY)
        rows.append(cm(w0).rjust(LABEL_WIDTH) + " " + " ".join(row))
    return rows


def views(shapes: Sequence[Shape], owners: Sequence[int]) -> list[str]:
    """Item 4's lines: each view's title, then its rows."""
    lines = [LEGEND]
    for v in VIEWS:
        lines += [v.title, *grid(shapes, owners, v)]
    return lines
