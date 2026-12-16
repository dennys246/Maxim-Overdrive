"""Radiation's line of sight (plan §3.3, R3 and R5): one ray per source and target through the cells.

A fire's radiation reaches a target only if the straight segment between them crosses no cell that stops it. The
segment is walked cell by cell with the voxel traversal of Amanatides and Woo ("A fast voxel traversal algorithm for
ray tracing", 1987): from the cell holding the start, step each time into whichever neighbour the segment enters
next (the axis whose next cell boundary it reaches first), so every cell the segment passes through is visited once
and no cell it misses is. A segment through an exact cell edge or corner is judged by the cells on one side of it,
the lowest axis first, so the walk is deterministic.

Each cell's material says whether it passes: only the materials in ``PASSING`` do. Glass does not, for now (R5): the
window is drawn transparent and is opaque to the ray. The source's and the target's own cells never block, since the
ray starts inside the burning object and ends on the target's face. A target with nothing in between sees exactly
the open-air value, which the fire's point-source law gives unchanged.
"""

from __future__ import annotations

import math
from collections.abc import Iterator

import numpy as np
import numpy.typing as npt

Point = tuple[float, float, float]
Cell = tuple[int, int, int]

PASSING = ("air",)  # materials a ray passes through; glass is not one, for now (R5)


def _cell(p: Point, dx: float, shape: tuple[int, int, int]) -> list[int]:
    return [min(max(math.floor(c / dx), 0), n - 1) for c, n in zip(p, shape, strict=True)]


def cells_on_segment(a: Point, b: Point, dx: float, shape: tuple[int, int, int]) -> Iterator[Cell]:
    """Every cell the segment from ``a`` to ``b`` passes through, in order from ``a``'s, ``b``'s last, each a face
    neighbour of the one before."""
    at, end = _cell(a, dx, shape), _cell(b, dx, shape)
    steps, t_next, t_delta = [0, 0, 0], [math.inf] * 3, [math.inf] * 3
    for axis in range(3):
        d = b[axis] - a[axis]
        if d > 0.0:
            steps[axis], t_next[axis] = 1, ((at[axis] + 1) * dx - a[axis]) / d
        elif d < 0.0:
            steps[axis], t_next[axis] = -1, (at[axis] * dx - a[axis]) / d
        if d != 0.0:
            t_delta[axis] = dx / abs(d)
    yield (at[0], at[1], at[2])
    # The end cell decides where the walk stops, by the same floor as the start's: exactly as many steps as cells
    # between them, each along an axis that still has cells to cross. A crossing parameter that rounds a hair past
    # 1 (1.6 m on a 0.2 m grid) can't stop the walk short of the end's cell, nor one rounding under step past it.
    left = [abs(e - s) for s, e in zip(at, end, strict=True)]
    for _ in range(sum(left)):
        axis = min((i for i in range(3) if left[i]), key=lambda i: t_next[i])
        left[axis] -= 1
        at[axis] += steps[axis]
        t_next[axis] += t_delta[axis]
        yield (at[0], at[1], at[2])


def clear(
    material: npt.NDArray[np.generic],
    region_id: npt.NDArray[np.generic],
    dx: float,
    a: Point,
    b: Point,
    *,
    passing: frozenset[int],
    own: frozenset[int],
) -> bool:
    """Whether radiation from ``a`` reaches ``b``: no cell on the segment is of a material outside ``passing``,
    unless it belongs to one of the regions in ``own`` (the source's and the target's)."""
    shape = (material.shape[0], material.shape[1], material.shape[2])
    for cell in cells_on_segment(a, b, dx, shape):
        if int(material[cell]) not in passing and int(region_id[cell]) not in own:
            return False
    return True
