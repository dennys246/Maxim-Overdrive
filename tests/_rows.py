"""A test-only row (O191): probe points in metres over the alley, reading temperature, so 5a's lanes have something
to digest. Shipped worlds build no rows. ``nudge_from`` moves every value by one quantum from that call on, the plant
`tests/test_sem_lanes.py` uses for a reduction that changed while its ``derivation_version`` didn't.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from simcore.core.grid import MaterialGrid
from simcore.core.stimuli.lanes import Site

NEAR_CRATE = (Site("crate_core", (6.3, 2.9, 0.7)), Site("crate_corner", (6.1, 2.7, 0.5)))


@dataclass(frozen=True)
class ProbeRow:
    name: str = "probe"
    derivation_version: int = 0
    quantum: float = 1e-3  # kelvin
    reads: tuple[str, ...] = ("temperature",)
    sites: tuple[Site, ...] = NEAR_CRATE
    nudge_from: int | None = None
    calls: list[int] = field(default_factory=lambda: [0], compare=False)  # one call a tick: the tick it serves

    def values(self, grid: MaterialGrid) -> Sequence[float]:
        self.calls[0] += 1
        shift = self.quantum if self.nudge_from is not None and self.calls[0] >= self.nudge_from else 0.0
        return [float(grid.temperature[grid.cell_of(site.point_m)]) + shift for site in self.sites]
