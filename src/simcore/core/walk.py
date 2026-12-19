"""Movement in integers (`tile_and_client.md` §2.3, its owner; `bodies.md` §3.2, §5.2): the one blocked predicate,
sliding, a moving body's step, resting an item, the walk grid, A\\* and path pruning.

Everything is integer millimetres, so a replay can't drift and two machines agree on every decision; the only float is
none. Cells are half-open, [i·dx, (i+1)·dx), so a point on a cell face belongs to the cell on its positive side. The
functions here are pure: they take a `Solids` (the solid truth cells at one moment) and plain integers, never a body,
so the planner, the motion step and an item's rest share them.

**ANALOG** (O163, lesson 66): A\\* plans over the true walk grid, which an NPC can't know; no test of NPC memory reads a
route it chose until it plans only over places the NPC knows (OD-C17).
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

FOOT_CLEARANCE_MM = 50  # the predicate's band starts 50 mm above the feet, so a body stands on a floor (tile §2.3)
WALK_MM = 100  # the walk grid's node spacing: 0.1 m at every truth grid (tile §2.3)
NEAREST_MM = 300  # a blocked target's stand-in: the nearest free node within 0.3 m (EX-S6)
SAMPLE_MM = 50  # pruning samples a segment at most this far apart (EX-S6)
STRAIGHT, DIAGONAL = 10, 14  # octile costs (tile §2.3)
# The navigation constants a log's header digests (boundaries.md §6.3's "navigation constants", tile WT-S3).
NAVIGATION = {
    "foot_clearance_mm": FOOT_CLEARANCE_MM, "walk_mm": WALK_MM, "nearest_mm": NEAREST_MM, "sample_mm": SAMPLE_MM,
    "straight": STRAIGHT, "diagonal": DIAGONAL, "dir_scale": 1000,
}  # fmt: skip

Point2 = tuple[int, int]


@dataclass(frozen=True)
class Cylinder:
    """A body's collision cylinder in whole mm: its archetype's radius and its posture's height (bodies.md §3.2)."""

    radius: int
    height: int


@dataclass(frozen=True)
class Solids:
    """The solid truth cells at one moment, as whole millimetres: ``solid[i, j, k]``, its spacing and the extent.
    ``below[i, j, k]`` counts the solid cells under k in column (i, j), so a band's test is two lookups."""

    solid: npt.NDArray[np.bool_]
    dx_mm: int
    extent_mm: tuple[int, int, int]
    below: npt.NDArray[np.int32]

    @classmethod
    def of(cls, solid: npt.NDArray[np.bool_], dx_um: int) -> Solids:
        if dx_um % 1000:  # every verification grid is whole millimetres: 0.2, 0.1, 0.05 m
            raise ValueError(f"a walk needs a grid spacing in whole millimetres, got {dx_um} um")
        dx = dx_um // 1000
        counts = np.zeros((*solid.shape[:2], solid.shape[2] + 1), dtype=np.int32)
        np.cumsum(solid, axis=2, out=counts[:, :, 1:])
        nx, ny, nz = solid.shape
        return cls(solid, dx, (nx * dx, ny * dx, nz * dx), counts)

    def band_solid(self, i: int, j: int, z_lo: int, z_hi: int) -> bool:
        """Whether column (i, j) has a solid cell overlapping the open band (z_lo, z_hi) in mm."""
        k_lo = max(z_lo // self.dx_mm, 0)
        k_hi = min(-(-z_hi // self.dx_mm), self.solid.shape[2])  # the cells with k·dx < z_hi
        return bool(k_hi > k_lo and self.below[i, j, k_hi] - self.below[i, j, k_lo] > 0)


def blocked(s: Solids, at: tuple[int, int, int], c: Cylinder) -> bool:
    """tile §2.3's one predicate: the cylinder ``c`` standing at ``at`` leaves the extent less its radius, or overlaps
    a solid truth cell in [z + 50 mm, z + height] (disc against square, in integers)."""
    (x, y, z), radius = at, c.radius
    ex, ey, _ = s.extent_mm
    if x < radius or y < radius or x > ex - radius or y > ey - radius:
        return True
    d = s.dx_mm
    for i in range((x - radius) // d, (x + radius) // d + 1):
        cx = min(max(x, i * d), (i + 1) * d)  # the square's nearest point to the centre
        for j in range((y - radius) // d, (y + radius) // d + 1):
            cy = min(max(y, j * d), (j + 1) * d)
            near = (cx - x) ** 2 + (cy - y) ** 2 < radius * radius
            if near and s.band_solid(i, j, z + FOOT_CLEARANCE_MM, z + c.height):
                return True
    return False


def step_of(dx: int, dy: int, step: int) -> Point2:
    """The step of length ``step`` along (dx, dy), not both zero, by tile §2.3's normalisation: canonicalise to the
    larger component 1000 (rounded half up), n = isqrt((dx'² + dy'²)·10⁶), step_i = sign·(step·|d'_i|·1000 // n)."""
    m = max(abs(dx), abs(dy))
    cx, cy = ((2000 * abs(d) + m) // (2 * m) * (1 if d >= 0 else -1) for d in (dx, dy))
    n = math.isqrt((cx * cx + cy * cy) * 10**6)
    return tuple(step * abs(c) * 1000 // n * (1 if c >= 0 else -1) for c in (cx, cy))  # type: ignore[return-value]


def slide(s: Solids, pos: tuple[int, int, int], move: Point2, c: Cylinder) -> tuple[int, int, int]:
    """Sliding (tile §2.3): the full step, else its x part, else its y part, else stay; each candidate passes the
    predicate. Every posture's step is below the radius, so no step tunnels through a cell."""
    x, y, z = pos
    for mx, my in (move, (move[0], 0), (0, move[1])):
        if (mx, my) != (0, 0) and not blocked(s, (x + mx, y + my, z), c):
            return x + mx, y + my, z
    return pos


def rest_z(s: Solids, x: int, y: int, z: int) -> int:
    """Where an item at (x, y, z) rests (bodies.md §5.2): on the top face of the first solid truth cell below it in
    its column, or on the extent's floor. A point on a cell face belongs to the cell above it, so an item resting on a
    face rests there again (re-resting is idempotent)."""
    d, (nx, ny, nz) = s.dx_mm, s.solid.shape
    i, j = min(max(x // d, 0), nx - 1), min(max(y // d, 0), ny - 1)
    for k in range(min(z // d, nz) - 1, -1, -1):
        if s.solid[i, j, k]:
            return (k + 1) * d
    return 0


# -- the walk grid and A* ---------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class WalkGrid:
    """A posture's 2-D walk grid at one floor height (tile §2.3): node (i, j) at ((i + ½)·100, (j + ½)·100) mm is free
    iff the blocked predicate is false there."""

    free: npt.NDArray[np.bool_]

    @classmethod
    def build(cls, s: Solids, z: int, c: Cylinder) -> WalkGrid:
        ex, ey, _ = s.extent_mm
        nx, ny = ex // WALK_MM, ey // WALK_MM
        free = np.zeros((nx, ny), dtype=np.bool_)
        for i in range(nx):
            for j in range(ny):
                free[i, j] = not blocked(s, (*centre((i, j)), z), c)
        return cls(free)

    def node_of(self, x: int, y: int) -> Point2:
        nx, ny = self.free.shape
        return min(max(x // WALK_MM, 0), nx - 1), min(max(y // WALK_MM, 0), ny - 1)

    def nearest_free(self, x: int, y: int) -> Point2 | None:
        """The free node whose centre is nearest (x, y) within 0.3 m, ties by (distance², j, i); None if none."""
        found: list[tuple[int, int, int]] = []
        reach = NEAREST_MM // WALK_MM + 1
        ci, cj = self.node_of(x, y)
        for i in range(ci - reach, ci + reach + 1):
            for j in range(cj - reach, cj + reach + 1):
                if 0 <= i < self.free.shape[0] and 0 <= j < self.free.shape[1] and self.free[i, j]:
                    px, py = centre((i, j))
                    d2 = (px - x) ** 2 + (py - y) ** 2
                    if d2 <= NEAREST_MM * NEAREST_MM:
                        found.append((d2, j, i))
        return None if not found else (min(found)[2], min(found)[1])

    def astar(self, start: Point2, goal: Point2) -> list[Point2] | None:
        """The shortest 8-connected path from ``start`` to ``goal`` (octile 10/14, no corner cutting), ties by
        (f, h, j, i), expanding at most every node once; None if there is none. ``start`` may be a blocked node: a
        body stands where its exact point is free, which its node's centre need not be."""
        nx, ny = self.free.shape
        best = {start: 0}
        came: dict[Point2, Point2] = {}
        heap = [(octile(start, goal), octile(start, goal), start[1], start[0])]
        done: set[Point2] = set()
        while heap:
            _, _, j, i = heapq.heappop(heap)
            node = (i, j)
            if node == goal:
                return _walk_back(came, node)
            if node in done:
                continue
            done.add(node)
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                n = (i + di, j + dj)
                if not (0 <= n[0] < nx and 0 <= n[1] < ny and self.free[n]) or n in done:
                    continue
                if di and dj and not (self.free[i + di, j] and self.free[i, j + dj]):  # no corner cutting
                    continue
                g = best[node] + (DIAGONAL if di and dj else STRAIGHT)
                if g < best.get(n, g + 1):
                    best[n], came[n] = g, node
                    h = octile(n, goal)
                    heapq.heappush(heap, (g + h, h, n[1], n[0]))
        return None


def centre(node: Point2) -> Point2:
    return node[0] * WALK_MM + WALK_MM // 2, node[1] * WALK_MM + WALK_MM // 2


def octile(a: Point2, b: Point2) -> int:
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return STRAIGHT * max(dx, dy) + (DIAGONAL - STRAIGHT) * min(dx, dy)


def _walk_back(came: dict[Point2, Point2], node: Point2) -> list[Point2]:
    path = [node]
    while node in came:
        node = came[node]
        path.append(node)
    return path[::-1]


def clear(s: Solids, a: Point2, b: Point2, z: int, c: Cylinder) -> bool:
    """Whether the segment from ``a`` to ``b`` passes the predicate, sampled at most 50 mm apart, ends included."""
    length = math.isqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)
    n = max(1, -(-length // SAMPLE_MM))
    return all(
        not blocked(s, (a[0] + (b[0] - a[0]) * k // n, a[1] + (b[1] - a[1]) * k // n, z), c) for k in range(n + 1)
    )


def pruned(s: Solids, start: Point2, waypoints: list[Point2], z: int, c: Cylinder) -> tuple[Point2, ...]:
    """The waypoints after pruning (EX-S6): from each kept point, the farthest later waypoint whose segment is clear.
    The next waypoint is always kept, so a path never skips a step that isn't clear."""
    kept, here, rest = [], start, list(waypoints)
    while rest:
        far = next((n for n in range(len(rest) - 1, 0, -1) if clear(s, here, rest[n], z, c)), 0)
        here = rest[far]
        kept.append(here)
        rest = rest[far + 1 :]
    return tuple(kept)
