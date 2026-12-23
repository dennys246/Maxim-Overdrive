"""The test-only need through a whole simulation (bodies.md §8.4): a joined body's ``probe`` store drains in the
needs table, digest member 8 and the header's registry digest carry it, a run replays bit for bit and restores
mid-run, a world built without the need refuses its log, a store law steps on a tick that opens no cell window
(O195), and the store holds at empty past depletion."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from simcore.core.body.needs.run import NeedLaw
from simcore.core.body.needs.run import laws as need_laws
from simcore.core.body.spec import BodyInstance
from simcore.core.config import T3
from simcore.core.fields import FIELDS as FIELDS_OF_CELLS
from simcore.core.grid import MaterialGrid
from simcore.core.lines import Leave
from simcore.core.physics import Physics, UnstableAtTick
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.host.intent_log import read_log
from simcore.host.replay import replay
from tests._log import ENVIRONMENT, Tape, join, recorder, run, start
from tests._needs import probe_registry
from tests.test_determinism import MATERIALS

FIELDS = ["probe.level", "probe.draw", "probe.draw.sum", "probe.capacity"]


def _joined() -> Simulation:
    sim = start(needs=probe_registry())
    (joined,) = sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes
    assert joined.success, joined
    return sim


def _level(sim: Simulation) -> float:
    return float(sim.checkpoint().bodies.points["probe.level"][1][0])  # type: ignore[attr-defined]


def _quiet(sim: Simulation, ticks: int) -> None:
    for _ in range(ticks):
        sim.step([])


def test_a_joined_body_s_store_drains_in_the_needs_table():
    sim = _joined()
    _quiet(sim, 59)  # ticks 2 to 60: six cadence steps of 1 s at 0.1 g/s
    assert _level(sim) == pytest.approx(9.4, abs=1e-12)
    needs = sim.frames.latest.bodies.needs
    assert {name: column.tolist() for name, column in needs.items()} == {
        "actor_id": [1], "store": [1], "value": [9],  # 9.4 g at 1/1, rounded half to even
    }  # fmt: skip
    assert sim.checkpoint().bodies.points["probe.capacity"][1].tolist() == [pytest.approx(0.5 * 9.4 / 100.0)]  # type: ignore[attr-defined]


def test_member_8_digests_each_need_field_between_the_actors_and_the_items():
    names = [m.name for m in _joined().checkpoint().members]
    assert names[names.index("actors") + 1 : names.index("items")] == FIELDS


def test_the_need_moves_the_header_s_registry_and_its_laws_but_nothing_else():
    ours, theirs = start(needs=probe_registry()).identity, start().identity
    assert sorted(k for k in ours if ours[k] != theirs[k]) == ["laws", "registry"]
    assert ours["laws"][-2:] == [  # type: ignore[index]
        {"name": "need/probe", "version": 1, "cadence": "per_tick"},
        {"name": "coupling/probe_coupling", "version": 1, "cadence": "per_tick"},
    ]


def test_a_need_parameter_alone_moves_the_registry_digest():
    registry = probe_registry()
    (need,) = registry.needs
    store = need.file.stores["level"]
    faster = dataclasses.replace(store, params={"rate": {"value": 0.2, "unit": "g/s"}})
    other = dataclasses.replace(need.file, stores={"level": faster})
    from simcore.core.body.needs.registry import NeedRegistry  # noqa: PLC0415

    moved = NeedRegistry(((other, None),), [(c.file, c.module) for c in registry.couplings], tick_us=registry.tick_us)
    assert start(needs=moved).identity["registry"] != start(needs=registry).identity["registry"]


def test_a_need_run_replays_bit_for_bit_and_a_world_without_the_need_refuses_its_log():
    tape = Tape()
    reports = run(recorder(start(needs=probe_registry()), tape), 30, {1: [join(1, tick=1, key="runner_a")]})
    assert reports[0].outcomes[0].success
    result = replay(read_log(tape.text), start(needs=probe_registry()), environment=ENVIRONMENT)
    assert (result.ticks, result.first_difference) == (30, None)
    with pytest.raises(Refused, match="registry") as caught:
        replay(read_log(tape.text), start(), environment=ENVIRONMENT)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_run_restored_mid_need_steps_as_the_live_run_does():
    live = _joined()
    _quiet(live, 14)
    restored = Simulation.restore(live.checkpoint())
    for _ in range(16):
        assert restored.step([]).digest == live.step([]).digest


def test_a_store_law_steps_on_a_tick_that_opens_no_cell_window():
    sim = _joined()
    while sim.tick % sim.config.physics_every == 0:
        sim.step([])
    before = sim.checkpoint().bodies.points["probe.draw.sum"][1][0]  # type: ignore[attr-defined]
    report = sim.step([])
    assert (report.physics, report.work.windows_opened, report.work.cells_copied) == (False, 0, 0)
    assert sim.checkpoint().bodies.points["probe.draw.sum"][1][0] > before  # type: ignore[attr-defined]


def test_a_join_whose_instance_starts_a_store_outside_its_bounds_is_refused_and_writes_nothing():
    sim = start(needs=probe_registry())
    over = BodyInstance.read(
        {"version": 1, "skin_lab": {"l": 6500, "a": 1200, "b": 1800}, "clothing_lab": {"l": 3000, "a": -500, "b": 900},
         "initial_stores": [{"need": "probe", "store": "level", "value": 100.5}]}
    )  # fmt: skip
    line = dataclasses.replace(join(1, tick=sim.tick, key="runner_a"), instance=over)
    (refused,) = sim.step([line]).outcomes
    assert refused.code is RefusalCode.OUT_OF_RANGE
    assert sim.frames.latest.bodies.actors["actor_id"].tolist() == []
    assert all(rows == {} for rows in sim.checkpoint().bodies.points.values())  # type: ignore[attr-defined]


def test_the_store_holds_at_empty_past_depletion():
    sim = _joined()
    _quiet(sim, 1200)  # 120 s at 0.1 g/s from 10 g: empty at 100 s
    assert _level(sim) == 0.0
    assert sim.frames.latest.bodies.needs["value"].tolist() == [0]
    assert np.isfinite(sim.checkpoint().bodies.points["probe.capacity"][1]).all()  # type: ignore[attr-defined]


def test_a_need_law_counts_its_substeps_and_no_cell_substeps():
    sim = _joined()
    work = sim.step([]).work
    substeps, cells = dict(work.substeps), dict(work.cell_substeps)
    assert (substeps["need/probe"], cells.get("need/probe", 0)) == (1, 0)


def test_a_per_tick_law_stable_only_below_the_tick_raises_and_the_tick_changes_nothing(monkeypatch):
    sim = _joined()
    before, tick = sim.checkpoint().members, sim.tick
    monkeypatch.setattr(NeedLaw, "stable_dt", lambda self, grid, state: sim.config.tick_seconds / 2)
    with pytest.raises(UnstableAtTick, match=r"need/probe is stable to 0\.05 s, under the 0\.1 s tick"):
        sim.step([])
    assert (sim.tick, sim.checkpoint().members) == (tick, before)


def test_the_need_laws_step_after_the_shipped_laws_need_order_then_couplings():
    names = [law["name"] for law in start(needs=probe_registry()).identity["laws"]]  # type: ignore[attr-defined]
    shipped = [law["name"] for law in start().identity["laws"]]  # type: ignore[attr-defined]
    assert names == [*shipped, "need/probe", "coupling/probe_coupling"]


def test_a_leaver_s_store_rows_go_with_its_body():
    sim = _joined()
    (left,) = sim.step([Leave(apply_tick=sim.tick, actor_id=1)]).outcomes
    assert left.success, left
    assert all(rows == {} for rows in sim.checkpoint().bodies.points.values())  # type: ignore[attr-defined]


def test_a_registry_at_another_tick_than_the_world_s_is_refused():
    with pytest.raises(ValueError, match="need registry is at 200000 us a tick"):
        start(needs=probe_registry(tick_us=2 * T3.tick_us))


def test_a_checkpoint_whose_store_fields_are_not_its_registry_s_is_refused():
    checkpoint = _joined().checkpoint()
    bodies = dataclasses.replace(checkpoint.bodies, points={})  # type: ignore[type-var]
    with pytest.raises(ValueError, match="not its need registry's"):
        Simulation.restore(dataclasses.replace(checkpoint, bodies=bodies))


def test_a_store_law_run_without_the_store_s_window_raises():
    registry = probe_registry()
    grid = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    orchestrator = Physics(grid, need_laws(registry), fields=(*FIELDS_OF_CELLS, *registry.fields))
    with pytest.raises(RuntimeError, match="writes the body store"):
        orchestrator.run_tick(T3.tick_seconds, cells=False, tick=1)
