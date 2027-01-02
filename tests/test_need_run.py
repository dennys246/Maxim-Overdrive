"""The test-only need through a whole simulation (bodies.md §8.4): a joined body's ``probe`` store drains in the
needs table, digest member 8 and the header's registry digest carry it, a run replays bit for bit and restores
mid-run, a world built without the need refuses its log, a store law steps on a tick that opens no cell window
(O195), and the store holds at empty past depletion."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from simcore.core.body.needs.module import ControlStep, PlantStep
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.needs.run import EffectorOutOfRange, NeedLaw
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
from tests._needs import Meter, SetsAndReads, Steers, need_file, probe_file, probe_registry
from tests.test_determinism import MATERIALS

FIELDS = [
    "tissue.skin", "probe.level", "probe.draw", "probe.draw.sum", "probe.period.ticks", "probe.heat", "probe.capacity"
]  # fmt: skip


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


# The `linear` step's error in grams at the probe's values (10 g, 0.1 g/s, a period of at most 1 s), derived: the
# period rounds once (half an ulp of 1 s, which the 0.1 g/s rate scales to under 0.1 eps g), the product rate times
# period once (half an ulp of 0.1 g) and the difference once (half an ulp of 10 g, 4 eps g), so a step is off by
# under 6 eps g (eps = 2^-52) and n steps by under 6n eps g. A bar adds one more for its own reference float's rounding
# (half an ulp of 10 g at most) (Physics N3, PR 3a's review; delta Physics NIT 1).
STEP_ERROR_G = 6 * float(np.finfo(float).eps)


def test_a_joined_body_s_store_drains_in_the_needs_table():
    sim = _joined()
    _quiet(sim, 59)  # ticks 2 to 60: six cadence steps of 1 s at 0.1 g/s
    assert _level(sim) == pytest.approx(9.4, rel=0.0, abs=7 * STEP_ERROR_G)  # six steps, and the bar's own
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


def _changed(part: str) -> NeedRegistry:
    """The probe registry with one input of its digest changed: a need's store parameter or cadence, or a coupling's
    parameter or cadence."""
    registry = probe_registry()
    (need,) = registry.needs
    (coupling,) = registry.couplings
    nf, cf = need.file, coupling.file
    if part == "need rate":
        faster = dataclasses.replace(nf.stores["level"], params={"rate": {"value": 0.2, "unit": "g/s"}})
        nf = dataclasses.replace(nf, stores={"level": faster})
    elif part == "need cadence":
        nf = dataclasses.replace(nf, law={**nf.law, "cadence_s": 0.5})
    elif part == "coupling gain":
        cf = dataclasses.replace(cf, params={"gain": {"value": 0.25, "unit": "1"}})
    else:
        cf = dataclasses.replace(cf, law={**cf.law, "cadence_s": 0.5})
    return NeedRegistry(((nf, None),), ((cf, coupling.module),), tick_us=registry.tick_us)


@pytest.mark.parametrize("part", ["need rate", "need cadence", "coupling gain", "coupling cadence"])
def test_each_need_or_coupling_parameter_alone_moves_the_registry_digest(part):
    """Determinism F6 (PR 3a's review): every input of the header's `registry` digest moves it, the rest unchanged."""
    moved, same = start(needs=_changed(part)).identity, start(needs=probe_registry()).identity
    assert moved["registry"] != same["registry"]
    assert {k: v for k, v in moved.items() if k not in ("registry", "laws")} == {
        k: v for k, v in same.items() if k not in ("registry", "laws")
    }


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
    restored = Simulation.restore(live.checkpoint(), tables={})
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
        Simulation.restore(dataclasses.replace(checkpoint, bodies=bodies), tables={})


def test_a_store_law_run_without_the_store_s_window_raises():
    registry = probe_registry()
    grid = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2)
    orchestrator = Physics(grid, need_laws(registry, archetypes=()), fields=(*FIELDS_OF_CELLS, *registry.fields))
    with pytest.raises(RuntimeError, match="writes the body store"):
        orchestrator.run_tick(T3.tick_seconds, cells=False, tick=1)


def test_a_joiner_reads_another_need_s_store_as_its_join_set_it_though_that_need_stepped_first():
    """Delta Architecture S1, Bio-faithful S1 (PR 3a): on a due tick ``alpha`` steps before ``beta`` and sets its own
    store to 3; ``beta`` must still read the joiner's ``alpha.level`` as the join set it, 10, as it does for a body
    that was there, so need order changes no result."""
    alpha = SetsAndReads("alpha", reads=("beta.level",), value=3.0)
    beta = SetsAndReads("beta", reads=("alpha.level",), value=4.0)
    files = (need_file("alpha", law="meter", cadence_s=0.1), need_file("beta", law="meter", cadence_s=0.1))
    sim = start(needs=NeedRegistry(((files[0], alpha), (files[1], beta)), (), tick_us=T3.tick_us))
    (joined,) = sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes
    assert joined.success, joined
    assert [g[3] for g in alpha.given] == [(10.0,)]
    assert [g[3] for g in beta.given] == [(10.0,)]


def test_a_joiner_s_first_effector_mean_is_over_the_ticks_it_lived():
    """Delta Bio-faithful S2 (PR 3a): the period and the effector's sum both count from the join, so a body joining at
    tick 9 of a 1 s cadence is stepped at tick 10 over two ticks with its draw's mean, not a tenth of it twice over."""
    meter = Meter("probe")
    sim = start(needs=NeedRegistry(((need_file("probe", law="meter", cadence_s=1.0), meter),), (), tick_us=T3.tick_us))
    _quiet(sim, 9 - sim.tick)
    (joined,) = sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes
    assert joined.success, joined
    _quiet(sim, 1)  # tick 10, the cadence's (the join applied at tick 9)
    ((dt_s, mean, _, _),) = meter.given
    assert dt_s == 2.0 * T3.tick_seconds  # the period: the ticks lived times the tick, one product, as the law forms it
    assert mean == 1.0  # the draw's initial held both ticks: its sum, 2 x 0.1, over that same period


@pytest.mark.parametrize(("join_tick", "lived"), [(10, 1), (9, 2), (1, 10)])
def test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period(join_tick, lived):
    """O263 R1: a body that joins mid-period, on a cadence tick included, is stepped at the period's end over the
    ticks it lived, reading its own rows as its join set them; 10 g at 0.1 g/s loses 0.01 g a tick."""
    sim = start(needs=probe_registry())
    _quiet(sim, join_tick - sim.tick)
    (joined,) = sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes
    assert joined.success, joined
    _quiet(sim, 10 - join_tick)  # to the end of tick 10, the probe's first cadence tick
    assert _level(sim) == pytest.approx(
        10.0 - 0.01 * lived, rel=0.0, abs=2 * STEP_ERROR_G
    )  # one step, and the bar's own
    assert sim.checkpoint().bodies.points["probe.period.ticks"][1].tolist() == [0.0]  # type: ignore[attr-defined]


# -- the plant and its stand-in (O263 R3; PR 1's Bio-faithful SF-2, SF-3) ---------------------------------------------


def test_the_plant_is_handed_no_stand_in_no_band_and_no_command_and_the_stand_in_no_band_and_no_store():
    """The rule is structural: what each half is handed is all it can read. A plant that could read ``stand_in`` folds
    an NPC's set point into the world's physics, and a stand-in that reads a band moves an NPC's threshold into the
    world (plants: a ``bands`` or ``stand_in`` field on `PlantStep`, or ``bands`` on `ControlStep`, each red)."""
    plant = {f.name for f in dataclasses.fields(PlantStep)}
    control = {f.name for f in dataclasses.fields(ControlStep)}
    assert plant == {"dt_s", "specs", "params", "stores", "means", "plant", "reads", "exchanges", "body", "booked"}
    assert control == {"stand_in", "ranges", "stores", "reads", "effectors"}


def _mean_of(value: float, ticks: int) -> float:
    total = 0.0
    for _ in range(ticks):
        total += value * T3.tick_seconds
    return total / (float(ticks) * T3.tick_seconds)


def _steered(module: Steers) -> Simulation:
    file = need_file(module.name, law="meter", cadence_s=1.0)
    sim = start(needs=NeedRegistry(((file, module),), (), tick_us=T3.tick_us))
    (joined,) = sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes
    assert joined.success, joined
    return sim


def test_the_stand_in_reads_the_store_as_its_tick_leaves_it_and_the_next_period_obeys_its_commands():
    """As an agent reads tick T's frame, its command first obeyed by T+1's plant (O277 amendment 6; D3, BF3c-2).
    Plant: hand `ControlStep` the store as the tick found it, as before D3, and it sees [10, 9] (red, measured)."""
    steers = Steers("probe", command=2.5)
    sim = _steered(steers)
    _quiet(sim, 21 - sim.tick)  # through tick 20: two cadence ticks, 10 and 20
    assert steers.saw == [9.0, 8.0]  # the store after each tick's plant took 1 g, from the join's 10 g
    # the first period obeys the join's draw, the next the command: each mean is the law's running sum, one value
    # times the tick added ten times, over the period it lived, ten ticks times the tick
    assert [g[1] for g in steers.given] == [_mean_of(1.0, 10), _mean_of(2.5, 10)]
    assert sim.checkpoint().bodies.points["probe.draw"][1].tolist() == [2.5]  # type: ignore[attr-defined]


@dataclasses.dataclass(frozen=True)
class Peeks(Steers):
    """A `Steers` that reads another need's field and records what its stand-in was handed."""

    handed: list[tuple[tuple[str, ...], tuple[str, ...]]] = dataclasses.field(default_factory=list, compare=False)

    def control(self, s: ControlStep) -> None:
        self.handed.append((tuple(s.stores), tuple(s.reads)))


@pytest.mark.parametrize(("sensed", "expected"), [(("level",), ("level",)), ((), ())])
def test_a_stand_in_is_handed_only_perceivable_stores_and_reads(sensed, expected):
    """O278: what an agent couldn't sense, its stand-in isn't handed, so a stand-in moving into Maxim at M20 needs no
    field Maxim can't have. ``probe.draw.sum`` is declared read and never perceivable (plant: hand `ControlStep` every
    declared read and store, and both cases go red, measured)."""
    peeks = Peeks("meter", reads=("probe.draw.sum",), perceivable=sensed)
    file = need_file("meter", law="meter", cadence_s=1.0)
    sim = start(needs=NeedRegistry(((file, peeks), (probe_file(), None)), (), tick_us=T3.tick_us))
    assert sim.step([join(1, tick=sim.tick, key="runner_a")]).outcomes[0].success
    _quiet(sim, 11 - sim.tick)
    assert peeks.handed == [(expected, ())]


def test_a_stand_in_is_never_handed_a_store_it_can_write():
    sim = _steered(Steers("probe", writes_store=True))
    with pytest.raises(ValueError, match="read-only"):
        _quiet(sim, 11 - sim.tick)  # through tick 10, the first cadence tick


def test_a_command_past_its_effector_s_range_after_the_stand_in_raises():
    sim = _steered(Steers("probe", command=6.5))  # the probe's draw ranges over [0, 6] g/min
    with pytest.raises(EffectorOutOfRange, match="effector draw left \\[0, 6\\] for actor 1"):
        _quiet(sim, 11 - sim.tick)  # through tick 10, the first cadence tick
