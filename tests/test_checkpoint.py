"""A loaded state (sim_core.md §2, §3, §7, §9): a checkpoint taken between ticks restores at its own tick, and every
tick after it has the live run's digest, work counters and frame, mid-interval and across douses, re-ignites and
strikes. The caches and member digests are built eagerly on load, so a lazy build would show here as a counter that
differs (checklist "Step 5a" §2, §3, §7, §9)."""

from __future__ import annotations

import dataclasses
from collections.abc import Mapping, Sequence

import numpy as np
import pytest

from simcore.core.checkpoint import take
from simcore.core.intents import Action, Extinguish, Ignite, LogRecord, Strike
from simcore.core.readonly import frozen
from simcore.core.scene import constructing
from simcore.core.simulation import T3, Simulation, TickReport
from simcore.core.world import World
from tests._sim import record, world_of
from tests.conftest import FAST_SPACINGS
from tests.test_determinism import FIRE_W, LIMITS, MATERIALS, SCENE

UNTIL = 16  # three physics steps and a bit, at T3's five ticks a step

# A fire lit at tick 2, doused at 7, re-lit under its key at half the power and a new radius at 8, and a strike at 11:
# every way §3's energy rule closes a segment, inside a physics interval.
RECORDS: Mapping[int, Sequence[Action]] = {
    2: (Ignite(power_w=FIRE_W, radius_m=0.3),),
    7: (Extinguish(),),
    8: (Ignite(power_w=FIRE_W / 2, radius_m=0.5),),
    11: (Strike(energy_j=2.0e7, sigma_m=0.2, point_m=None),),
}


def _sim(dx_m: float) -> Simulation:
    return Simulation.from_scene(SCENE, MATERIALS, dx_m=dx_m, config=T3, limits=LIMITS)


def _batch(sim: Simulation, records: Mapping[int, Sequence[Action]]) -> list[LogRecord]:
    return [record(a, "crate", tick=sim.tick, seq=i) for i, a in enumerate(records.get(sim.tick, ()))]


def _run(sim: Simulation, until: int, records: Mapping[int, Sequence[Action]] = RECORDS) -> list[TickReport]:
    return [sim.step(_batch(sim, records)) for _ in range(until - sim.tick + 1)]


def _same_cells(a: Simulation, b: Simulation) -> None:
    fa, fb = a.frames.latest, b.frames.latest
    assert (fa.sequence, fa.tick, fa.time_s) == (fb.sequence, fb.tick, fb.time_s)
    for name in fa.cells.fields:
        assert np.array_equal(fa.cells.fields[name], fb.cells.fields[name]), name
    assert fa.cells.regions == fb.cells.regions


@pytest.mark.parametrize("dx_m", FAST_SPACINGS)
@pytest.mark.parametrize("at", [0, 3, 5, 7, 8, 12])  # construction, mid-interval, a physics tick, each record's tick
def test_a_restore_matches_the_live_run_on_every_tick_after_it(dx_m, at):
    live = _sim(dx_m)
    _run(live, at)
    checkpoint = live.checkpoint()
    assert checkpoint.tick == at + 1
    restored = Simulation.restore(checkpoint)
    _same_cells(live, restored)
    for a, b in zip(_run(live, UNTIL), _run(restored, UNTIL), strict=True):
        assert a.tick == b.tick
        assert a.digest == b.digest, a.tick
        assert a.work == b.work, a.tick  # the same caches built, the same members rehashed, the same cells copied
        assert a.outcomes == b.outcomes
    _same_cells(live, restored)


def test_a_loaded_state_publishes_its_first_frame_at_its_own_tick():
    sim = _sim(0.2)
    assert (sim.frames.latest.sequence, sim.frames.latest.tick) == (0, 0)  # frame 0 is the authored world
    _run(sim, 4)  # tick 2's record publishes one frame; ticks 3 and 4 are quiet
    assert (sim.frames.latest.sequence, sim.frames.latest.tick) == (1, 2)
    restored = Simulation.restore(sim.checkpoint())
    first = restored.frames.latest
    assert (first.sequence, first.tick, first.time_s) == (1, 2, 0.2)  # the frame the run last published, not frame 0
    assert restored.tick == sim.tick == 5
    sim.step(())
    restored.step(())
    assert (restored.frames.latest.sequence, restored.frames.latest.tick) == (sim.frames.latest.sequence, 5) == (2, 5)


def test_re_ignites_then_a_checkpoint_replays_the_live_runs_rebuilds():
    # Checklist §7 (Perf S4): caches hold only the current sources' entries, so a radius the checkpoint's state
    # doesn't hold rebuilds after a restore exactly as it does live. Tick 5's physics step clears the 0.3 m value's
    # segment, so after tick 6 the caches hold 0.5 m alone, and tick 7's 0.3 m must rebuild.
    radii = {1: 0.3, 6: 0.5, 7: 0.3}
    records = {t: (Ignite(power_w=FIRE_W, radius_m=r),) for t, r in radii.items()}
    live = _sim(0.2)
    _run(live, 6, records)
    restored = Simulation.restore(live.checkpoint())
    a, b = _run(live, 10, records), _run(restored, 10, records)
    assert [r.work.rebuilds for r in a] == [r.work.rebuilds for r in b]
    assert any(r.work.rebuilds for r in a)  # the re-ignite at 0.3 m rebuilt something: the comparison is not empty


def test_a_checkpoint_whose_state_does_not_match_its_digests_is_refused():
    sim = _sim(0.2)
    _run(sim, 7)  # tick 7's douse closed a segment of the step that ends at tick 10
    good = sim.checkpoint()
    assert good.closed
    hot = frozen(np.full(good.shape, 99.0))
    bad = dataclasses.replace(good, fields={**good.fields, "temperature": hot})
    with pytest.raises(ValueError, match="does not match its digests"):
        Simulation.restore(bad)
    exposure = dataclasses.replace(good, closed=())  # a closed segment lost: source_exposure's member moves
    with pytest.raises(ValueError, match="does not match its digests"):
        Simulation.restore(exposure)
    Simulation.restore(good)  # the refusals left the good one usable


def test_a_checkpoint_shares_read_only_arrays_and_restores_more_than_once():
    sim = _sim(0.2)
    _run(sim, 3)
    checkpoint = sim.checkpoint()
    grid = world_of(sim).grid
    assert checkpoint.fields["temperature"] is grid.temperature  # nothing copied: the owners are read-only
    assert all(not a.flags.writeable for a in checkpoint.fields.values())
    with pytest.raises(dataclasses.FrozenInstanceError):
        checkpoint.tick = 1  # type: ignore[misc]
    one, two = Simulation.restore(checkpoint), Simulation.restore(checkpoint)
    assert world_of(one).grid is not world_of(two).grid  # each restore builds cells of its own
    assert [r.digest for r in _run(one, 9)] == [r.digest for r in _run(two, 9)] == [r.digest for r in _run(sim, 9)]


def test_a_checkpoint_is_taken_at_rest():
    grid = SCENE.build(MATERIALS, dx_m=0.2)
    world = World(grid, limits=LIMITS)
    sim = _sim(0.2)
    with constructing(grid), pytest.raises(ValueError, match="at rest"):
        take(world, sim._exposure, tick=1, config=T3, frame_sequence=0, frame_tick=0, members=())
