"""Tier-1 replay (boundaries.md §6.2, §6.3) and bar 4 (sim_core.md §11): replay with ``maxim`` blocked gives an equal
digest on every tick, from construction and from a checkpoint; and the first replay golden (§12), committed at
`tests/fixtures/replay/v0/alley.log`.

The golden is recorded in CI's Linux image (owner, 2026-12-07): across machines only the outcome class is promised
(CLAUDE.md, "Determinism"), so its digests are asserted where every entry that changes a run's bits matches the
recording's, and a Linux job on GitHub Actions requires that match, so a drifted image shows red rather than silently
unchecked. Regenerate it only on a recorded content or environment change, in a commit that says which (§6.3), with
``.venv/bin/python -m tests.test_replay`` run inside a linux/amd64 ``ubuntu:24.04`` container on the locked stack.
"""

from __future__ import annotations

import copy
import dataclasses
import os
import platform
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from simcore.adapters.loaders import read_log_text
from simcore.core import heat
from simcore.core.config import T3
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.host.environment import capture
from simcore.host.intent_log import BIT_ENTRIES, encode_line, read_log
from simcore.host.recorder import Recorder, header_of
from simcore.host.replay import replay
from tests._log import DX_M, ENVIRONMENT, ROOT_ID, Tape, documents, recorded, recorder, run, session, start

GOLDEN = Path(__file__).resolve().parent / "fixtures" / "replay" / "v0" / "alley.log"


@pytest.fixture
def no_maxim(monkeypatch):
    """``maxim`` blocked from import (foundations TB2-S4) for anything the test runs; the import contract
    ``host-reaches-no-maxim`` (pyproject.toml) holds the log modules themselves to it, eager imports included."""
    for name in [n for n in sys.modules if n == "maxim" or n.startswith("maxim.")]:
        monkeypatch.setitem(sys.modules, name, None)
    monkeypatch.setitem(sys.modules, "maxim", None)
    with pytest.raises(ImportError):
        __import__("maxim")


def _replayed(text: str, environment=ENVIRONMENT):
    return replay(read_log(text), start(), environment=environment)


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
    sim = start()
    run(recorder(sim, Tape()), at - 1, schedule)
    checkpoint = sim.checkpoint()
    tape = Tape()
    run(recorder(Simulation.restore(checkpoint, documents=documents()), tape, segment=1), ticks, schedule, first=at)
    return checkpoint, tape.text


@pytest.mark.usefixtures("no_maxim")
def test_bar_4_replay_from_a_checkpoint_equals_every_tick():
    checkpoint, text = _segment_from_checkpoint(at=4, ticks=10)  # restored mid physics step
    log = read_log(text)
    assert (log.header.doc["segment"], log.header.first_tick) == (1, 4)
    result = replay(log, Simulation.restore(checkpoint, documents=documents()), environment=ENVIRONMENT)
    assert result.exact, result
    assert result.ticks == 10


def test_a_restored_state_that_differs_fails_the_segments_first_tick_digest():
    """The content-identity checklist's 6c item (O137): a segment replayed from another state at its tick fails at
    its first tick digest at the latest, so the log needs no slot for the state it starts from."""
    _, text = _segment_from_checkpoint(at=4, ticks=6)
    other = session()
    other[2] = [dataclasses.replace(other[1][0], apply_tick=2, seq=99, target="crate_far")]  # another state at 4
    sim = start()
    run(recorder(sim, Tape()), 3, other)
    restored = Simulation.restore(sim.checkpoint(), documents=documents())
    assert replay(read_log(text), restored, environment=ENVIRONMENT).first_difference == 4


def _hotter_wood():
    docs = documents()
    materials: Any = copy.deepcopy(docs.materials)
    materials["materials"]["wood"]["conductivity_w_mk"] *= 2
    return dataclasses.replace(docs, materials=materials)


def test_documents_other_than_the_checkpoints_run_are_refused_at_restore():
    sim = start()
    run(recorder(sim, Tape()), 3, session())
    with pytest.raises(Refused) as caught:
        Simulation.restore(sim.checkpoint(), documents=_hotter_wood())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


# -- what replay refuses and reports ----------------------------------------------------------------------------------


def test_a_world_built_from_other_documents_is_refused_before_any_tick():
    """Step 6c review's BLOCKER: the world part is the simulation's own, so a world built from other content can't
    pass as the log's, whatever documents the caller holds."""
    text, _ = recorded(ticks=3)
    with pytest.raises(Refused, match="content") as caught:
        replay(read_log(text), start(_hotter_wood()), environment=ENVIRONMENT)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_world_built_without_its_documents_can_be_neither_logged_nor_replayed():
    text, _ = recorded(ticks=1)
    restored = Simulation.restore(start().checkpoint())  # no documents: no identity
    with pytest.raises(ValueError, match="no identity"):
        header_of(restored, root_id=ROOT_ID, segment=0, environment=ENVIRONMENT)
    with pytest.raises(ValueError, match="no identity"):
        replay(read_log(text), restored, environment=ENVIRONMENT)


def test_a_log_recorded_under_the_reversed_law_tuple_is_refused():
    """Checklist §5: bar 3's reversed tuple is a different log, never replayed as the forward one."""
    tape = Tape()
    run(recorder(start(laws=tuple(reversed(DEFAULT_LAWS))), tape), 2, session())
    with pytest.raises(Refused, match="laws") as caught:
        _replayed(tape.text)
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_replay_reports_the_environment_and_only_bit_entries_break_exactness():
    text, _ = recorded(ticks=3)
    patch = _replayed(text, {**ENVIRONMENT, "python": "3.12.99", "hash_seed": "7"})
    assert (patch.environment, patch.exact) == (("hash_seed", "python"), True)
    machine = _replayed(text, {**ENVIRONMENT, "numpy": "9.9.9", "machine": "other"})
    assert (machine.environment, machine.first_difference, machine.exact) == (("machine", "numpy"), None, False)


def test_the_sem_slots_are_reported_never_refused():
    """Step 6c review BF1 (owner, 2026-12-07): sem_stimuli.md §5 compares them lane by lane, so they aren't world."""
    lines = recorded(ticks=2)[0].splitlines(keepends=True)
    head = read_log("".join(lines)).header.document()
    filled = encode_line({**head, "sem": {**head["sem"], "stimulus_schema_version": 3}})  # type: ignore[dict-item]
    result = _replayed(filled + "".join(lines[1:]))
    assert (result.sem, result.first_difference) == (("stimulus_schema_version",), None)


def test_a_replay_starts_where_its_log_does():
    text, _ = recorded(ticks=3)
    sim = start()
    sim.step([])
    with pytest.raises(Refused, match="tick 1") as caught:
        replay(read_log(text), sim, environment=ENVIRONMENT)
    assert caught.value.code is RefusalCode.OUT_OF_RANGE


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


def _publication_raises(monkeypatch, sim: Simulation, ticks: set[int]) -> None:
    original = sim._publish

    def publish(tick, work):
        if tick in ticks:
            raise Planted("publication")
        original(tick, work)

    monkeypatch.setattr(sim, "_publish", publish)


def _unpublished_log(monkeypatch, ticks: set[int], last: int = 7) -> str:
    sim, tape = start(), Tape()
    _publication_raises(monkeypatch, sim, ticks)
    rec = recorder(sim, tape)
    for t in range(1, last + 1):
        try:
            rec.step(session().get(t, []))
        except Planted:
            assert t in ticks
    return tape.text


def test_an_unpublished_tick_is_left_unchecked_and_the_replay_is_not_exact(monkeypatch):
    text = _unpublished_log(monkeypatch, {1})
    assert _replayed(text).first_difference == 1  # replay publishes tick 1: its ending differs from the log's
    sim = start()
    _publication_raises(monkeypatch, sim, {1})
    again = replay(read_log(text), sim, environment=ENVIRONMENT)  # Determinism S2: the same raise reproduces
    assert (again.unchecked, again.first_difference, again.ticks, again.exact) == ((1,), None, 7, False)


def test_a_change_after_the_last_published_tick_keeps_a_replay_inexact(monkeypatch):
    """Determinism S1: a final unpublished tick is never compared, so the replay can't call itself exact."""
    text = _unpublished_log(monkeypatch, {5}, last=5)
    sim = start()
    _publication_raises(monkeypatch, sim, {5})
    _one_ulp_hotter(monkeypatch)
    result = replay(read_log(text), sim, environment=ENVIRONMENT)
    assert (result.first_difference, result.unchecked, result.exact) == (None, (5,), False)


def _raise_in_tick_3s_window(monkeypatch, error: Exception | None = None) -> None:
    original = Simulation._run

    def _run(self, tick, batch, **kwargs):
        if tick == 3:
            raise Planted("window") if error is None else error
        return original(self, tick, batch, **kwargs)

    monkeypatch.setattr(Simulation, "_run", _run)


def _rolled_back_log(monkeypatch) -> str:
    tape = Tape()
    rec = recorder(start(), tape)
    run(rec, 2, session())
    _raise_in_tick_3s_window(monkeypatch)
    with pytest.raises(Planted):
        rec.step(session()[3])
    return tape.text


def test_a_rolled_back_tick_reproduces_when_the_replay_raises_the_same(monkeypatch):
    text = _rolled_back_log(monkeypatch)
    assert _replayed(text).first_difference is None  # the planted raise is still in place


def test_a_rolled_back_tick_that_commits_on_replay_is_a_difference(monkeypatch):
    text = _rolled_back_log(monkeypatch)
    monkeypatch.undo()
    assert _replayed(text).first_difference == 3


def test_a_replay_that_raises_something_else_is_a_difference_not_a_crash(monkeypatch):
    text = _rolled_back_log(monkeypatch)
    monkeypatch.undo()
    _raise_in_tick_3s_window(monkeypatch, KeyError("other"))
    assert _replayed(text).first_difference == 3


def test_a_replay_that_raises_where_the_recording_published_is_a_difference(monkeypatch):
    """Executor S5: the reverse case of a rolled-back tick."""
    text, _ = recorded(ticks=5)
    _raise_in_tick_3s_window(monkeypatch)
    assert _replayed(text).first_difference == 3


def test_a_log_ending_mid_tick_replays_its_whole_ticks_and_reports_the_tail():
    text = recorded(ticks=8)[0]
    result = _replayed("".join(text.splitlines(keepends=True)[:-1]))
    assert (result.ticks, result.tail, result.first_difference) == (7, 2, None)


# -- the first replay golden (§12) ------------------------------------------------------------------------------------


def record_golden() -> str:
    """The scripted session, recorded with this machine's environment: the golden's text."""
    tape = Tape()
    rec = Recorder(start(config=T3), root_id=ROOT_ID, segment=0, environment=capture(), sink=tape)
    run(rec, 14, session())
    return tape.text


def _on_ci_linux() -> bool:
    return os.environ.get("GITHUB_ACTIONS") == "true" and platform.system() == "Linux"


@pytest.mark.usefixtures("no_maxim")
def test_the_committed_golden_replays_digest_for_digest_where_its_bits_match():
    """Read as a host reads it (``read_log_text``, which refuses a CRLF checkout). Its world must be today's, or the
    replay is refused: a content change regenerates it in a commit that says so. Where every bit entry matches the
    recording's, every tick's digest is equal; elsewhere nothing about its digests is promised or asserted. It was
    recorded in ubuntu:24.04 (linux/amd64) on the locked stack, dispatching numpy at X86_V3, as GitHub's AVX2 hosts
    do; on its AVX-512 hosts only the CPU features differ, and the test reports rather than asserts (X86_V2 and
    X86_V3 gave equal digests on every tick, measured with ``NPY_DISABLE_CPU_FEATURES``; X86_V4 is unmeasured)."""
    log = read_log(read_log_text(GOLDEN))
    result = replay(log, start(config=log.header.config), environment=capture())
    bits = [k for k in result.environment if k in BIT_ENTRIES]
    if _on_ci_linux():  # the image and the lock fix all but the host's CPU, which GitHub varies between runs
        image = [k for k in bits if k != "cpu_features"]
        assert not image, f"CI's Linux image or lock no longer matches the golden's recording: {image}"
    if not bits:
        assert result.exact, result
        assert result.ticks == 14


def test_the_golden_is_the_scripted_session_recorded_on_linux():
    """The golden's records are the session's, so regenerating it can't silently change what it covers."""
    log = read_log(read_log_text(GOLDEN))
    assert [b.records for b in log.batches] == [tuple(session().get(t, [])) for t in range(1, 15)]
    assert log.header.environment["machine"] == "x86_64"  # recorded in CI's Linux image
    assert str(log.header.environment["os"]).startswith("Linux-glibc-")
    assert log.header.doc["dx_um"] == round(DX_M * 1e6)


if __name__ == "__main__":  # pragma: no cover - the golden's regeneration, run by hand on a recorded change
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(record_golden())
