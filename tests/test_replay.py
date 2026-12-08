"""Tier-1 replay (boundaries.md §6.2, §6.3) and bar 4 (sim_core.md §11): replay with ``maxim`` blocked gives an equal
digest on every tick, from construction and from a checkpoint; and the first replay golden (§12), committed at
`tests/fixtures/replay/v0/alley.log`, replays.

Regenerate the golden only on a recorded content or environment change, in a commit that says which (§6.3):
``.venv/bin/python -m tests.test_replay`` rewrites it from the scripted session in `tests/_log.py`.
"""

from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import numpy as np
import pytest

from simcore.core import heat
from simcore.core.config import T3
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.host.environment import capture
from simcore.host.intent_log import Recorder, read_log
from simcore.host.replay import header, replay
from tests._log import DX_M, ENVIRONMENT, ROOT_ID, Tape, build, documents, recorded, run, session, start

GOLDEN = Path(__file__).resolve().parent / "fixtures" / "replay" / "v0" / "alley.log"


@pytest.fixture
def no_maxim(monkeypatch):
    """``maxim`` blocked from import (foundations TB2-S4): a replay that reached for it would raise ImportError."""
    for name in [n for n in sys.modules if n == "maxim" or n.startswith("maxim.")]:
        monkeypatch.setitem(sys.modules, name, None)
    monkeypatch.setitem(sys.modules, "maxim", None)
    with pytest.raises(ImportError):
        __import__("maxim")


def _replayed(text: str):
    return replay(read_log(text), start()[0], documents(), environment=ENVIRONMENT)


# -- bar 4 ------------------------------------------------------------------------------------------------------------


@pytest.mark.usefixtures("no_maxim")
def test_bar_4_replay_from_construction_equals_every_tick():
    text, reports = recorded()
    result = _replayed(text)
    assert result.exact, result
    assert result.ticks == len(reports) == 14


def _segment_from_checkpoint(at: int, ticks: int, schedule=None):
    """Segment 0 recorded to tick ``at``, a checkpoint, then segment 1 recorded from the restored simulation."""
    schedule = session() if schedule is None else schedule
    sim, head0 = start()
    run(Recorder(sim, head0, sink=Tape()), at - 1, schedule)
    checkpoint = sim.checkpoint()
    restored = Simulation.restore(checkpoint)
    head = header(
        documents(), restored, root_id=ROOT_ID, segment=1, first_tick=checkpoint.tick, environment=ENVIRONMENT
    )  # fmt: skip
    tape = Tape()
    run(Recorder(restored, head, sink=tape), ticks, schedule, first=at)
    return checkpoint, tape.text


@pytest.mark.usefixtures("no_maxim")
def test_bar_4_replay_from_a_checkpoint_equals_every_tick():
    checkpoint, text = _segment_from_checkpoint(at=4, ticks=10)  # restored mid physics step
    log = read_log(text)
    assert (log.header.doc["segment"], log.header.first_tick) == (1, 4)
    result = replay(log, Simulation.restore(checkpoint), documents(), environment=ENVIRONMENT)
    assert result.exact, result
    assert result.ticks == 10


def test_a_restored_state_that_differs_fails_the_segments_first_tick_digest():
    """The content-identity checklist's 6c item (O137): a segment replayed from another state at its tick fails at
    its first tick digest at the latest, so the log needs no slot for the state it starts from."""
    _, text = _segment_from_checkpoint(at=4, ticks=6)
    other = session()
    other[2] = [dataclasses.replace(other[1][0], apply_tick=2, seq=99, target="crate_far")]  # another state at 4
    sim, head0 = start()
    run(Recorder(sim, head0, sink=Tape()), 3, other)
    result = replay(read_log(text), Simulation.restore(sim.checkpoint()), documents(), environment=ENVIRONMENT)
    assert result.first_difference == 4


# -- what replay refuses and reports ----------------------------------------------------------------------------------


def test_a_replay_given_other_content_is_refused_before_any_tick():
    text, _ = recorded(ticks=3)
    docs = documents()
    materials = {**docs.materials, "materials": {**docs.materials["materials"]}}  # type: ignore[dict-item]
    wood = dict(materials["materials"]["wood"])  # type: ignore[index]
    materials["materials"]["wood"] = {**wood, "conductivity_w_mk": wood["conductivity_w_mk"] * 2}  # type: ignore[index]
    changed = dataclasses.replace(docs, materials=materials)
    with pytest.raises(Refused, match="content") as caught:
        replay(read_log(text), build(changed), changed, environment=ENVIRONMENT)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_log_recorded_under_the_reversed_law_tuple_is_refused():
    """Checklist §5: bar 3's reversed tuple is a different log, never replayed as the forward one."""
    text, _ = recorded(ticks=2)
    docs = documents()
    with pytest.raises(Refused, match="laws") as caught:
        replay(read_log(text), build(docs, laws=tuple(reversed(DEFAULT_LAWS))), docs, environment=ENVIRONMENT)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_replay_names_the_environment_entries_that_differ_and_is_then_not_exact():
    text, _ = recorded(ticks=3)
    other = {**ENVIRONMENT, "numpy": "9.9.9", "machine": "other"}
    result = replay(read_log(text), start()[0], documents(), environment=other)
    assert result.environment == ("machine", "numpy")
    assert result.first_difference is None
    assert not result.exact


def test_a_replay_starts_where_its_log_does():
    text, _ = recorded(ticks=3)
    sim = start()[0]
    sim.step([])
    with pytest.raises(ValueError, match="tick 1"):
        replay(read_log(text), sim, documents(), environment=ENVIRONMENT)


def _one_ulp_hotter(monkeypatch) -> None:
    """A one-quantum change in a law: heat leaves one cell one ulp hotter after every substep."""
    original = heat.substep

    def substep(grid, dt, power_w=None, faces=None):
        original(grid, dt, power_w, faces)
        grid.temperature.flat[0] = np.nextafter(grid.temperature.flat[0], np.inf)

    monkeypatch.setattr(heat, "substep", substep)


def test_replay_names_the_first_tick_a_one_quantum_law_change_moves(monkeypatch):
    """Bar 4 can fail: a law moved by one ulp, its name and version unchanged, is found at the first physics tick."""
    text, _ = recorded()
    _one_ulp_hotter(monkeypatch)
    assert _replayed(text).first_difference == 5  # physics runs every fifth tick (T3)


class Planted(RuntimeError):
    pass


def test_an_unpublished_tick_is_stepped_and_left_unchecked(monkeypatch):
    sim, head = start()
    tape = Tape()
    recorder = Recorder(sim, head, sink=tape)
    original = sim._publish

    def raise_once(tick, work):
        monkeypatch.setattr(sim, "_publish", original)
        raise Planted

    monkeypatch.setattr(sim, "_publish", raise_once)
    with pytest.raises(Planted):
        recorder.step(session()[1])
    run(recorder, 6, session(), first=2)
    result = _replayed(tape.text)
    assert (result.unchecked, result.first_difference, result.ticks) == ((1,), None, 7)


def _raise_in_tick_3s_window(monkeypatch, error: Exception | None = None) -> None:
    original = Simulation._run

    def _run(self, tick, batch, **kwargs):
        if tick == 3:
            raise Planted("window") if error is None else error
        return original(self, tick, batch, **kwargs)

    monkeypatch.setattr(Simulation, "_run", _run)


def _rolled_back_log(monkeypatch) -> str:
    sim, head = start()
    tape = Tape()
    recorder = Recorder(sim, head, sink=tape)
    run(recorder, 2, session())
    _raise_in_tick_3s_window(monkeypatch)
    with pytest.raises(Planted):
        recorder.step(session()[3])
    return tape.text


def test_a_rolled_back_tick_reproduces_when_the_replay_raises_the_same(monkeypatch):
    text = _rolled_back_log(monkeypatch)
    assert _replayed(text).first_difference is None  # the planted raise is still in place


def test_a_rolled_back_tick_that_commits_on_replay_is_a_difference(monkeypatch):
    text = _rolled_back_log(monkeypatch)
    monkeypatch.undo()
    assert _replayed(text).first_difference == 3


def test_a_replay_that_raises_something_else_raises_it(monkeypatch):
    text = _rolled_back_log(monkeypatch)
    monkeypatch.undo()
    _raise_in_tick_3s_window(monkeypatch, KeyError("other"))
    with pytest.raises(KeyError):
        _replayed(text)


def test_a_log_ending_mid_tick_replays_its_whole_ticks_and_reports_the_tail():
    text = recorded(ticks=8)[0]
    result = _replayed("".join(text.splitlines(keepends=True)[:-1]))
    assert (result.ticks, result.tail, result.first_difference) == (7, 2, None)


# -- the first replay golden (§12) ------------------------------------------------------------------------------------


def record_golden() -> str:
    """The scripted session, recorded with this machine's environment: the golden's text."""
    docs = documents()
    sim = docs.simulation(dx_m=DX_M, config=T3)
    head = header(docs, sim, root_id=ROOT_ID, segment=0, first_tick=1, environment=capture())
    tape = Tape()
    run(Recorder(sim, head, sink=tape), 14, session())
    return tape.text


@pytest.mark.usefixtures("no_maxim")
def test_the_committed_golden_replays_digest_for_digest_on_its_environment():
    """Equal digests are promised on the environment the golden was recorded on (CLAUDE.md, "Determinism"); on
    another, replay runs, says which entries differ, and promises only the outcome class, which no check measures
    yet (the review's open item). The golden's world must be today's, or the replay is refused: a content change
    regenerates it in a commit that says so."""
    log = read_log(GOLDEN.read_text())
    docs = documents()
    result = replay(log, docs.simulation(dx_m=DX_M, config=log.header.config), docs, environment=capture())
    assert result.ticks == 14
    if not result.environment:
        assert result.exact, result


def test_the_golden_is_the_scripted_session():
    """The golden's records are the session's, so regenerating it can't silently change what it covers."""
    log = read_log(GOLDEN.read_text())
    assert [b.records for b in log.batches] == [tuple(session().get(t, [])) for t in range(1, 15)]


if __name__ == "__main__":  # pragma: no cover - the golden's regeneration, run by hand on a recorded change
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(record_golden())
