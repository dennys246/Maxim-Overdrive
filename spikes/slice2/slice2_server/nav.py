"""How the vendor gets somewhere: a distance field over the alley's floor, followed downhill (O199).

Session 1's vendor steered in a straight line at its goal and stood pinned against the dumpster for over 100 s while
the fire burned (``playtests.md``). Steering straight is the simplest thing that moves; it has no idea of obstacles.

This is the usual next step in games, a *flow field*. The floor is a grid, one square per cell of the world
(0.2 m). A square is *standable* when the body's upright cylinder, stood at its centre, touches nothing solid:
``body.blocked``'s test, evaluated at every centre at once, so the field never sends the body somewhere collision
would stop it. Dijkstra's algorithm then spreads outward from the goal's squares over the standable ones, writing
each square's cost to reach the goal; moving to the cheapest neighbour from anywhere walks a shortest route, around
any obstacle, without a path per walker. Steps cost 10 straight and 14 diagonal (whole numbers, so the field is the
same bit for bit on every run), and a diagonal step never cuts a corner. Squares within ``Danger.within_m`` of a
burning fire cost ``Danger.steps`` straight steps more to enter, so the route goes around a fire when there is a way.
Both are the vendor's tunables (``npc.yaml``), so a session's log carries them and replays on them.

The steering aims as far down the field as the body can walk in a straight line, checked with collision's own test,
so it walks lines instead of a staircase and never aims across a corner it would catch on.

The floor and its fields are recomputed only when their inputs change: a solid at the body's height (something burns
away or breaks), the goal, or the danger. A field is a few thousand integer steps on the 12 m by 4 m alley.
"""

from __future__ import annotations

import heapq
import math
from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

from slice2_server.body import BodyParams, Cells, Mask, blocked

Square = tuple[int, int]
Rect = tuple[float, float, float, float]  # x0, y0, x1, y1 in metres: a fire's footprint
STEPS = ((1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10), (1, 1, 14), (1, -1, 14), (-1, 1, 14), (-1, -1, 14))
LOOKAHEAD = 6  # squares down the field the steering tries to aim straight at, to walk lines instead of a staircase
UNREACHED = -1


def standable(cells: Cells, feet_z: float, p: BodyParams) -> Mask:
    """Each square whose centre the body could stand on: ``body.blocked`` itself at every centre, so the field and
    collision never disagree (a radius of 1.5 squares puts some centres exactly touching a wall, where only the same
    arithmetic gives the same answer)."""
    nx, ny, _ = cells.solid.shape
    free = np.zeros((nx, ny), dtype=np.bool_)
    for i in range(nx):
        for j in range(ny):
            free[i, j] = not blocked(cells, (i + 0.5) * cells.dx, (j + 0.5) * cells.dx, feet_z, p)
    return free


def _columns(cells: Cells, feet_z: float, p: BodyParams) -> Mask:
    """Which columns hold a solid between the body's step and its head: all the floor depends on."""
    dx = cells.dx
    k0 = max(0, math.floor((feet_z + p.step_clearance_m) / dx))
    k1 = min(cells.solid.shape[2], math.ceil((feet_z + p.height_m) / dx))
    return cells.solid[:, :, k0:k1].any(axis=2)  # type: ignore[no-any-return]


def _diagonal_ok(free: list[list[bool]], i: int, j: int, di: int, dj: int) -> bool:
    return di == 0 or dj == 0 or (free[i + di][j] and free[i][j + dj])


STRAIGHT = 10  # a straight step's cost; a diagonal's is 14, about its length, both in STEPS


@dataclass(frozen=True)
class Danger:
    """The burning fires a route keeps off: their footprints, how far off, and what entering a square that near costs,
    in straight steps."""

    fires: tuple[Rect, ...]
    within_m: float
    steps: int


def distances(free: Mask, goals: Iterable[Square], hot: list[list[bool]], extra: int) -> list[list[int]]:
    """Each square's cost to reach the nearest goal square, or ``UNREACHED``: Dijkstra from the goals outward,
    each step into a ``hot`` square dearer by ``extra``."""
    nx, ny = free.shape
    ok = free.tolist()
    cost = [[UNREACHED] * ny for _ in range(nx)]
    heap = [(0, i, j) for i, j in sorted(set(goals)) if ok[i][j]]
    for _, i, j in heap:
        cost[i][j] = 0
    while heap:
        d, i, j = heapq.heappop(heap)
        if d > cost[i][j]:
            continue
        for di, dj, step in STEPS:
            ni, nj = i + di, j + dj
            if 0 <= ni < nx and 0 <= nj < ny and ok[ni][nj] and _diagonal_ok(ok, i, j, di, dj):
                nd = d + step + (extra if hot[ni][nj] else 0)
                if cost[ni][nj] == UNREACHED or nd < cost[ni][nj]:
                    cost[ni][nj] = nd
                    heapq.heappush(heap, (nd, ni, nj))
    return cost


@dataclass(frozen=True)
class Goal:
    """Where to go: a point to stand on, or anywhere within ``within_m`` of a rectangle (a fire to reach)."""

    point: tuple[float, float] | None = None
    rect: Rect | None = None
    within_m: float = 0.0


def _rect_gap(x: float, y: float, rect: Rect) -> float:
    x0, y0, x1, y1 = rect
    return math.hypot(min(max(x, x0), x1) - x, min(max(y, y0), y1) - y)


class Nav:
    """The floor's standable squares, and the fields already worked out on them, for one body's size."""

    def __init__(self, cells: Cells, feet_z: float, p: BodyParams) -> None:
        self.dx, self._feet_z, self._p = cells.dx, feet_z, p
        self._cells = cells
        self._columns = _columns(cells, feet_z, p)
        self.free = standable(cells, feet_z, p)
        self._ok: list[list[bool]] = self.free.tolist()
        self._fields: dict[tuple[Goal, Danger], list[list[int]]] = {}
        self._hot: dict[tuple[tuple[Rect, ...], float], list[list[bool]]] = {}

    def update(self, cells: Cells) -> None:
        """Take this tick's cells; the floor and its fields are worked out again only if a solid at the body's height
        came or went (something burned away or broke)."""
        self._cells = cells
        columns = _columns(cells, self._feet_z, self._p)
        if not np.array_equal(columns, self._columns):
            self._columns, self.free = columns, standable(cells, self._feet_z, self._p)
            self._ok, self._fields, self._hot = self.free.tolist(), {}, {}

    def waypoint(self, x: float, y: float, goal: Goal, danger: Danger) -> tuple[float, float]:
        """Where to steer from (x, y): down the field, as far ahead as a straight line stays on standable squares,
        and at the goal's own point once a straight line reaches it. From a goal square, or with no route at all (no
        standable square near the body reaches the goal), straight at the goal: the old steering, which slides."""
        cost = self.field_for(goal, danger)
        path = self._downhill(self._square(x, y), cost)
        if len(path) <= 1:
            return self._straight(x, y, goal)
        targets = [self._centre(sq) for sq in path[1:]]
        if cost[path[-1][0]][path[-1][1]] == 0 and goal.point is not None:
            targets.append(goal.point)
        # A shortcut may not cross the fires' band the route went round, unless the body is already in it.
        hot = self._danger(danger.fires, danger.within_m)
        i, j = self._square(x, y)
        avoid = None if hot[i][j] else hot
        return next((t for t in reversed(targets) if self._clear((x, y), t, avoid)), targets[0])

    def reaches(self, start: tuple[float, float], goal: Goal) -> bool:
        """Whether a route with no fire leads from ``start``'s square to ``goal``: false when the goal's square, or
        start's, isn't standable even though the point itself is free, since the field is spread over squares."""
        i, j = self._square(*start)
        return self.field_for(goal, Danger((), 0.0, 0))[i][j] != UNREACHED

    def field_for(self, goal: Goal, danger: Danger) -> list[list[int]]:
        key = (goal, danger)
        if key not in self._fields:
            hot = self._danger(danger.fires, danger.within_m)
            self._fields[key] = distances(self.free, self._goal_squares(goal), hot, danger.steps * STRAIGHT)
        return self._fields[key]

    def _square(self, x: float, y: float) -> Square:
        nx, ny = self.free.shape
        return min(max(math.floor(x / self.dx), 0), nx - 1), min(max(math.floor(y / self.dx), 0), ny - 1)

    def _centre(self, sq: Square) -> tuple[float, float]:
        return (sq[0] + 0.5) * self.dx, (sq[1] + 0.5) * self.dx

    def _goal_squares(self, goal: Goal) -> list[Square]:
        if goal.point is not None:
            return [self._square(*goal.point)]
        assert goal.rect is not None
        # Squares whose centre is within reach less a square's width, so the body, anywhere in one, is within reach.
        reach = goal.within_m - self.dx
        nx, ny = self.free.shape
        return [(i, j) for i in range(nx) for j in range(ny) if _rect_gap(*self._centre((i, j)), goal.rect) <= reach]

    def _danger(self, fires: tuple[Rect, ...], danger_m: float) -> list[list[bool]]:
        """The squares whose centre is within ``danger_m`` of a burning fire's footprint."""
        if (fires, danger_m) not in self._hot:
            nx, ny = self.free.shape
            self._hot[fires, danger_m] = [
                [any(_rect_gap(*self._centre((i, j)), f) <= danger_m for f in fires) for j in range(ny)]
                for i in range(nx)
            ]
        return self._hot[fires, danger_m]

    def _neighbours(self, sq: Square, cost: list[list[int]]) -> list[tuple[int, Square]]:
        """The reached squares one step from ``sq`` that a step may enter, with their costs."""
        nx, ny = self.free.shape
        i, j = sq
        return [
            (cost[i + di][j + dj], (i + di, j + dj)) for di, dj, _ in STEPS
            if 0 <= i + di < nx and 0 <= j + dj < ny and cost[i + di][j + dj] != UNREACHED
            and _diagonal_ok(self._ok, i, j, di, dj)
        ]  # fmt: skip

    def _downhill(self, start: Square, cost: list[list[int]]) -> list[Square]:
        """Up to ``LOOKAHEAD`` steps down the field from ``start``, stopping at a goal square. A body standing
        off-centre in a square it couldn't stand at the centre of starts from its cheapest reached neighbour."""
        here = start
        if cost[here[0]][here[1]] == UNREACHED:
            near = self._neighbours(here, cost)
            if not near:
                return []
            here = min(near)[1]
        path = [here]
        while len(path) <= LOOKAHEAD and cost[here[0]][here[1]] > 0:
            here = min(self._neighbours(here, cost))[1]  # a reached square, not a goal, has a cheaper neighbour
            path.append(here)
        return path

    def _clear(self, a: tuple[float, float], b: tuple[float, float], avoid: list[list[bool]] | None) -> bool:
        """Whether the body can walk the segment without touching a solid (collision's own test every quarter square
        along it) and, given ``avoid``, without entering a square it marks."""
        n = max(1, math.ceil(math.dist(a, b) / (self.dx / 4)))
        for k in range(1, n + 1):
            x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
            i, j = self._square(x, y)
            if (avoid is not None and avoid[i][j]) or blocked(self._cells, x, y, self._feet_z, self._p):
                return False
        return True

    def _straight(self, x: float, y: float, goal: Goal) -> tuple[float, float]:
        if goal.point is not None:
            return goal.point
        assert goal.rect is not None
        x0, y0, x1, y1 = goal.rect
        return min(max(x, x0), x1), min(max(y, y0), y1)
