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
PRUNE_AHEAD = 16  # pruning tries at most this many later waypoints from each kept point (O224 R7: linear cost)
STRAIGHT, DIAGONAL = 10, 14  # octile costs (tile §2.3)
# The walk grid's eight legs, in A*'s expansion order: a leg's index is its row in `WalkGrid.legs`.
LEGS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
# The navigation constants a log's header digests (boundaries.md §6.3's "navigation constants", tile WT-S3).
NAVIGATION = {
    "foot_clearance_mm": FOOT_CLEARANCE_MM, "walk_mm": WALK_MM, "nearest_mm": NEAREST_MM,
    "prune_ahead": PRUNE_AHEAD, "straight": STRAIGHT, "diagonal": DIAGONAL, "dir_scale": 1000,
}  # fmt: skip

Point2 = tuple[int, int]
Ints = npt.NDArray[np.int64]


@dataclass
class WalkTally:
    """Planning's work, counted (sim_core.md §10, B5): cumulative over a run; the simulation reads it before and after
    a tick. ``planning()`` is what a tick's `WorkCounters` carry: it depends on the state alone, so a replay or a
    restored run counts the same. ``grid_builds`` depends on what the caches held, so it stays out of them (a restored
    run starts with none) and is read here: a steady walk builds no grid, a topology change one per posture height."""

    grid_builds: int = 0
    grid_points: int = 0  # points the walk grids' builds judged walkable or not: cache-dependent, as builds are
    plans: int = 0
    astar_nodes: int = 0  # nodes A\* expanded
    clear_calls: int = 0  # segments pruning tested

    def planning(self) -> dict[str, int]:
        return {"astar_nodes": self.astar_nodes, "clear_calls": self.clear_calls, "plans": self.plans}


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
        k_lo, k_hi = self._band(z_lo, z_hi)
        return bool(k_hi > k_lo and self.below[i, j, k_hi] - self.below[i, j, k_lo] > 0)

    def band_columns(self, z_lo: int, z_hi: int) -> npt.NDArray[np.bool_]:
        """`band_solid` for every column at once: ``[i, j]`` is whether column (i, j) has a solid cell in the band."""
        k_lo, k_hi = self._band(z_lo, z_hi)
        if k_hi <= k_lo:
            return np.zeros(self.solid.shape[:2], dtype=np.bool_)
        found: npt.NDArray[np.bool_] = self.below[:, :, k_hi] - self.below[:, :, k_lo] > 0
        return found

    def floor_columns(self, z: int) -> npt.NDArray[np.int64]:
        """`rest_z` for every column at once: ``[i, j]`` is the top of the highest solid cell at or below the cell
        holding height ``z`` in column (i, j), or 0."""
        k = min(z // self.dx_mm, self.solid.shape[2] - 1)
        under = self.solid[:, :, k::-1]
        found = under.any(axis=2)
        tops: npt.NDArray[np.int64] = np.where(found, (k + 1 - under.argmax(axis=2)) * self.dx_mm, 0)
        return tops

    def _band(self, z_lo: int, z_hi: int) -> tuple[int, int]:
        """The cells a band (z_lo, z_hi) overlaps, [k_lo, k_hi): those with k·dx < z_hi and (k + 1)·dx > z_lo."""
        return max(z_lo // self.dx_mm, 0), min(-(-z_hi // self.dx_mm), self.solid.shape[2])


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


def blocked_at(s: Solids, xs: Ints, ys: Ints, z: int, c: Cylinder) -> npt.NDArray[np.bool_]:
    """`blocked` at many points of one height at once, the same integer decision: the extent test, then each square
    the disc can touch (a fixed window of them about every point), its nearest point against the radius, and the
    band's column mask."""
    r, d = c.radius, s.dx_mm
    ex, ey, _ = s.extent_mm
    columns = s.band_columns(z + FOOT_CLEARANCE_MM, z + c.height)
    nx, ny = columns.shape
    out: npt.NDArray[np.bool_] = (xs < r) | (ys < r) | (xs > ex - r) | (ys > ey - r)
    i0, j0 = (xs - r) // d, (ys - r) // d
    # (x + r)//d - (x - r)//d <= 2r//d + 1, so this window holds every square the disc touches; a square past
    # (x + r)//d starts more than r away, and the disc test below leaves it out.
    window = 2 * r // d + 2
    for a in range(window):
        i = i0 + a
        cx = np.minimum(np.maximum(xs, i * d), (i + 1) * d)
        for b in range(window):
            j = j0 + b
            cy = np.minimum(np.maximum(ys, j * d), (j + 1) * d)
            inside = (i >= 0) & (i < nx) & (j >= 0) & (j < ny)
            near = inside & ((cx - xs) ** 2 + (cy - ys) ** 2 < r * r)
            out |= near & columns[np.clip(i, 0, nx - 1), np.clip(j, 0, ny - 1)]
    return out


def step_of(dx: int, dy: int, step: int) -> Point2:
    """The step of length ``step`` along (dx, dy), not both zero, by tile §2.3's normalisation: canonicalise to the
    larger component 1000 (rounded half up), n = isqrt((dx'² + dy'²)·10⁶), step_i = sign·(step·|d'_i|·1000 // n)."""
    m = max(abs(dx), abs(dy))
    cx, cy = ((2000 * abs(d) + m) // (2 * m) * (1 if d >= 0 else -1) for d in (dx, dy))
    n = math.isqrt((cx * cx + cy * cy) * 10**6)
    return tuple(step * abs(c) * 1000 // n * (1 if c >= 0 else -1) for c in (cx, cy))  # type: ignore[return-value]


def footfall(at: Point2, to: Point2, stride: int) -> Point2:
    """Where a body walking from ``at`` toward ``to`` puts its next foot (tile §2.3): on ``to`` when it is within one
    stride, else one stride along, re-aimed from ``at`` (`step_of`). The motion step walks by it and the planner checks
    by it, so a plan clears exactly the positions its walk stands on: 50 mm samples along a segment straddled a 32 mm
    unsupported stretch of a crater's rim at 0.05 m that a footfall then landed on (5b PR 3, owner 2026-12-21)."""
    dx, dy = to[0] - at[0], to[1] - at[1]
    if math.isqrt(dx * dx + dy * dy) <= stride:
        return to
    sx, sy = step_of(dx, dy, stride)
    return at[0] + sx, at[1] + sy


def footfalls(a: Point2, b: Point2, stride: int) -> list[Point2]:
    """Every footfall walking from ``a`` to ``b``, ``b`` last; none when they are one point. A stride of at least
    2 mm (the archetype's least step, `spec.MIN_STEP_MM`) puts each nearer ``b`` than the last, so the walk ends; a
    footfall that stays put is an engine error and raises, never loops."""
    steps, here = [], a
    while here != b:
        there = footfall(here, b, stride)
        if there == here:
            raise ValueError(f"a stride of {stride} mm makes no progress from {here} toward {b}")
        here = there
        steps.append(here)
    return steps


def slide(s: Solids, pos: tuple[int, int, int], move: Point2, c: Cylinder) -> tuple[int, int, int]:
    """Sliding (tile §2.3): the full step, else its x part, else its y part, else stay; each candidate passes the
    predicate. Every posture's step is below the radius, so no step tunnels through a cell."""
    x, y, z = pos
    for mx, my in (move, (move[0], 0), (0, move[1])):
        if (mx, my) != (0, 0) and not blocked(s, (x + mx, y + my, z), c):
            return x + mx, y + my, z
    return pos


def open_point(s: Solids, at: tuple[int, int, int]) -> bool:
    """Whether ``at`` is open space an item may occupy: inside the extent and not in a solid truth cell (a point on a
    cell face belongs to the cell above it, as in `rest_z`)."""
    if not all(0 <= c < e for c, e in zip(at, s.extent_mm, strict=True)):
        return False
    x, y, z = at
    return not s.solid[x // s.dx_mm, y // s.dx_mm, z // s.dx_mm]


def rest_z(s: Solids, x: int, y: int, z: int) -> int:
    """Where an item at (x, y, z) rests (bodies.md §5.2): on the top face of the first solid truth cell at or below it
    in its column, starting with the cell that holds the point (delta 2 Physics B1: skipping it sank a point inside a
    solid cell to that cell's bottom), or on the extent's floor. A point on a cell face belongs to the cell above it,
    so an item resting on a face rests there again (re-resting is idempotent)."""
    d, (nx, ny, nz) = s.dx_mm, s.solid.shape
    i, j = min(max(x // d, 0), nx - 1), min(max(y // d, 0), ny - 1)
    for k in range(min(z // d, nz - 1), -1, -1):
        if s.solid[i, j, k]:
            return (k + 1) * d
    return 0


def support_z(s: Solids, x: int, y: int, z: int, radius: int) -> int:
    """Where a body standing at (x, y, z) rests (O237 R1): on the highest support under its disc, each square the
    disc touches (`blocked`'s disc against square) resting a point by `rest_z`'s rule. A pit narrower than the disc
    leaves it standing on the pit's rim; feet inside a solid cell rise to its top, at most the 50 mm foot clearance
    for a body the predicate lets stand there."""
    d = s.dx_mm
    best = 0
    for i in range((x - radius) // d, (x + radius) // d + 1):
        cx = min(max(x, i * d), (i + 1) * d)
        for j in range((y - radius) // d, (y + radius) // d + 1):
            cy = min(max(y, j * d), (j + 1) * d)
            if (cx - x) ** 2 + (cy - y) ** 2 < radius * radius:
                best = max(best, rest_z(s, i * d, j * d, z))
    return best


def walkable(s: Solids, at: tuple[int, int, int], c: Cylinder) -> bool:
    """Where a plan may take a body at height z (delta 2 Physics S2, owner 2026-12-19): the predicate is false there
    and its disc has support no more than the 50 mm foot clearance below z, a drop it could step back up from. A plan
    never walks a body into a hole it can't leave."""
    x, y, z = at
    return not blocked(s, at, c) and support_z(s, x, y, z, c.radius) >= z - FOOT_CLEARANCE_MM


def supported_at(s: Solids, xs: Ints, ys: Ints, z: int, radius: int) -> npt.NDArray[np.bool_]:
    """`walkable`'s support half at many points at once: the highest `floor_columns` top among the squares each disc
    touches (`blocked_at`'s window and disc test) is no more than the foot clearance below z."""
    d = s.dx_mm
    tops = s.floor_columns(z)
    nx, ny = tops.shape
    best: npt.NDArray[np.int64] = np.zeros(xs.shape, dtype=np.int64)
    i0, j0, window = (xs - radius) // d, (ys - radius) // d, 2 * radius // d + 2
    for a in range(window):
        i = i0 + a
        cx = np.minimum(np.maximum(xs, i * d), (i + 1) * d)
        for b in range(window):
            j = j0 + b
            cy = np.minimum(np.maximum(ys, j * d), (j + 1) * d)
            near = (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & ((cx - xs) ** 2 + (cy - ys) ** 2 < radius * radius)
            best = np.where(near, np.maximum(best, tops[np.clip(i, 0, nx - 1), np.clip(j, 0, ny - 1)]), best)
    supported: npt.NDArray[np.bool_] = best >= z - FOOT_CLEARANCE_MM
    return supported


# -- the walk grid and A* ---------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class WalkGrid:
    """A posture's 2-D walk grid at one floor height and stride (tile §2.3): node (i, j) at ((i + ½)·100,
    (j + ½)·100) mm is free iff it is `walkable` there: the blocked predicate is false and the disc has support within
    the foot clearance. ``legs[k, i, j]`` is whether the neighbour along `LEGS`' k-th leg is inside the grid and
    free and every footfall short of it is walkable: a leg longer than the stride (a diagonal at any posture, every leg
    crouched) stands between nodes. A leg toward a node not free is False: the search never takes one."""

    free: npt.NDArray[np.bool_]
    legs: npt.NDArray[np.bool_]

    @classmethod
    def build(cls, s: Solids, z: int, c: Cylinder, *, stride: int, tally: WalkTally) -> WalkGrid:
        """Every node's centre, and every leg's footfalls between nodes, through `blocked_at` and `supported_at`,
        vectorised: the grid `walkable` gives node by node and footfall by footfall. A leg's footfalls are the same
        offsets from every node (`footfall` depends on the difference alone). Only a leg toward a free node is judged
        (none other is read), and all of them in one call: a call per footfall made a crouched build 6x slower (PR 3a's
        review, Performance SF-1). A leg toward a blocked node or past the grid is False."""
        ex, ey, _ = s.extent_mm
        ii, jj = np.meshgrid(np.arange(ex // WALK_MM), np.arange(ey // WALK_MM), indexing="ij")
        xs, ys = ii * WALK_MM + WALK_MM // 2, jj * WALK_MM + WALK_MM // 2
        tally.grid_builds += 1
        free = _walkable_points(s, xs, ys, z, c, tally=tally)
        legs = np.zeros((len(LEGS), *xs.shape), dtype=np.bool_)
        # A leg is read only toward a free node (`astar`), so only those legs' footfalls are judged: one flat batch.
        nodes, points = [], []
        for k, (di, dj) in enumerate(LEGS):
            at = np.nonzero(_toward(free, di, dj))
            steps = footfalls((0, 0), (di * WALK_MM, dj * WALK_MM), stride)[:-1]
            nodes.append((k, at, len(steps)))
            points += [(xs[at] + ox, ys[at] + oy) for ox, oy in steps]
        if points:
            x, y = np.concatenate([p[0] for p in points]), np.concatenate([p[1] for p in points])
            ok = _walkable_points(s, x, y, z, c, tally=tally)
        start = 0
        for k, at, n in nodes:
            size = len(at[0])
            legs[k][at] = ok[start : start + n * size].reshape(n, size).all(axis=0) if n else True
            start += n * size
        return cls(free, legs)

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

    def astar(self, start: Point2, goal: Point2, *, tally: WalkTally) -> list[Point2] | None:
        """The shortest 8-connected path from ``start`` to ``goal`` (octile 10/14, no corner cutting), ties by
        (f, h, j, i), expanding at most every node once; None if there is none. ``start`` may be a blocked node: a
        body stands where its exact point is free, which its node's centre need not be. Each node is expanded at most
        once, so a search costs at most the grid's nodes (tile §2.3's cap: 4,800 on the alley's grid)."""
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
            tally.astar_nodes += 1
            for k, (di, dj) in enumerate(LEGS):
                n = (i + di, j + dj)
                if not (0 <= n[0] < nx and 0 <= n[1] < ny and self.free[n] and self.legs[k, i, j]) or n in done:
                    continue
                if di and dj and not (self.free[i + di, j] and self.free[i, j + dj]):  # no corner cutting
                    continue
                g = best[node] + (DIAGONAL if di and dj else STRAIGHT)
                if g < best.get(n, g + 1):
                    best[n], came[n] = g, node
                    h = octile(n, goal)
                    heapq.heappush(heap, (g + h, h, n[1], n[0]))
        return None


def _toward(free: npt.NDArray[np.bool_], di: int, dj: int) -> npt.NDArray[np.bool_]:
    """Per node, whether its neighbour (i + di, j + dj) is inside the grid and free."""
    out = np.zeros_like(free)
    ni, nj = free.shape
    out[max(-di, 0) : ni - max(di, 0), max(-dj, 0) : nj - max(dj, 0)] = free[
        max(di, 0) : ni + min(di, 0) or None, max(dj, 0) : nj + min(dj, 0) or None
    ]
    return out


def _walkable_points(s: Solids, x: Ints, y: Ints, z: int, c: Cylinder, *, tally: WalkTally) -> npt.NDArray[np.bool_]:
    """`walkable` at many points of one height: not blocked, and supported, the support judged only where the body
    fits (the same decision, at a fraction of the cost). Each point is counted here, where it is judged, so no
    evaluation escapes the tally (delta Performance NIT 1)."""
    tally.grid_points += x.size
    out = ~blocked_at(s, x, y, z, c)
    fits = np.nonzero(out)
    out[fits] = supported_at(s, x[fits], y[fits], z, c.radius)
    return out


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


def clear(s: Solids, a: Point2, b: Point2, z: int, c: Cylinder, *, stride: int, tally: WalkTally) -> bool:
    """Whether a body walking from ``a`` to ``b`` at ``stride`` stands only where it is `walkable`: each `footfall`,
    ``b`` included, the very positions the motion step will check."""
    tally.clear_calls += 1
    return all(walkable(s, (x, y, z), c) for x, y in footfalls(a, b, stride))


def pruned(
    s: Solids, start: Point2, waypoints: list[Point2], z: int, c: Cylinder, *, stride: int, tally: WalkTally
) -> tuple[Point2, ...]:
    """The waypoints after pruning (EX-S6, bounded by O224 R7): from each kept point, the farthest of the next
    `PRUNE_AHEAD` waypoints whose segment is clear, so a plan tests at most 16 segments per waypoint. The next
    waypoint is kept when none is clear: between node centres the grid's legs cleared it, but the first leg, from the
    body's own position, and the last, into a target off a node, are left to the motion step, which checks each
    footfall and replans (PR 3a's review, Physics N1: no probe found such a plan)."""
    kept, here, rest = [], start, list(waypoints)
    while rest:
        ahead = min(len(rest) - 1, PRUNE_AHEAD)
        far = next((n for n in range(ahead, 0, -1) if clear(s, here, rest[n], z, c, stride=stride, tally=tally)), 0)
        here = rest[far]
        kept.append(here)
        rest = rest[far + 1 :]
    return tuple(kept)
