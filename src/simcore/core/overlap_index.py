"""The overlap test's broad phase: which of many solids could overlap a new one by more than a tolerance.

`simcore.core.overlap` answers for one pair, exactly; asked of every pair, a scene of a few thousand fuel objects and
primitives took about a minute to read (the 6.0b PR (2) review, F2 and F3). Each solid lies inside its axis-aligned box,
and a solid shrunk by half the tolerance lies inside its box shrunk by as much, so two solids can overlap by more than
the tolerance only if their boxes, each shrunk by half of it, share an interior point. That is one vectorised test
over every box at once; the exact test then runs on those that pass. The answer is the exact test's, unchanged: the
box test only skips pairs the exact test would clear. Few pass for disjoint, catalogue-sized fuel; a scene can make
every pair pass (rods and boxes in the corners of each other's squares: 16.8 M exact tests, about 95 s, at the caps;
B94, the delta review's Fd1).

Integers throughout (µm), so it is the same on every machine. An index is immutable: `with_solid` returns a new one.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import numpy.typing as npt

from simcore.core.overlap import Box, Solid, overlaps

Bounds = tuple[tuple[int, int, int], tuple[int, int, int]]


def bounds_of(s: Solid) -> Bounds:
    """``s``'s axis-aligned box, ``(lo, hi)`` in µm."""
    if isinstance(s, Box):
        (a, b), (c, d), (e, f) = s.spans
        return (a, c, e), (b, d, f)
    lo, hi = [0, 0, 0], [0, 0, 0]
    lo[s.axis], hi[s.axis] = s.span
    for i, centre in zip((i for i in range(3) if i != s.axis), s.centre, strict=True):
        lo[i], hi[i] = centre - s.radius, centre + s.radius
    return (lo[0], lo[1], lo[2]), (hi[0], hi[1], hi[2])


class OverlapIndex:
    """Solids in the order they were added, and their boxes as one ``(n, 6)`` integer array (lo then hi)."""

    __slots__ = ("_boxes", "_solids")

    def __init__(self, solids: Iterable[Solid] = (), boxes: npt.NDArray[np.int64] | None = None) -> None:
        """``boxes``, when given, are ``solids``' boxes already made (`with_solid`'s); otherwise they are made here."""
        self._solids = tuple(solids)
        if boxes is None:
            rows = [(*lo, *hi) for lo, hi in map(bounds_of, self._solids)]
            boxes = np.array(rows, dtype=np.int64).reshape(len(rows), 6)
        self._boxes = boxes

    def __len__(self) -> int:
        return len(self._solids)

    def with_solid(self, s: Solid) -> OverlapIndex:
        """This index with ``s`` added last."""
        lo, hi = bounds_of(s)
        return OverlapIndex((*self._solids, s), np.concatenate([self._boxes, np.array([[*lo, *hi]], dtype=np.int64)]))

    def first_overlap(self, s: Solid, *, tol_um: int) -> int | None:
        """The position of the first solid ``s`` overlaps by more than ``tol_um`` (the exact test's answer), or None."""
        if tol_um < 0 or tol_um % 2:
            raise ValueError(f"the tolerance must be a non-negative even number of µm, got {tol_um!r}")
        lo, hi = bounds_of(s)
        half = tol_um // 2
        a_lo = np.array(lo, dtype=np.int64) + half
        a_hi = np.array(hi, dtype=np.int64) - half
        b_lo, b_hi = self._boxes[:, :3] + half, self._boxes[:, 3:] - half
        near = np.all((b_lo < a_hi) & (a_lo < b_hi), axis=1)
        for i in np.flatnonzero(near):
            if overlaps(s, self._solids[i], tol_um=tol_um):
                return int(i)
        return None
