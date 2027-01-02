"""Tier-1 replay (boundaries.md §6.2, §6.3) and bar 4 (sim_core.md §11): replay with ``maxim`` blocked gives an equal
digest on every tick, from construction and from a checkpoint; and the replay golden (§12), committed under
`tests/fixtures/replay/` in the directory of the log version that wrote it: `v0/` (6c) and `v1/` (5a) are kept as the
reader's migration fixtures, their worlds refused since bodies (5b); in `v2/`, `alley-raw2.log` (5b), `alley-3a.log`
(5b PR (3a)) and `alley-raw3.log` (6.0b) are kept as refusal fixtures, and `alley.log` is the live golden.

The golden is recorded in CI's pinned Linux image (O152, O153): across machines only the outcome class is promised
(AGENTS.md, "Determinism"), so its digests are asserted where every entry that changes a run's bits matches the
recording's, and a Linux job on GitHub Actions requires every entry its image and lock fix to match, so a drifted
image shows red. Regenerate it only on a recorded content or environment change, in a commit that says which (§6.3),
with ``python -m tests.test_replay`` run inside a linux/amd64 ``ubuntu:26.04`` container on the locked stack, the
image ``.github/workflows/test.yml`` pins. The route that works on an arm64 Mac's Docker (2026-12-24): pack the tracked
files, ``spikes/`` excluded, with ``COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs``; in the container install
``python3.14`` and ``python3.14-venv``, and unpack with Python's ``tarfile`` (``extractall(..., filter="data")``),
because GNU tar under amd64 emulation fails "Function not implemented" on almost every file; make a venv, install
``-c constraints/py3.14.txt -e '.[dev]'``, record twice and ``cmp`` the two logs. Then run this file's golden test in
the same image: its bits match there, so it asserts ``exact`` on every tick.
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
import yaml

from maxim_overdrive import data
from simcore.adapters.loaders import read_log_text, read_yaml
from simcore.core import heat
from simcore.core.config import T3
from simcore.core.inputs import WorldDocuments
from simcore.core.intents import LogRecord, Strike
from simcore.core.physics import DEFAULT_LAWS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.host import log_header
from simcore.host.environment import capture
from simcore.host.intent_log import encode_line, read_log
from simcore.host.log_header import BIT_ENTRIES, INTENT_LOG, SEM_VERSIONS
from simcore.host.recorder import Recorder, header_of
from simcore.host.replay import replay
from tests._log import (
    DX_M,
    ENVIRONMENT,
    ROOT,
    ROOT_ID,
    RUN_SEED,
    TICKS,
    Tape,
    documents,
    logged,
    recorded,
    recorder,
    run,
    session,
    start,
    unnamed,
)  # fmt: skip
from tests._sim import world_of

GOLDEN_IMAGE = ("ubuntu-26.04", "Linux-glibc-2.43")  # the runner test.yml pins, and its C library
REPLAY = Path(__file__).resolve().parent / "fixtures" / "replay"
GOLDEN = REPLAY / f"v{INTENT_LOG.version}" / "alley.log"  # the newest: its regeneration writes this directory
# the game's needs (warmth), so a cross-machine comparison reaches the need laws and member 8 (5b PR (3b), F4)
SHIPPED_NEEDS = data.needs(T3.tick_us)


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
    assert result.ticks == len(reports) == TICKS


def _segment_from_checkpoint(at: int, ticks: int, schedule=None):
    """Segment 0 recorded to tick ``at``, a checkpoint, then segment 1 recorded from the restored simulation."""
    schedule = session() if schedule is None else schedule
    sim = start()
    run(recorder(sim, Tape()), at - 1, schedule)
    checkpoint = sim.checkpoint()
    tape = Tape()
    run(
        recorder(Simulation.restore(checkpoint, documents=documents(), tables={}), tape, segment=1),
        ticks,
        schedule,
        first=at,
    )
    return checkpoint, tape.text


@pytest.mark.usefixtures("no_maxim")
def test_bar_4_replay_from_a_checkpoint_equals_every_tick():
    checkpoint, text = _segment_from_checkpoint(at=4, ticks=10)  # restored mid physics step
    log = read_log(text)
    assert (log.header.doc["segment"], log.header.first_tick) == (1, 4)
    result = replay(log, Simulation.restore(checkpoint, documents=documents(), tables={}), environment=ENVIRONMENT)
    assert result.exact, result
    assert result.ticks == 10


def test_a_restored_state_that_differs_fails_the_segments_first_tick_digest():
    """The content-identity checklist's 6c item (O137): a segment replayed from another state at its tick fails at
    its first tick digest at the latest, so the log needs no slot for the state it starts from."""
    _, text = _segment_from_checkpoint(at=4, ticks=6)
    other = session()
    strike = other[3][0]
    assert isinstance(strike, LogRecord)
    struck = dataclasses.replace(strike, params=Strike(5.0e5, 0.2, None), target="crate_far")  # on its region
    other[2] = [*other[2], dataclasses.replace(struck, apply_tick=2, issued_tick=2, observed_tick=1, seq=99)]
    sim = start()
    run(recorder(sim, Tape()), 3, other)
    restored = Simulation.restore(sim.checkpoint(), documents=documents(), tables={})
    assert replay(read_log(text), restored, environment=ENVIRONMENT).first_difference == 4


def _hotter_wood():
    docs = documents()
    materials: Any = copy.deepcopy(docs.materials)
    materials["materials"]["wood"]["conductivity_w_mk"] *= 2
    return dataclasses.replace(docs, materials=materials)


def _edited(field: str, edit: Any) -> WorldDocuments:
    docs = documents()
    doc: Any = copy.deepcopy(getattr(docs, field))
    edit(doc)
    return dataclasses.replace(docs, **{field: doc})


def _other_ambient(doc: Any) -> None:
    doc["ambient_c"] -= 5.0  # cooler: chemistry's ambient cap (O179 R1) refuses a warmer scene before it is compared


def _other_fuel_cap(doc: Any) -> None:
    doc["fuel"]["max_objects"] -= 1


def _other_kindle_cap(doc: Any) -> None:
    doc["kindle"]["max_power_w"] /= 2


OTHER_DOCUMENTS = {
    "material table": _hotter_wood,
    "chemistry": lambda: dataclasses.replace(
        documents(), chemistry=read_yaml(ROOT / "tests/fixtures/fire/chemistry.yaml")
    ),
    "scene": lambda: _edited("scene", _other_ambient),
    "world limits": lambda: _edited("world_limits", _other_fuel_cap),
    "action limits": lambda: _edited("actions", _other_kindle_cap),
}


@pytest.mark.parametrize("name", sorted(OTHER_DOCUMENTS))
def test_documents_other_than_the_checkpoints_run_are_refused_at_restore(name):
    """Step 6c delta round, Architecture D1: every document is checked against the run's identity the checkpoint
    carries, not only the two its world holds, so a later segment can't name a scene or fuel tables its run lacked."""
    sim = start()
    run(recorder(sim, Tape()), 3, session())
    with pytest.raises(Refused, match=name) as caught:
        Simulation.restore(sim.checkpoint(), documents=OTHER_DOCUMENTS[name](), tables={})
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_a_restored_world_inherits_its_runs_documents_and_names_them():
    sim = start()
    run(recorder(sim, Tape()), 3, session())
    restored = Simulation.restore(sim.checkpoint(), tables={})  # no documents given: the run's, from the checkpoint
    assert restored.identity == sim.identity
    tape = Tape()
    run(recorder(restored, tape, segment=1), 3, session(), first=4)
    log = read_log(tape.text)
    assert log.header.world["scene"] == sim.identity["scene"]  # the run's scene, though no scene was given
    again = Simulation.restore(sim.checkpoint(), documents=documents(), tables={})
    assert replay(log, again, environment=ENVIRONMENT).first_difference is None


def test_documents_cannot_name_a_checkpoint_whose_run_had_none():
    sim = unnamed()
    sim.step([])
    with pytest.raises(Refused, match="without its documents") as caught:
        Simulation.restore(sim.checkpoint(), documents=documents(), tables={})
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
    restored = Simulation.restore(unnamed().checkpoint(), tables={})  # its run had no documents: no identity
    with pytest.raises(ValueError, match="no identity"):
        header_of(restored, root_id=ROOT_ID, segment=0, run_seed=RUN_SEED, environment=ENVIRONMENT)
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
    patch = _replayed(text, {**ENVIRONMENT, "python": "3.12.99", "unidata_version": "15.1.0"})
    assert (patch.environment, patch.exact) == (("python", "unidata_version"), True)
    machine = _replayed(text, {**ENVIRONMENT, "numpy": "9.9.9", "machine": "other"})
    assert (machine.environment, machine.first_difference, machine.exact) == (("machine", "numpy"), None, False)


def test_the_sem_slots_are_reported_never_refused():
    """Step 6c review BF1 (owner, 2026-12-07): sem_stimuli.md §5 compares them lane by lane, so they aren't world. A
    log that predates the SEM formats (a null slot) replays against a world that names them, and says so."""
    lines = recorded(ticks=2)[0].splitlines(keepends=True)
    head = read_log("".join(lines)).header.document()
    older = encode_line({**head, "sem": {**head["sem"], "stimulus_schema_version": None}})  # type: ignore[dict-item]
    result = _replayed(older + "".join(lines[1:]))
    assert (result.sem, result.first_difference) == (("stimulus_schema_version",), None)


@pytest.mark.parametrize("slot", sorted(SEM_VERSIONS))
def test_a_reader_refuses_a_sem_format_version_it_does_not_know_by_name(slot):
    """W11, D-BIO-4 (part 4's item 6): a log naming a SEM format version later than this reader's is refused
    ``bad_version`` naming the slot, before any tick, never replayed as if the versions agreed."""
    text, _ = recorded(ticks=2)
    lines = text.splitlines(keepends=True)
    head = read_log(text).header.document()
    later = encode_line({**head, "sem": {**head["sem"], slot: SEM_VERSIONS[slot] + 1}})  # type: ignore[dict-item]
    with pytest.raises(Refused, match=rf"sem\.{slot} {SEM_VERSIONS[slot] + 1}; this reader knows") as caught:
        read_log(later + "".join(lines[1:]))
    assert (caught.value.code, caught.value.field) == (RefusalCode.BAD_VERSION, f"sem.{slot}")


@pytest.mark.parametrize("slot", sorted(SEM_VERSIONS))
def test_a_log_from_before_a_sem_format_bump_reads_and_its_replay_reports_the_slot(slot, monkeypatch):
    """Wire S-5: a reader built after a bump (the plant: the slot's version one more) reads a log written before it,
    and its replay reports the slot; refusing every other version would orphan each log at a bump."""
    text, _ = recorded(ticks=2)
    monkeypatch.setattr(log_header, "SEM_VERSIONS", {**SEM_VERSIONS, slot: SEM_VERSIONS[slot] + 1})
    assert _replayed(text).sem == (slot,)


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


def test_replay_names_the_first_tick_the_recording_left_quiet_when_its_run_rule_differs(monkeypatch):
    """O282's gap, closed in raw-4 (owner, 2026-12-29): a tick's digest says whether it ran, so a replay whose run rule
    differs is found. The gap's probe: cause (3) planted to hold on every tick runs the ticks the recording left quiet,
    which change no state, so before the bit the replay reported exact over all of them."""
    text, reports = recorded()
    quiet = [r.tick for r in reports if r.work.frames_published == 0]
    assert len(quiet) == 5  # the gap's count on this session: no needs, tissue alone
    monkeypatch.setattr(Simulation, "_store_due", lambda self: True)
    assert _replayed(text).first_difference == quiet[0]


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
    text = recorded(ticks=13)[0]  # tick 13 holds two records: a move_to and a refused regulate
    result = _replayed("".join(text.splitlines(keepends=True)[:-1]))
    assert (result.ticks, result.tail, result.first_difference) == (12, 2, None)


# -- the first replay golden (§12) ------------------------------------------------------------------------------------


def record_golden() -> str:
    """The scripted session, recorded with this machine's environment: the golden's text."""
    tape = Tape()
    sim = start(config=T3, needs=SHIPPED_NEEDS)
    rec = Recorder(sim, root_id=ROOT_ID, segment=0, run_seed=RUN_SEED, environment=capture(), sink=tape)
    run(rec, TICKS, session())
    return tape.text


def _on_ci_linux() -> bool:
    return os.environ.get("GITHUB_ACTIONS") == "true" and platform.system() == "Linux"


@pytest.mark.usefixtures("no_maxim")
def test_the_committed_golden_replays_digest_for_digest_where_its_bits_match():
    """Read as a host reads it (``read_log_text``, which refuses a CRLF checkout). Its world must be today's, or the
    replay is refused: a content change regenerates it in a commit that says so. Where every bit entry matches the
    recording's, every tick's digest is equal; elsewhere the test compares no digest and passes, which is the gap
    `replay-across-environments-checks-no-outcome-class` records. It was recorded in ubuntu:26.04 (linux/amd64) on the
    locked stack, under emulation; whether a real runner's CPU features equal the emulation's is unmeasured, and on
    one whose don't (an AVX-512 host, say) no digest is compared. On ``v0/``, X86_V2 and X86_V3 gave equal digests on
    every tick (``NPY_DISABLE_CPU_FEATURES``); on ``v1/`` that is unmeasured, as X86_V4 is (the known gap)."""
    log = read_log(read_log_text(GOLDEN))
    result = replay(log, start(config=log.header.config, needs=SHIPPED_NEEDS), environment=capture())
    bits = [k for k in result.environment if k in BIT_ENTRIES]
    if _on_ci_linux():  # the image and the lock fix all but the host's CPU, which GitHub varies between runs
        image = [k for k in bits if k != "cpu_features"]
        assert not image, f"CI's Linux image or lock no longer matches the golden's recording: {image}"
    if not bits:
        assert result.exact, result
        assert result.ticks == TICKS


def test_v2s_golden_replays_through_its_joins_where_its_bits_match():
    """Determinism D-5, Executor M15: v2's golden, the last recorded before v3 and kept byte for byte, carries real
    joins and leaves, and its world is still today's. Its joins migrate with null lanes, open lanes in this world that
    the log never chained, and replay compares them with nothing (npc_lanes.md §2, O297): none is named. Plant: drop
    replay's exclusion of those lanes (red: a lane difference no lane names)."""
    log = read_log(read_log_text(REPLAY / "v2" / "alley.log"))
    assert log.header.written == 2
    result = replay(log, start(config=log.header.config, needs=SHIPPED_NEEDS), environment=capture())
    assert (result.lanes, result.lane_difference) == ((), None)
    if not [k for k in result.environment if k in BIT_ENTRIES]:
        assert result.exact, result


# Each older golden's refusal, exact: it fails if any reason goes. Both predate bodies (no body-instance version, no
# navigation digest, vocabulary 0, 5b), sha256/raw-2 (5b), the celsius unit (O214 R5) and scene v2; v0 also
# predates the SEM 5a half's registry reservations (O191) and chemistry v2 (O197), which v1 already carries.
_OLD_GOLDEN_REFUSALS = "body_instance, content, laws, navigation, registry, scene, tick_digest, vocabulary"


@pytest.mark.parametrize("version", ["v0", "v1"])
def test_an_older_golden_reads_and_migrates_but_its_world_is_refused(version):
    """sim_core.md §14 (O191): each older golden, kept byte for byte, is read whole at its version and migrated to the
    current one; its world is refused before any tick (``content_mismatch``), naming every difference."""
    log = read_log(read_log_text(REPLAY / version / "alley.log"))
    assert (len(log.batches), log.header.lanes, log.header.document()["version"]) == (14, (), INTENT_LOG.version)
    assert (log.header.vocabulary, log.header.body_instance) == (0, None)
    assert all(batch.lanes.lanes is None for batch in log.batches)
    with pytest.raises(Refused, match=rf"not the log's: {_OLD_GOLDEN_REFUSALS}$") as caught:
        replay(log, start(config=log.header.config), environment=capture())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_5bs_raw_2_golden_reads_but_its_world_is_refused():
    """sha256/raw-2 (5b) predates the debris members (O251): 5b's golden, kept byte for byte as v0's and v1's are,
    reads whole, and replay refuses it before any tick, naming navigation (5b PR (3a)'s footfalls), the registry (the
    debris fields, and 3a's need files), the scheme, since 3b the content (the archetype's v2, the tissue
    reservoir) and the laws, and since 6.0b the scene (v3's fuel entries)."""
    log = read_log(read_log_text(REPLAY / "v2" / "alley-raw2.log"))
    assert (len(log.batches), log.header.doc["tick_digest"]) == (40, "sha256/raw-2")
    with pytest.raises(
        Refused, match=r"not the log's: content, laws, navigation, registry, scene, tick_digest$"
    ) as caught:
        replay(log, start(config=log.header.config), environment=capture())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_3as_golden_reads_but_its_world_is_refused():
    """5b PR (3a)'s golden (sha256/raw-3, recorded before 3b), kept byte for byte (code round Wire W-6, Executor S3),
    reads whole, and replay refuses it before any tick, naming what 3b changed: the content (the archetype's v3 with
    Ar/AD, the tissue reservoir, warmth's file), the laws (tissue and warmth join the tuple) and the registry (their
    fields), and what 6.0b changed: the scene (v3's fuel entries) and the scheme (raw-4's member 10)."""
    log = read_log(read_log_text(REPLAY / "v2" / "alley-3a.log"))
    assert (len(log.batches), log.header.doc["tick_digest"]) == (74, "sha256/raw-3")
    with pytest.raises(Refused, match=r"not the log's: content, laws, registry, scene, tick_digest$") as caught:
        replay(log, start(config=log.header.config), environment=capture())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_the_last_raw_3_golden_reads_but_its_world_is_refused():
    """The golden as 3b and 6.0b's scene left it (sha256/raw-3), kept byte for byte, reads whole; replay refuses it
    before any tick, naming exactly what 6.0b's digest commit changed: the registry (the fuel tables written by
    Topology, `fuel_pending` retired) and the scheme (member 10, the fuel store; O219)."""
    log = read_log(read_log_text(REPLAY / "v2" / "alley-raw3.log"))
    assert (len(log.batches), log.header.doc["tick_digest"]) == (74, "sha256/raw-3")
    with pytest.raises(Refused, match=r"not the log's: registry, tick_digest$") as caught:
        replay(log, start(config=log.header.config, needs=SHIPPED_NEEDS), environment=capture())
    assert caught.value.code is RefusalCode.CONTENT_MISMATCH


def test_the_session_destroys_solid_mass_so_the_golden_digests_the_debris():
    # Mass ledger, round 1 Determinism D4: the golden's digests carry the debris pool and air fill only if its session
    # destroys a cell; tick 5's strike on wall_end does.
    sim = start()
    run(recorder(sim, Tape()), TICKS, session())
    pool, fill = world_of(sim).grid.debris
    assert pool.total_kg > 0.0
    assert fill.kg > 0.0


def _frames_of_the_session() -> dict[int, Any]:
    sim, frames = start(), {}
    rec = recorder(sim, Tape())
    for t in range(1, TICKS + 1):
        rec.step(session().get(t, []))
        frames[t] = sim.frames.latest.bodies
    return frames


def _row(table: Any, key: str, value: int) -> dict[str, Any]:
    (k,) = np.flatnonzero(table[key] == value)
    return {name: column[k].tolist() for name, column in table.items()}


def test_the_session_reaches_a_re_rest_an_expiry_a_replan_and_a_slide():
    # 5b PR (2)'s Determinism N1: the golden and bar 4 are the only cross-environment comparison of these paths.
    f = _frames_of_the_session()
    before, after = (_row(f[t].items, "item_id", 2)["pos_mm"][2] for t in (39, 41))
    assert after < before == 400  # the dropped torch re-rests in the crater the floor strike opened
    assert ("pilot_ended", 2, (2, 3)) in {(e.kind, e.actor_id, e.cause) for e in f[57].events}  # expired: no douse
    versions = [_row(f[t].actors, "actor_id", 2)["path_version"] for t in (58, 59)]
    assert versions == [2, 3]  # replanned round the post, at a tick with no record of actor 2
    held = [_row(f[t].actors, "actor_id", 2) for t in range(67, 72)]
    assert {a["motion"] for a in held} == {1}
    (y,) = {a["pos_mm"][1] for a in held}
    assert 650 <= y < 650 + 140  # against wall_south's face (400 mm, plus the body's 250 mm radius), within a stride
    assert [a["pos_mm"][0] for a in held] == sorted((a["pos_mm"][0] for a in held), reverse=True)  # still moving west
    assert held[0]["pos_mm"][0] > held[-1]["pos_mm"][0]


def test_the_golden_is_the_scripted_session_recorded_on_linux():
    """The golden's records are the session's, so regenerating it can't silently change what it covers. Regenerating
    the lock moves numpy, scipy or the BLAS, which are bit entries, so it re-records the golden in the same commit
    (the unpinned drift job goes red on such a release until then). Python is not a bit entry: 3.14 replayed the
    earlier 24.04 recording digest for digest (step 6c's delta round); on this recording CI's 3.14 job measures it."""
    log, written = read_log(read_log_text(GOLDEN)), logged(session(), start(config=T3, needs=SHIPPED_NEEDS))
    assert [b.records for b in log.batches] == [tuple(written.get(t, [])) for t in range(1, TICKS + 1)]
    assert log.header.environment["machine"] == "x86_64"  # recorded in CI's Linux image
    pinned = yaml.safe_load((ROOT / ".github" / "workflows" / "test.yml").read_text())["jobs"]["prepush"]
    assert GOLDEN_IMAGE[0] in pinned["strategy"]["matrix"]["os"]  # re-record when the pin moves (O153)
    assert log.header.environment["os"] == GOLDEN_IMAGE[1]
    assert log.header.doc["dx_um"] == round(DX_M * 1e6)


@pytest.mark.parametrize(
    ("system", "expected"),
    [("Darwin", "macOS-15.4"), ("Linux", "Linux-glibc-2.43"), ("Plan9", "Plan9-4"), ("", "unknown-4")],
)
def test_the_environment_names_the_os_and_its_maths_libraries(monkeypatch, system, expected):
    """Every branch of ``_os``, not only the host's: macOS's release, the C library's on Linux, else the kernel's."""
    monkeypatch.setattr(platform, "system", lambda: system)
    monkeypatch.setattr(platform, "mac_ver", lambda: ("15.4", ("", "", ""), ""))
    monkeypatch.setattr(platform, "libc_ver", lambda: ("glibc", "2.43"))
    monkeypatch.setattr(platform, "release", lambda: "4")
    assert capture()["os"] == expected


def test_an_unknown_os_release_or_c_library_is_recorded_unknown(monkeypatch):
    monkeypatch.setattr(platform, "libc_ver", lambda: ("", ""))
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    assert capture()["os"] == "Linux-unknown-unknown"
    monkeypatch.setattr(platform, "mac_ver", lambda: ("", ("", "", ""), ""))
    monkeypatch.setattr(platform, "system", lambda: "Darwin")
    assert capture()["os"] == "macOS-unknown"


if __name__ == "__main__":  # pragma: no cover - the golden's regeneration, run by hand on a recorded change
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(record_golden())
