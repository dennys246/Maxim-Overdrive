"""A walking body drops into a hole by the same rule at every grid, outside its band (O237 R1; O224 R10; the cross-grid
rule, world_model §1.1).

A body stands on the highest support under its disc after every step (`walk.support_z`). A hole across its path
shuts under it only when no square its disc touches still holds floor. Written before measuring, from the geometry:
an authored edge rounds to a cell face by at most half a coarse cell, so a hole's width moves by at most one coarse
cell (0.2 m). A hole at least 0.2 m narrower than the body always leaves floor under the disc, so it never drops. A
hole wider than the body by a coarse cell and one standing stride (140 mm) leaves a zone wider than a stride where
the disc touches no floor at every grid, so a held walk can't step over it, and it drops. Between them the grids may
disagree, as walking's gap does (`docs/known_gaps/walking-near-a-body-s-width-depends-on-the-grid.md`).
"""

from __future__ import annotations

import copy
import dataclasses
from typing import Any

import numpy as np
import pytest

from simcore.core import acts
from simcore.core.body.store import ARRIVED
from simcore.core.config import T3
from simcore.core.imagination import Imagine
from simcore.core.intents import Strike
from simcore.core.refusals import RefusalCode
from simcore.core.scene import Box
from simcore.core.simulation import Simulation
from simcore.core.walk import Cylinder, Solids, blocked, open_point
from tests._log import act, documents, join, record
from tests._sim import no_needs, world_of
from tests.conftest import ALL_SPACINGS, ALL_TIERS, FAST_SPACINGS

BODY_M = 0.5  # the human's disc, 0.25 m radius (content/bodies/human.yaml)
BAND_M = 0.2  # one coarse cell
STRIDE_M = 0.14  # the standing step, 1.4 m/s over a 0.1 s tick
FLOOR_TOP_MM = 400
OFFSETS_M = (0.0, 0.07, 0.15)  # where the hole's edges fall within a coarse cell
# About 2 s a case at the fast grids: one narrow and one wide hole always run, the rest under the tier variable.
_SLOW = (pytest.mark.slow, pytest.mark.skipif(not ALL_TIERS, reason="slow; set MAXIM_OVERDRIVE_ALL_TIERS=1"))
_WIDTHS = [
    (BODY_M - BAND_M - 0.04, False),
    (BODY_M - BAND_M, False),
    (BODY_M + BAND_M + STRIDE_M, True),
    (BODY_M + BAND_M + STRIDE_M + 0.1, True),
]
_ALWAYS = {(0.0, BODY_M - BAND_M), (0.0, BODY_M + BAND_M + STRIDE_M)}
_CASES = [
    pytest.param(w, drops, o, marks=() if (o, w) in _ALWAYS else _SLOW) for w, drops in _WIDTHS for o in OFFSETS_M
]


def _walked(dx_m: float, width_m: float, offset_m: float) -> tuple[int, int]:
    """The lowest foot height a body reaches walking +x from the spawn (0.6 m) across a hole in the floor that spans
    the alley from x = 1.6 m + ``offset_m``, ``width_m`` wide, and where its feet end, in x."""
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    start_m = round(1.6 + offset_m, 4)
    end_m = round(start_m + width_m, 4)
    scene["primitives"][0]["max_m"] = [start_m, 4.0, 0.4]
    scene["primitives"][1:1] = [
        {"kind": "box", "name": "far", "material": "concrete", "min_m": [end_m, 0.0, 0.0], "max_m": [12.0, 4.0, 0.4]},
    ]
    sim = Simulation.from_documents(dataclasses.replace(docs, scene=scene), dx_m=dx_m, config=T3, needs=no_needs(T3))
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    (walking,) = sim.step([act(acts.Move((1000, 0)), tick=sim.tick, seq=1)]).outcomes
    if not walking.success:
        raise RuntimeError(f"the walk was refused: {walking.error}")
    lowest = FLOOR_TOP_MM
    for _ in range(25):  # past the widest hole's far edge at a stride a tick
        sim.step([])
        lowest = min(lowest, int(sim.frames.latest.bodies.actors["pos_mm"][0][2]))
    return lowest, int(sim.frames.latest.bodies.actors["pos_mm"][0][0])


@pytest.mark.parametrize(("width_m", "drops", "offset_m"), _CASES)
def test_a_hole_outside_the_band_drops_a_walking_body_or_not_at_every_grid(width_m, drops, offset_m):
    walked = [_walked(dx, width_m, offset_m) for dx in ALL_SPACINGS]
    assert [z < FLOOR_TOP_MM for z, _ in walked] == [drops] * len(ALL_SPACINGS), walked
    if not drops:  # it crossed, rather than stalling short of the hole (delta 2 Physics N-1)
        far_mm = round((1.6 + offset_m + width_m) * 1000)
        assert all(x > far_mm for _, x in walked), walked


@pytest.mark.parametrize("top_m", [0.43, 0.47])
def test_a_body_and_an_item_on_a_floor_top_off_a_cell_face_stand_free_at_every_grid(top_m):
    """Delta 2 Physics B1 and S1: resting skipped the cell holding the point, so a spawn on a 0.47 m floor top sank
    into the solid cell [0.4, 0.5) m at 0.1 m and was stuck, and an item on a 0.43 m top rested inside [0.4, 0.45) m at
    0.05 m. Resting starts at the point's own cell, so every grid leaves both in open space and the body walks."""
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    slab = {"kind": "box", "name": "slab", "material": "concrete", "min_m": [0.0, 0.4, 0.4], "max_m": [1.2, 3.6, top_m]}
    scene["primitives"].append(slab)
    scene["spawns"][0]["at_m"][2] = top_m
    scene["spawns"][0].pop("holding", None)
    scene["items"] = [{"type": "torch", "at_m": [1.0, 2.0, top_m]}]
    for dx in ALL_SPACINGS:
        sim = Simulation.from_documents(dataclasses.replace(docs, scene=scene), dx_m=dx, config=T3, needs=no_needs(T3))
        sim.step([join(1, tick=sim.tick, key="runner_a")])
        sim.step([])
        grid = world_of(sim).grid
        with grid.reading(reads=("material",)):
            solids = Solids.of(np.array(grid.solid), round(dx * 1_000_000))
        x, y, z = (int(v) for v in sim.frames.latest.bodies.actors["pos_mm"][0])
        body = (x, y, z)
        (item,) = [i.pos_mm for i in sim._body.items.rows.values() if i.holder == 0]
        assert not blocked(solids, body, Cylinder(250, 1800)), (dx, body)
        assert open_point(solids, item), (dx, item)
        (planned,) = sim.step([act(acts.MoveTo((900, 2600)), tick=sim.tick, seq=1)]).outcomes  # along the slab
        assert planned.success, (dx, planned.error)


@dataclasses.dataclass(frozen=True)
class _CraterWalk:
    planned: Any  # the plan's outcome
    lowest: int  # the lowest the feet went, mm
    arrived: bool
    back: Any  # the walk back's outcome


def _walk_past_crater(dx: float) -> _CraterWalk:
    """A 200 MJ strike opens a crater in the floor at x = 1.6 m; the body plans past it to (2600, 2000), walks 60
    ticks, then plans back."""
    sim = Simulation.from_documents(documents(), dx_m=dx, config=T3, needs=no_needs(T3))
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    sim.step([record(Strike(2.0e8, 0.3, (1.6, 2.0, 0.3)), "floor", tick=sim.tick, seq=1, actor=9)])
    for _ in range(3):
        sim.step([])
    (planned,) = sim.step([act(acts.MoveTo((2600, 2000)), tick=sim.tick, seq=1)]).outcomes
    lowest = FLOOR_TOP_MM
    for _ in range(60):
        sim.step([])
        lowest = min(lowest, int(sim.frames.latest.bodies.actors["pos_mm"][0][2]))
    arrived = sim._body.bodies.rows[1].path_state == ARRIVED
    (back,) = sim.step([act(acts.MoveTo((400, 2000)), tick=sim.tick, seq=2)]).outcomes
    return _CraterWalk(planned, lowest, arrived, back)


def test_a_planned_walk_past_a_crater_never_strands_the_body_in_it():
    """Delta 2 Physics S2 (owner, 2026-12-19, "plan over floor"): a plan crossed a crater, the walking settle dropped
    the body in, and it couldn't step out. A plan, and each step along it, keeps to where the body has support within
    the foot clearance, so the body never drops and can always walk back, at every grid. The plan routes round the
    crater and arrives at 0.2 and 0.1 m; at 0.05 m, a slow test, below."""
    for dx in ALL_SPACINGS:
        w = _walk_past_crater(dx)
        assert (w.planned.success, w.lowest, w.back.success) == (True, FLOOR_TOP_MM, True), (dx, w.lowest, w.back.error)
        if dx in FAST_SPACINGS:
            assert w.arrived, dx


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason="the 0.05 m grid; set MAXIM_OVERDRIVE_ALL_TIERS=1")
def test_a_planned_walk_past_a_crater_arrives_at_0_05_m_as_at_the_coarser_grids():
    """The cross-grid rule (world_model §1.1): the outcome, arrival, is the same at every grid. At 0.05 m the crater's
    rim has a 32 mm stretch without support that 50 mm samples along a segment straddled and a 140 mm footfall landed
    on, stopping the body at (1678, 2495, 400); a plan now clears the footfalls its walk makes (`walk.footfall`, 5b PR
    (3), owner 2026-12-21), so it arrives at (2600, 2000, 400) as at 0.2 and 0.1 m."""
    w = _walk_past_crater(0.05)
    assert (w.planned.success, w.lowest, w.back.success) == (True, FLOOR_TOP_MM, True), (w.lowest, w.back.error)
    assert w.arrived


def _before(dx: float, *, joined: bool) -> Simulation:
    """The world `_imagined` builds, stepped as far, with no imagine."""
    sim = Simulation.from_documents(documents(), dx_m=dx, config=T3, needs=no_needs(T3))
    if joined:
        sim.step([join(1, tick=sim.tick, key="runner_a")])
    sim.step([])
    return sim


def _imagined(dx: float, at_m: tuple[float, float, float], *, joined: bool) -> Any:
    """A 0.4 m concrete box imagined with its lower corner at ``at_m``, in the alley at ``dx``, with the runner joined
    at its spawn (600, 2000, 400) mm or not; the scene's extinguisher rests at (3000, 1200, 400) mm."""
    sim = Simulation.from_documents(documents(), dx_m=dx, config=T3, needs=no_needs(T3))
    if joined:
        sim.step([join(1, tick=sim.tick, key="runner_a")])
    box = Imagine("box", at_m, (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "concrete"),))
    (made,) = sim.step([record(box, "box", tick=sim.tick, seq=1, actor=9)]).outcomes
    return made, _cells(sim)


_CELL_MEMBERS = ("material", "original_material", "integrity", "region_id", "regions")


def _cells(sim: Simulation) -> dict[str, bytes]:
    """The cell members' digests: equal before and after a refused imagine, so it changed no cell."""
    return {m.name: m.digest for m in sim.checkpoint().members if m.name in _CELL_MEMBERS}


@pytest.mark.parametrize(
    ("at_m", "joined", "refused"),
    [
        ((2.8, 1.0, 0.4), False, True),  # over the resting extinguisher
        ((3.0, 1.0, 0.4), False, True),  # its point on the box's west face: the cell east of it, the box's
        ((2.6, 1.0, 0.4), False, False),  # its east face at the point: the item's cell stays open
        ((0.5, 1.9, 0.4), True, True),  # over the standing body
        ((0.7, 2.1, 0.4), True, True),  # a corner inside the body's disc
        ((0.5, 1.9, 0.4), False, False),  # the same place with no body there
        ((1.0, 1.9, 0.4), True, False),  # beside the body: 150 mm clear of its 250 mm disc, on a cell face
    ],
)
def test_a_solid_imagined_where_an_item_rests_or_a_body_stands_is_refused_at_every_grid(at_m, joined, refused):
    """O262 (bodies.md §5.2): an edit that would make solid a resting item's cell, or cells that block a standing
    body, is refused ``space_taken``, so nothing is buried. Before it, a 0.4 m plinth over the extinguisher left it at
    600, 500 and 450 mm at 0.2, 0.1 and 0.05 m, inside the plinth, and a box over the body stranded it. The authored
    faces fall on cell faces at every grid, so every grid makes one decision."""
    for dx in ALL_SPACINGS:
        made, after = _imagined(dx, at_m, joined=joined)
        assert (made.success, made.code) == ((False, RefusalCode.SPACE_TAKEN) if refused else (True, None)), dx
        # Executor S3 (PR 3a's review): a refusal changes no cell, so the check ran before Topology applied the box
        before = _cells(_before(dx, joined=joined))
        assert (after == before) is refused, dx
