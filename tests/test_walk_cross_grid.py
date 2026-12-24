"""Walking agrees across grids outside its band (O224 R1; bodies.md §3.2, §11; the cross-grid rule, world_model §1.1).

Blocking is a test on solid truth cells. An authored edge between cell faces is rounded to a cell's face, so each edge
of a gap moves by at most half a cell, and a gap's width by at most one cell. At the coarsest verification grid that
is 0.2 m: written before measuring, a gap more than 0.2 m wider than the body is open at every grid, and one more
than 0.2 m narrower is shut at every grid. Inside the band grids may disagree; the Known gap states it with numbers
(`docs/known_gaps/walking-near-a-body-s-width-depends-on-the-grid.md`).

Measured 2026-12-19 over widths 0.26 to 0.80 m and five offsets each: grids disagreed only from 0.46 to 0.56 m.
"""

from __future__ import annotations

import pytest

from simcore.core import acts
from simcore.core.config import T3
from simcore.core.imagination import Imagine
from simcore.core.scene import Box
from simcore.core.simulation import Simulation
from tests._log import act, documents, join, record
from tests._sim import no_needs
from tests.conftest import ALL_SPACINGS

BODY_M = 0.5  # the human's cylinder, 0.25 m radius (content/bodies/human.yaml)
BAND_M = 0.2  # one coarse cell: an edge rounds by at most half a cell, so a width by at most one cell
OFFSETS_M = (0.0, 0.07, 0.15)  # where the gap's edges fall within a coarse cell


def _walks_through(dx_m: float, width_m: float, offset_m: float) -> bool:
    """Whether a body at the spawn can plan past a 0.4 m wall (two coarse cells) across the alley at x = 2.4 m,
    open in a gap of ``width_m``."""
    sim = Simulation.from_documents(documents(), dx_m=dx_m, config=T3, needs=no_needs(T3))
    sim.step([join(1, tick=sim.tick, key="runner_a")])
    low = round(2.0 + offset_m - width_m / 2, 4)
    high = round(low + width_m, 4)
    walls = (
        Imagine("wall_a", (2.4, 0.4, 0.4), (Box((0.0, 0.0, 0.0), (0.4, low - 0.4, 0.4), "wood"),)),
        Imagine("wall_b", (2.4, high, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 3.6 - high, 0.4), "wood"),)),
    )
    built = sim.step([record(w, w.name, tick=sim.tick, seq=n + 1, actor=9) for n, w in enumerate(walls)])
    if not all(o.success for o in built.outcomes):
        raise RuntimeError(f"the walls were refused: {[o.error for o in built.outcomes]}")
    (planned,) = sim.step([act(acts.MoveTo((3000, 2000)), tick=sim.tick, seq=1)]).outcomes
    return planned.success


@pytest.mark.parametrize("offset_m", OFFSETS_M)
@pytest.mark.parametrize(
    ("width_m", "open_"),
    [(BODY_M - BAND_M - 0.04, False), (BODY_M - BAND_M, False), (BODY_M + BAND_M, True), (BODY_M + BAND_M + 0.1, True)],
)
def test_a_gap_outside_the_band_is_open_or_shut_at_every_grid(width_m: float, open_: bool, offset_m: float):
    assert [_walks_through(dx, width_m, offset_m) for dx in ALL_SPACINGS] == [open_] * len(ALL_SPACINGS)
