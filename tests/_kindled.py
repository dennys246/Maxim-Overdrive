"""Fires lit as shipped play lights them, for the fire red gates (5b PR (3a), O260 R1): a ``kindle`` record from a
body holding a test torch, re-kindled as each pilot expires, in place of v0's region ``ignite``, which no v1 log
carries and 6.1b deletes.

The scene is the fire tests' own: a wood crate (1.2 to 1.8 m in x and y, 0 to 0.6 m high) and, when asked for, a
concrete wall (0 to 0.6 m in x, the alley's full 3 m in y, 2 m high), in a 3 x 3 x 2 m world at 20 C. A body stands
beside each target and kindles one point on its surface: the crate's top-face centre (1500, 1500, 600) mm from
(2.06, 1.5, 0) m, 1.03 m from its nearer shoulder; the wall's face at (600, 1500, 1000) mm from (0.9, 1.5, 0) m,
0.57 m away; the standing reach is 1.0877 m. Where `ignite` put a sphere at the region's authored centroid, inside
it, a pilot sits on the surface (the 5b sphere deposit, `kindle.py`'s marker), so the gates' numbers are measured
anew.

The test torch keeps the world's ceilings (``actions.yaml``: 500 kW, 600 s, a 0.2 m floor on the radius) and strikes
again at once (``restrike_s: 0``). A pilot ends in the motion step of its end tick, so it is re-kindled the next tick:
each 600 s burn leaves one 0.1 s tick without the fire.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Sequence
from dataclasses import dataclass

from simcore.core import acts
from simcore.core.config import SimConfig
from simcore.core.law import Law
from simcore.core.lines import Join
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.simulation import Simulation, TickReport
from tests._log import INSTANCE, act, documents
from tests._sim import no_needs

TORCH_S = 600.0  # the world's ceiling on a pilot (data/world/actions.yaml, kindle.max_duration_s)


@dataclass(frozen=True)
class Target:
    region: str
    spawn_m: tuple[float, float, float]
    point_mm: tuple[int, int, int]


CRATE = Target("crate", (2.06, 1.5, 0.0), (1500, 1500, 600))
WALL = Target("wall", (0.9, 1.5, 0.0), (600, 1500, 1000))
_BOXES = {
    "crate": {"kind": "box", "name": "crate", "material": "wood", "min_m": [1.2, 1.2, 0.0], "max_m": [1.8, 1.8, 0.6]},
    "wall": {"kind": "box", "name": "wall", "material": "concrete", "min_m": [0.0, 0.0, 0.0], "max_m": [0.6, 3.0, 2.0]},
}


def _torch(power_w: float, radius_m: float) -> dict[str, object]:
    kindle = {"kind": "kindle", "power_w": power_w, "radius_m": radius_m, "max_duration_s": TORCH_S, "restrike_s": 0.0}
    return {"version": 1, "radius_m": 0.025, "mass_kg": 0.5, "acts": [kindle]}


class Kindled:
    """A world with one body beside each target, each holding a test torch of ``power_w`` and ``radius_m``. The fires
    are lit at the first tick and re-lit as each pilot expires; ``step`` is the only way the gates move time, so a
    refused kindle (a precondition) raises RuntimeError, never a gate's AssertionError."""

    def __init__(
        self,
        targets: Sequence[Target],
        *,
        power_w: float,
        radius_m: float,
        dx_m: float,
        config: SimConfig,
        laws: Sequence[Law] = DEFAULT_LAWS,
    ) -> None:
        docs = documents()
        spawns = [
            {"name": f"by_{t.region}", "archetype": "human", "holding": "torch", "at_m": list(t.spawn_m)}
            for t in targets
        ]
        scene = {
            "version": 3,
            "extent_m": [3.0, 3.0, 2.0],
            "spawns": spawns,
            "items": [],
            "fuel": [],
            "primitives": [_BOXES["crate"], *([_BOXES["wall"]] if WALL in targets else [])],
        }
        types = {**docs.item_types, "torch": _torch(power_w, radius_m)}
        docs = dataclasses.replace(docs, scene=scene, item_types=types)
        self.sim = Simulation.from_documents(docs, dx_m=dx_m, config=config, needs=no_needs(config), laws=laws)
        self._targets = tuple(targets)
        self._ticks = round(TORCH_S * 1_000_000) // config.tick_us
        self._seq = 0
        joins = [
            Join(
                apply_tick=1,
                actor_id=a,
                body_key=t.region,
                archetype="human",
                spawn=f"by_{t.region}",
                instance=INSTANCE,
            )
            for a, t in enumerate(self._targets, start=1)
        ]
        self._checked(self.sim.step(joins), "join")
        self._next = self.sim.tick  # the first kindle's tick

    def step(self) -> TickReport:
        if self.sim.tick != self._next:
            return self.sim.step(())
        self._seq += 1
        records = [
            act(acts.Kindle(t.point_mm, self._ticks), tick=self.sim.tick, seq=self._seq, actor=actor)
            for actor, t in enumerate(self._targets, start=1)
        ]
        self._next = self.sim.tick + self._ticks + 1  # the pilot ends in its end tick's motion step
        return self._checked(self.sim.step(records), "kindle")

    def physics_steps(self, n: int) -> list[TickReport]:
        reports: list[TickReport] = []
        while len(reports) < n:
            if (report := self.step()).physics:
                reports.append(report)
        return reports

    def seconds(self, s: float) -> None:
        for _ in range(round(s * 1_000_000) // self.sim.config.tick_us):
            self.step()

    @staticmethod
    def _checked(report: TickReport, what: str) -> TickReport:
        refused = [o for o in report.outcomes if not o.success]
        if refused:
            raise RuntimeError(f"{what} refused, so the gate can't reach its bar: {refused[0].error}")
        return report
