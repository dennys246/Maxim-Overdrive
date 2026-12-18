"""Recording and replaying a scripted session for the intent log's tests (`tests/test_intent_log.py`,
`tests/test_replay.py`): the alley fixture's world documents, a session that uses every record kind (one refused at
stage 2), and a recorder whose sink keeps the log's text in memory.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import yaml

from simcore.adapters.loaders import read_yaml
from simcore.core.config import T3, SimConfig
from simcore.core.imagination import Imagine
from simcore.core.inputs import WorldDocuments, build
from simcore.core.intents import RECORD_KIND_OF, Action, Extinguish, Ignite, LogRecord, Strike
from simcore.core.law import Law
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.scene import Box
from simcore.core.simulation import Simulation, TickReport
from simcore.core.stimuli.lanes import Row
from simcore.host.recorder import Recorder

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DX_M = 0.2
ROOT_ID = "test-root-0001"
# A recorded environment pinned for tests that build a header but don't compare machines.
ENVIRONMENT: Mapping[str, object] = {
    "python": "3.12.0", "numpy": "2.0.0", "scipy": "1.0.0", "machine": "test", "os": "test",
    "cpu_features": "sha256/c14n-1:" + "0" * 64, "blas": "none", "blas_threads": None, "hash_seed": None,
    "engine_sha": None, "dirty": None,
}  # fmt: skip


def documents() -> WorldDocuments:
    """The alley fixture and the shipped data files, as a host's file gates parse them."""
    return WorldDocuments(
        scene=yaml.safe_load((ROOT / "tests" / "fixtures" / "scenes" / "alley_box.yaml").read_text()),
        materials=read_yaml(DATA / "materials" / "core.yaml"),
        chemistry=read_yaml(DATA / "materials" / "chemistry.yaml"),
        recipes=(),  # the game ships no recipes until step 8's content/
        world_limits=read_yaml(DATA / "world" / "limits.yaml"),
        actions=read_yaml(DATA / "world" / "actions.yaml"),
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


def start(
    docs: WorldDocuments | None = None,
    *,
    config: SimConfig = T3,
    laws: Sequence[Law] = DEFAULT_LAWS,
    rows: Sequence[Row] = (),
) -> Simulation:
    """``docs``' world at construction, under ``laws`` (the splitting bar's reversed tuple, say), with ``rows``."""
    docs = documents() if docs is None else docs
    return Simulation.from_documents(docs, dx_m=DX_M, config=config, laws=laws, rows=rows)


def unnamed() -> Simulation:
    """The alley's world built without its documents (`from_scene`): a simulation with no identity to log."""
    inputs = build(documents())
    return Simulation.from_scene(inputs.scene, inputs.materials, dx_m=DX_M, config=T3, limits=inputs.limits)


def recorder(simulation: Simulation, sink: Callable[[str], None], *, segment: int = 0) -> Recorder:
    return Recorder(simulation, root_id=ROOT_ID, segment=segment, environment=ENVIRONMENT, sink=sink)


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
    tape = Tape()
    reports = run(recorder(start(), tape), ticks, session() if schedule is None else schedule)
    return tape.text, reports


Plant = Callable[[], None]
