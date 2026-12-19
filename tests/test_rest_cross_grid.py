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

import pytest

from simcore.core import acts
from simcore.core.config import T3
from simcore.core.simulation import Simulation
from tests._log import act, documents, join
from tests.conftest import ALL_SPACINGS, ALL_TIERS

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


def _lowest(dx_m: float, width_m: float, offset_m: float) -> int:
    """The lowest foot height a body reaches walking +x from the spawn (0.6 m) across a hole in the floor that spans
    the alley from x = 1.6 m + ``offset_m``, ``width_m`` wide."""
    docs = documents()
    scene: Any = copy.deepcopy(docs.scene)
    start_m = round(1.6 + offset_m, 4)
    end_m = round(start_m + width_m, 4)
    scene["primitives"][0]["max_m"] = [start_m, 4.0, 0.4]
    scene["primitives"][1:1] = [
        {"kind": "box", "name": "far", "material": "concrete", "min_m": [end_m, 0.0, 0.0], "max_m": [12.0, 4.0, 0.4]},
    ]
    sim = Simulation.from_documents(dataclasses.replace(docs, scene=scene), dx_m=dx_m, config=T3)
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    (walking,) = sim.step([act(acts.Move((1000, 0)), tick=sim.tick, seq=1)]).outcomes
    if not walking.success:
        raise RuntimeError(f"the walk was refused: {walking.error}")
    lowest = FLOOR_TOP_MM
    for _ in range(25):  # past the widest hole's far edge at a stride a tick
        sim.step([])
        lowest = min(lowest, int(sim.frames.latest.bodies.actors["pos_mm"][0][2]))
    return lowest


@pytest.mark.parametrize(("width_m", "drops", "offset_m"), _CASES)
def test_a_hole_outside_the_band_drops_a_walking_body_or_not_at_every_grid(width_m, drops, offset_m):
    lowest = [_lowest(dx, width_m, offset_m) for dx in ALL_SPACINGS]
    assert [z < FLOOR_TOP_MM for z in lowest] == [drops] * len(ALL_SPACINGS), lowest
