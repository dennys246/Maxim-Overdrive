"""Recording and replaying a scripted session for the intent log's tests (`tests/test_intent_log.py`,
`tests/test_replay.py`): the alley fixture's world documents with the body content, a session in action vocabulary v1
that uses every record kind and line kind (some refused at stage 2), and a recorder whose sink keeps the log's text in
memory.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import yaml

from simcore.adapters.loaders import read_yaml
from simcore.core import acts
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.spec import BodyInstance
from simcore.core.config import T3, SimConfig
from simcore.core.imagination import Imagine
from simcore.core.inputs import WorldDocuments, build
from simcore.core.intents import RECORD_KIND_OF, Action, LogRecord, Record, Strike
from simcore.core.law import Law
from simcore.core.lines import AgentFailed, AgentReady, Join, Leave
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.scene import Box
from simcore.core.simulation import Simulation, TickReport
from simcore.core.stimuli.lanes import Row
from simcore.core.stimuli.npc_lanes import Producer
from simcore.host.recorder import Recorder
from tests._sim import no_needs

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CONTENT = ROOT / "content"
DX_M = 0.2
ROOT_ID = "test-root-0001"
RUN_SEED = 20261230  # a caller-chosen run seed (boundaries.md §6.3)
# A recorded environment pinned for tests that build a header but don't compare machines.
ENVIRONMENT: Mapping[str, object] = {
    "python": "3.12.0", "numpy": "2.0.0", "scipy": "1.0.0", "machine": "test", "os": "test",
    "cpu_features": "sha256/c14n-1:" + "0" * 64, "blas": "none", "blas_threads": None, "unidata_version": "16.0.0",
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
        archetypes={"human": read_yaml(CONTENT / "bodies" / "human.yaml")},
        item_types={name: read_yaml(CONTENT / "items" / f"{name}.yaml") for name in ("torch", "extinguisher")},
        type_index=read_yaml(CONTENT / "items" / "type_index.yaml"),
        tissue=read_yaml(DATA / "world" / "tissue.yaml"),
    )


def record(action: Action, target: str | None, *, tick: int, seq: int, actor: int = 1, us: int = 0) -> LogRecord:
    kind = RECORD_KIND_OF[type(action)]
    return LogRecord(apply_tick=tick, apply_us=us, actor_id=actor, seq=seq, kind=kind, target=target, params=action)


def act(action: Action, *, tick: int, seq: int, actor: int = 1, us: int = 0) -> LogRecord:
    """A v1 act, aimed at a point or at the actor's own body: its target is null (record v1)."""
    return record(action, None, tick=tick, seq=seq, actor=actor, us=us)


INSTANCE = BodyInstance.read(
    {"version": 1, "skin_lab": {"l": 6500, "a": 1200, "b": 1800}, "clothing_lab": {"l": 3000, "a": -500, "b": 900},
     "initial_stores": []}
)  # fmt: skip


def join(actor: int, *, tick: int, key: str) -> Join:
    """A join as a host builds it: its writer stamps its lanes (`npc_lanes.md` §2)."""
    return Join(apply_tick=tick, actor_id=actor, body_key=key, archetype="human", spawn="runner", instance=INSTANCE)


ANY_KEY = "sha256/c14n-1:" + "0" * 64  # a well-formed lane key, for a line read alone, with no world to key it


def laned(line: Join) -> Join:
    """``line`` as a v3 log carries it, its two lanes with a placeholder key: a line test's, with no world."""
    return line.stamped(((f"{line.body_key}:bound", ANY_KEY), (f"{line.body_key}:events", ANY_KEY)))


TICKS = 74  # the session's length: its last record applies at tick 72

SHED = Imagine("shed", (3.0, 2.0, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))
WALL_POINT = (1500, 400, 1200)  # on wall_south's north face, in reach of a body standing at (1500, 900)
UNDER_TORCH = Strike(5.0e6, 0.2, (2.7, 1.5, 0.3))  # opens the floor under the torch dropped at tick 20: it re-rests
POST = Imagine("post", (2.6, 0.6, 0.4), (Box((0.0, 0.0, 0.0), (0.4, 0.4, 0.4), "wood"),))  # across a walk under way


def session() -> dict[int, list[Record]]:
    """Seventy-four ticks in vocabulary v1: a body joins with its torch and its agent reports ready, walks to the south
    wall and kindles it, a wall is struck, a shed imagined and the wall struck again, destroying cells, a second body
    joins and its agent fails, the first walks to the extinguisher, crouches, drops its torch and grabs the
    extinguisher, looks, stands, walks back and douses its own pilot, holds a direction and stops, and leaves; then the
    second body's agent readies, a strike opens the floor under the dropped torch, which re-rests, and that body walks,
    kindles a pilot that expires, walks on round a post imagined across its path (a replan) and holds a direction that
    slides along wall_south (5b PR (2)'s Determinism N1). Refused at stage 2 (kept in the log, recomputed on replay): a
    douse with a torch (``act_not_offered``), a ``regulate`` (``no_regulation``) and an act in its actor's ``leave``
    tick."""
    return {
        1: [join(1, tick=1, key="runner_a"), AgentReady(apply_tick=1, actor_id=1, npc="runner_a")],
        2: [act(acts.MoveTo((1500, 900)), tick=2, seq=1)],
        3: [record(Strike(5.0e5, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=3, seq=1, actor=9)],
        4: [record(SHED, "shed", tick=4, seq=2, actor=9)],
        5: [record(Strike(5.0e6, 0.2, (11.6, 2.0, 1.5)), "wall_end", tick=5, seq=3, actor=9)],  # destroys (D4)
        11: [act(acts.Kindle(WALL_POINT, 30), tick=11, seq=2), act(acts.Douse(WALL_POINT), tick=11, seq=3)],
        12: [join(2, tick=12, key="runner_b"), AgentFailed(apply_tick=12, actor_id=2, npc="runner_b", reason="hung")],
        13: [
            act(acts.MoveTo((2600, 1300)), tick=13, seq=4),
            act(acts.Regulate("warmth", "shiver", 1), tick=13, seq=1, actor=2),
        ],
        20: [act(acts.Posture("crouch"), tick=20, seq=5), act(acts.Drop((2700, 1500, 600)), tick=20, seq=6)],
        21: [act(acts.Grab((3000, 1200, 470)), tick=21, seq=7)],
        22: [act(acts.Gaze(200, -100), tick=22, seq=8), act(acts.Posture("stand"), tick=22, seq=9)],
        23: [act(acts.MoveTo((1500, 900)), tick=23, seq=10)],
        33: [act(acts.Douse(WALL_POINT), tick=33, seq=11)],
        34: [act(acts.Move((1, 0)), tick=34, seq=12)],
        36: [act(acts.Move(None), tick=36, seq=13)],
        38: [Leave(apply_tick=38, actor_id=1), act(acts.Gaze(0, 0), tick=38, seq=14)],
        39: [AgentReady(apply_tick=39, actor_id=2, npc="runner_b")],
        40: [
            act(acts.MoveTo((1500, 900)), tick=40, seq=2, actor=2),
            record(UNDER_TORCH, "floor", tick=40, seq=4, actor=9),
        ],
        52: [act(acts.Kindle(WALL_POINT, 5), tick=52, seq=3, actor=2)],  # expires at tick 57
        53: [act(acts.MoveTo((4500, 900)), tick=53, seq=4, actor=2)],
        54: [record(POST, "post", tick=54, seq=5, actor=9)],  # blocks the walk, replanned at tick 59
        62: [act(acts.Move((-1000, -1000)), tick=62, seq=5, actor=2)],  # slides west along wall_south from tick 67
        72: [act(acts.Move(None), tick=72, seq=6, actor=2)],
    }


def start(
    docs: WorldDocuments | None = None,
    *,
    config: SimConfig = T3,
    laws: Sequence[Law] = DEFAULT_LAWS,
    rows: Sequence[Row] = (),
    needs: NeedRegistry | None = None,
    producer: Producer | None = None,
) -> Simulation:
    """``docs``' world at construction, under ``laws`` (the splitting bar's reversed tuple, say), with ``rows`` and
    ``needs`` (none: no need; the game passes `maxim_overdrive.data.needs`, as the replay golden does)."""
    docs = documents() if docs is None else docs
    needs = no_needs(config) if needs is None else needs
    return Simulation.from_documents(
        docs, dx_m=DX_M, config=config, needs=needs, laws=laws, rows=rows, producer=producer
    )


def logged(schedule: Mapping[int, Sequence[Record]], sim: Simulation | None = None) -> dict[int, list[Record]]:
    """``schedule`` as a recorder writes it in ``sim``'s world (`start()`'s by default): each join stamped with the two
    lanes it opens there (`npc_lanes.md` §2), every other record as it is."""
    sim = start() if sim is None else sim

    def written(r: Record) -> Record:
        return r.stamped(sim.lanes.joining(r.body_key, r.bindings)) if isinstance(r, Join) else r

    return {t: [written(r) for r in records] for t, records in schedule.items()}


def unnamed() -> Simulation:
    """The alley's world built without its documents (`from_scene`): a simulation with no identity to log."""
    inputs = build(documents(), tick_us=T3.tick_us)
    return Simulation.from_scene(
        inputs.scene,
        inputs.materials,
        dx_m=DX_M,
        config=T3,
        needs=no_needs(T3),
        limits=inputs.limits,
        catalogue=inputs.catalogue,
        body=inputs.body,
    )


def recorder(simulation: Simulation, sink: Callable[[str], None], *, segment: int = 0) -> Recorder:
    return Recorder(simulation, root_id=ROOT_ID, segment=segment, run_seed=RUN_SEED, environment=ENVIRONMENT, sink=sink)


class Tape:
    """A recorder's sink: the log's text, line by line."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def __call__(self, line: str) -> None:
        self.lines.append(line)

    @property
    def text(self) -> str:
        return "".join(self.lines)


def run(recorder: Recorder, ticks: int, schedule: Mapping[int, list[Record]], *, first: int = 1) -> list[TickReport]:
    return [recorder.step(schedule.get(t, [])) for t in range(first, first + ticks)]


def recorded(ticks: int = TICKS, schedule: Mapping[int, list[Record]] | None = None) -> tuple[str, list[TickReport]]:
    """The scripted session recorded from construction: the log's text and each tick's report."""
    tape = Tape()
    reports = run(recorder(start(), tape), ticks, session() if schedule is None else schedule)
    return tape.text, reports


Plant = Callable[[], None]
