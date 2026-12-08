"""Recording and replaying a scripted session for the intent log's tests (`tests/test_intent_log.py`,
`tests/test_replay.py`): the alley fixture's world documents, a session that uses every record kind (one refused at
stage 2), and a recorder whose sink keeps the log's text in memory.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import yaml

from simcore.adapters.loaders import read_document
from simcore.core.chemistry import CHEMISTRY
from simcore.core.config import T3, SimConfig
from simcore.core.imagination import Imagine
from simcore.core.intents import RECORD_KIND_OF, Action, Extinguish, Ignite, LogRecord, Strike
from simcore.core.law import Law
from simcore.core.limits import ACTION_LIMITS, WORLD_LIMITS, ActionLimits
from simcore.core.materials import MATERIAL_TABLE, MaterialTable
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.scene import Box
from simcore.core.simulation import Simulation, TickReport
from simcore.host.intent_log import Header, Recorder
from simcore.host.replay import WorldDocuments, header

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DX_M = 0.2
ROOT_ID = "test-root-0001"
# A recorded environment pinned for tests that build a header but don't compare machines.
ENVIRONMENT: Mapping[str, object] = {
    "python": "3.12.0", "numpy": "2.0.0", "scipy": "1.0.0", "machine": "test",
    "cpu_features": "sha256/c14n-1:" + "0" * 64, "blas": "none", "blas_threads": None, "hash_seed": None,
    "engine_sha": None, "dirty": None,
}  # fmt: skip


def documents() -> WorldDocuments:
    """The alley fixture and the shipped data files, read as a host would read them."""
    scene = yaml.safe_load((ROOT / "tests" / "fixtures" / "scenes" / "alley_box.yaml").read_text())
    return WorldDocuments(
        scene=scene,
        materials=read_document(DATA / "materials" / "core.yaml", MATERIAL_TABLE),
        chemistry=read_document(DATA / "materials" / "chemistry.yaml", CHEMISTRY),
        recipes=(),  # the game ships no recipes until step 8's content/
        world_limits=read_document(DATA / "world" / "limits.yaml", WORLD_LIMITS),
        actions=read_document(DATA / "world" / "actions.yaml", ACTION_LIMITS),
    )


def record(action: Action, target: str, *, tick: int, seq: int, actor: int = 1, us: int = 0) -> LogRecord:
    kind = RECORD_KIND_OF[type(action)]
    return LogRecord(apply_tick=tick, apply_us=us, actor_id=actor, seq=seq, kind=kind, target=target, params=action)


SHED = Imagine("shed", (3.0, 2.0, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))


def session() -> dict[int, list[LogRecord]]:
    """Fourteen ticks: a fire lit, a wall struck, an object imagined, a fire doused, a douse refused (nothing burns
    there: a stage-2 refusal, which the log keeps and replay recomputes), two actors in one tick."""
    return {
        1: [record(Ignite(2.0e4, 0.3), "crate", tick=1, seq=1)],
        3: [record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=2)],
        4: [record(SHED, "shed", tick=4, seq=3)],
        8: [record(Extinguish(), "crate", tick=8, seq=4), record(Ignite(1.0e4, 0.3), "shed", tick=8, seq=1, actor=2)],
        9: [record(Extinguish(), "crate_far", tick=9, seq=5)],
    }


def build(docs: WorldDocuments, *, config: SimConfig = T3, laws: Sequence[Law] = DEFAULT_LAWS) -> Simulation:
    """``docs``'s world at construction, under ``laws`` (the splitting bar's reversed tuple, say)."""
    limits, materials = ActionLimits.from_document(docs.actions), MaterialTable.from_document(docs.materials)
    return Simulation.from_document(docs.scene, materials, dx_m=DX_M, config=config, limits=limits, laws=laws)


def start(
    docs: WorldDocuments | None = None, *, config: SimConfig = T3, laws: Sequence[Law] = DEFAULT_LAWS
) -> tuple[Simulation, Header]:
    docs = documents() if docs is None else docs
    sim = build(docs, config=config, laws=laws)
    head = header(docs, sim, root_id=ROOT_ID, segment=0, first_tick=sim.tick, environment=ENVIRONMENT)
    return sim, head


class Tape:
    """A recorder's sink: the log's text, line by line."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def __call__(self, line: str) -> None:
        self.lines.append(line)

    @property
    def text(self) -> str:
        return "".join(self.lines)


def run(recorder: Recorder, ticks: int, schedule: Mapping[int, list[LogRecord]], *, first: int = 1) -> list[TickReport]:
    return [recorder.step(schedule.get(t, [])) for t in range(first, first + ticks)]


def recorded(ticks: int = 14, schedule: Mapping[int, list[LogRecord]] | None = None) -> tuple[str, list[TickReport]]:
    """The scripted session recorded from construction: the log's text and each tick's report."""
    sim, head = start()
    tape = Tape()
    reports = run(Recorder(sim, head, sink=tape), ticks, session() if schedule is None else schedule)
    return tape.text, reports


Plant = Callable[[], None]
