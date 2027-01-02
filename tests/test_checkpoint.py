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
from tests._sim import make, no_fuel, no_needs, record, world_of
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
    return make(SCENE, MATERIALS, dx_m=dx_m, limits=LIMITS)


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
# construction, each record's tick (2, 7, 8, 11), mid-interval (3), a physics tick (5) and the tick after the strike
@pytest.mark.parametrize("at", [0, 2, 3, 5, 7, 8, 11, 12])
def test_a_restore_matches_the_live_run_on_every_tick_after_it(dx_m, at):
    live = _sim(dx_m)
    _run(live, at)
    checkpoint = live.checkpoint()
    assert checkpoint.tick == at + 1
    restored = Simulation.restore(checkpoint, tables={})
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
    restored = Simulation.restore(sim.checkpoint(), tables={})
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
    restored = Simulation.restore(live.checkpoint(), tables={})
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
        Simulation.restore(bad, tables={})
    exposure = dataclasses.replace(good, closed=())  # a closed segment lost: source_exposure's member moves
    with pytest.raises(ValueError, match="does not match its digests"):
        Simulation.restore(exposure, tables={})


def test_a_checkpoint_shares_read_only_arrays_and_restores_more_than_once():
    sim = _sim(0.2)
    _run(sim, 3)
    checkpoint = sim.checkpoint()
    grid = world_of(sim).grid
    assert checkpoint.fields["temperature"] is grid.temperature  # nothing copied: the owners are read-only
    assert all(not a.flags.writeable for a in checkpoint.fields.values())
    with pytest.raises(dataclasses.FrozenInstanceError):
        checkpoint.tick = 1  # type: ignore[misc]
    one, two = Simulation.restore(checkpoint, tables={}), Simulation.restore(checkpoint, tables={})
    assert world_of(one).grid is not world_of(two).grid  # each restore builds cells of its own
    assert [r.digest for r in _run(one, 9)] == [r.digest for r in _run(two, 9)] == [r.digest for r in _run(sim, 9)]


def test_a_checkpoint_is_taken_at_rest():
    grid = SCENE.build(MATERIALS, dx_m=0.2)
    world = World(grid, limits=LIMITS, fuel=no_fuel())
    sim = _sim(0.2)
    with constructing(grid), pytest.raises(ValueError, match="at rest"):
        take(world, sim._exposure, tick=1, config=T3, frame=sim.frames.latest, members=(), named=None, bodies=None)


def test_a_mid_run_state_is_refused_as_an_authored_world():
    # Round 1 A2 and W1: the band-aid's defect, measured at the checklist's case (a lit crate, 20 ticks, 28.6 °C
    # published at tick 0). A checkpoint's world is not authored, so it enters only through restore.
    sim = _sim(0.2)
    _run(sim, 20)
    with pytest.raises(ValueError, match="enters through restore"):
        Simulation(sim.checkpoint().world(), config=T3, needs=no_needs(T3))
    assert Simulation.restore(sim.checkpoint(), tables={}).frames.latest.tick == sim.frames.latest.tick


def test_a_restore_after_a_publication_that_raised_republishes_the_frame_the_run_showed(monkeypatch):
    # Round 1 D1: tick 11's strike commits but its publication raises, so the run's last frame (tick 10's) doesn't
    # show the crater. A restore republishes that frame as it was, not tick 10's stamp on tick 11's cells.
    sim = _sim(0.2)
    _run(sim, 10)
    shown = sim.frames.latest
    real = Simulation._publish

    def raising(self, tick, work):
        raise RuntimeError("publication failed")

    monkeypatch.setattr(Simulation, "_publish", raising)
    with pytest.raises(RuntimeError, match="publication failed"):
        _run(sim, 11)
    monkeypatch.setattr(Simulation, "_publish", real)
    restored = Simulation.restore(sim.checkpoint(), tables={})
    assert restored.frames.latest is shown
    later_live, later_restored = _run(sim, UNTIL), _run(restored, UNTIL)
    assert [r.digest for r in later_live] == [r.digest for r in later_restored]
    _same_cells(sim, restored)


@pytest.mark.parametrize(
    ("change", "match"),
    [
        (lambda c: {"tick": 0}, "holds a frame from tick"),
        (
            lambda c: {"frame": dataclasses.replace(c.frame, cells=dataclasses.replace(c.frame.cells, tick=c.tick))},
            "holds a frame from tick",
        ),
        (lambda c: {"exposure_start": c.tick + 1}, "starts after its tick"),
        (lambda c: {"live": tuple((k, v, c.tick + 1) for k, v, _ in c.live)}, "starts after its tick"),
        (lambda c: {"frame": _other_grid_frame()}, "not of its grid and clock"),
        (
            lambda c: {"config": dataclasses.replace(c.config, tick_us=c.config.tick_us // 2)},
            "not of its grid and clock",
        ),
        (
            lambda c: {"frame": dataclasses.replace(c.frame, cells=dataclasses.replace(c.frame.cells, sequence=9))},
            "more frames before it than ticks",
        ),
        (lambda c: {"sources": {}}, "are not its live source values"),
        (lambda c: {"regions": tuple(reversed(c.regions))}, "1 to n in naming order"),
        (
            lambda c: {"regions": tuple((n, dataclasses.replace(e, solid=not e.solid)) for n, e in c.regions)},
            "does not match its digests",
        ),
        (
            lambda c: {"frame": dataclasses.replace(c.frame, object_only=frozenset({c.regions[0][0]}))},
            "other object-only regions than its fuel store",
        ),
    ],
    ids=[
        "tick",
        "frame-tick",
        "exposure-start",
        "live-since",
        "frame-grid",
        "frame-clock",
        "frame-sequence",
        "sources",
        "region-ids",
        "solid",
        "object-only",  # review W-2: a frame's derived set must be its fuel store's
    ],
)
def test_a_checkpoint_whose_parts_disagree_is_refused(change, match):
    # Round 1 W2, D3, A9: what the member digests can't see is held by Checkpoint.check; what they can, by restore.
    sim = _sim(0.2)
    _run(sim, 8)
    good = sim.checkpoint()
    with pytest.raises(ValueError, match=match):
        Simulation.restore(dataclasses.replace(good, **change(good)), tables={})


def _other_grid_frame():
    """A published frame from a run at another spacing (delta DW1: a 0.1 m frame restored into a 0.2 m world)."""
    other = _sim(0.1)
    _run(other, 8)
    return other.frames.latest
