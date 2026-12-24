"""Planning's cost on the shipped alley, counted (Perf S1, S3; `simcore.core.walk.WalkTally`, B5): the vectorised walk
grid is the blocked predicate at every node on the alley's own grids, a steady walk builds no grid while a topology
change builds one, and each tick's `WorkCounters` carry its plans, A* nodes and pruning's segment tests.
"""

from __future__ import annotations

import numpy as np
import pytest

from simcore.core import acts
from simcore.core.body.world import solids_of
from simcore.core.config import T3
from simcore.core.imagination import Imagine
from simcore.core.scene import Box
from simcore.core.simulation import Simulation
from simcore.core.walk import LEGS, PRUNE_AHEAD, WALK_MM, Cylinder, WalkGrid, WalkTally, footfalls
from tests._log import act, documents, join, record
from tests._sim import no_needs
from tests.test_walk import reference, reference_legs


@pytest.mark.parametrize("dx_m", [0.2, 0.1])
def test_the_alley_s_walk_grids_are_the_blocked_predicate_at_every_node(dx_m: float):
    s = solids_of(Simulation.from_documents(documents(), dx_m=dx_m, config=T3, needs=no_needs(T3))._world.grid)
    for c, stride in ((Cylinder(250, 1800), 140), (Cylinder(250, 1100), 70)):  # standing, crouched
        assert np.array_equal(WalkGrid.build(s, 400, c, stride=stride, tally=WalkTally()).free, reference(s, 400, c))


def _walking() -> Simulation:
    sim = Simulation.from_documents(documents(), dx_m=0.2, config=T3, needs=no_needs(T3))
    assert [o.code for o in sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes] == [None]
    return sim


def test_a_steady_walk_builds_no_grid_and_a_topology_change_builds_one():
    sim = _walking()
    tally = sim._body.navigation.tally
    planned = sim.step([act(acts.MoveTo((5000, 2000)), tick=sim.tick, seq=1)])
    builds = tally.grid_builds
    assert builds == 1  # the standing posture's grid at the floor
    quiet = [sim.step([]) for _ in range(5)]
    assert tally.grid_builds == builds
    assert all(r.work.planning == () for r in quiet)  # walking plans nothing
    sim.step([act(acts.MoveTo((6000, 1500)), tick=sim.tick, seq=2)])  # a second plan on the same topology
    assert tally.grid_builds == builds  # Performance delta SF-1: the cache serves it, so a lost cache goes red
    box = Imagine("box", (8.0, 3.0, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))
    sim.step([record(box, "box", tick=sim.tick, seq=2, actor=9)])
    sim.step([act(acts.MoveTo((9000, 1000)), tick=sim.tick, seq=3)])
    assert tally.grid_builds == builds + 1
    work = dict(planned.work.planning)
    assert work["plans"] == 1
    assert 0 < work["astar_nodes"] <= 120 * 40  # tile §2.3's cap: the alley grid's 4,800 nodes
    assert work["clear_calls"] <= PRUNE_AHEAD * work["astar_nodes"]


@pytest.mark.parametrize("dx_m", [0.2, 0.1])
def test_a_walk_grid_judges_each_node_once_and_only_the_footfalls_of_legs_toward_free_nodes(dx_m: float):
    """Performance SF-1 (PR 3a's review): a build's cost is the points it judges, counted exactly here, apart from the
    build: every node's centre once, then each leg's footfalls short of its neighbour, for the nodes whose neighbour
    is free. A footfall judged at every node, or a leg judged twice, counts more and goes red (the 13 calls over every
    node it replaced made a crouched build 6x slower; ten times the legs' work passed the old tests)."""
    s = solids_of(Simulation.from_documents(documents(), dx_m=dx_m, config=T3, needs=no_needs(T3))._world.grid)
    for c, stride in ((Cylinder(250, 1800), 140), (Cylinder(250, 1100), 70)):  # standing, crouched
        tally = WalkTally()
        grid = WalkGrid.build(s, 400, c, stride=stride, tally=tally)
        free = reference(s, 400, c)
        nx, ny = free.shape
        toward = [
            sum(
                1
                for i in range(nx)
                for j in range(ny)
                if 0 <= i + di < nx and 0 <= j + dj < ny and free[i + di, j + dj]
            )
            for di, dj in LEGS
        ]
        steps = [len(footfalls((0, 0), (di * WALK_MM, dj * WALK_MM), stride)) - 1 for di, dj in LEGS]
        assert tally.grid_points == free.size + sum(n * k for n, k in zip(toward, steps, strict=True)), (dx_m, stride)
        if dx_m == 0.2:  # a by-hand reference costs seconds at 0.1 m; test_walk's leg test covers the masks too
            assert np.array_equal(grid.legs, reference_legs(s, 400, c, stride)), (dx_m, stride)
