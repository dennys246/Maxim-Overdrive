"""The worker's seals as functions, in pytest's process, for the paths a spawned worker can't reach on this machine
(another OS's limits, a latch that doesn't hold, a descriptor that isn't a socket), and the one-agent rule. The latch
is never engaged here: ``engage_latch`` is replaced wherever ``seal`` would reach it, so pytest stays online."""

from __future__ import annotations

import dataclasses
import os
import signal
import socket
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from simcore.core.agent_data import WorkerLimits
from simcore.host import agent_channel, agent_worker
from simcore.host.agent_channel import WorkerRefusal, exit_refusal, worker_environment
from simcore.host.agent_worker import (
    Args,
    OneAgent,
    Refusal,
    SecondAgentRefused,
    Surroundings,
    adopt_channel,
    check_environment,
    check_home,
    parse_args,
    set_limits,
)
from tests._maxim_off import leaked

FLAGS = SimpleNamespace(no_user_site=1, safe_path=True, ignore_environment=0, isolated=0)
ARGS = Args(fd=3, limits=WorkerLimits(256, 2**30, 2**33))


def _code(fn, *args, **kwargs) -> WorkerRefusal:
    with pytest.raises(Refusal) as e:
        fn(*args, **kwargs)
    return e.value.code


@pytest.mark.parametrize(
    "argv",
    [
        ["--fd", "3", "--limits", "1,2"],
        ["--fd", "3", "--limits", "1,2,-3"],
        ["--fd", "3", "--limits", "1,2,0"],
        ["--fd", "٣", "--limits", "1,2,3"],  # a digit, but not ASCII
        ["--fd", "3", "--limits", "1,2," + "9" * 19],
        ["--limits", "1,2,3", "--fd", "3"],
        ["--fd", "3", "--limits", "1,2,3", "x"],
        ["--fd", "3", "--limits", "63,1048576,268435456"],  # one below the format's least (round 1 TB-S4)
        ["--fd", "2", "--limits", "64,1048576,268435456"],  # stderr's descriptor, never the channel (round 1 EX-N2)
    ],
)
def test_a_bad_argv_is_refused(argv):
    assert _code(parse_args, argv) is WorkerRefusal.ARGV


def test_a_good_argv_reads_its_numbers():
    assert parse_args(["--fd", "5", "--limits", "64,1048576,268435456"]) == Args(5, WorkerLimits(64, 2**20, 2**28))


def test_a_descriptor_that_is_not_a_stream_socketpair_end_is_refused(tmp_path):
    with (tmp_path / "f").open("w") as f:
        assert _code(adopt_channel, os.dup(f.fileno())) is WorkerRefusal.ARGV
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        assert _code(adopt_channel, os.dup(udp.fileno())) is WorkerRefusal.ARGV
    finally:
        udp.close()


def test_the_os_added_name_is_admitted_only_on_its_os(tmp_path):
    env = {**worker_environment(home=tmp_path, run_seed=1, inherited={}), "__CF_USER_TEXT_ENCODING": "0x0:0:0"}
    check_environment(env, FLAGS, platform="darwin")
    assert _code(check_environment, env, FLAGS, platform="linux") is WorkerRefusal.ENVIRONMENT


def test_a_home_that_is_not_the_cwd_or_a_tilde_outside_it_is_refused(tmp_path):
    (tmp_path / "home").mkdir()
    env = worker_environment(home=tmp_path / "home", run_seed=1, inherited={})
    check_home(env, tmp_path / "home", str(tmp_path / "home"))
    assert _code(check_home, env, tmp_path, str(tmp_path)) is WorkerRefusal.REAL_HOME
    assert _code(check_home, env, tmp_path / "home", str(tmp_path)) is WorkerRefusal.REAL_HOME


class _Resource:
    """A resource module whose hard limits and refusals a test sets."""

    RLIMIT_NOFILE, RLIMIT_FSIZE, RLIMIT_AS = "nofile", "fsize", "as"
    RLIM_INFINITY = -1

    def __init__(self, hard: int, refuse: frozenset[str] = frozenset()) -> None:
        self.hard, self.refuse = hard, refuse
        self.set: dict[str, tuple[int, int]] = {}

    def getrlimit(self, which):
        return (self.hard, self.hard)

    def setrlimit(self, which, value):
        if which in self.refuse:
            raise ValueError(f"current limit exceeds maximum limit ({which})")
        self.set[which] = value


def test_a_hard_limit_already_lower_stays_and_an_infinite_one_takes_the_cap(monkeypatch):
    monkeypatch.setattr("simcore.host.agent_worker.signal.signal", lambda *a: None)  # SIGXFSZ stays as pytest has it
    low = _Resource(hard=100)
    set_limits(ARGS, resource=low, platform="linux")
    assert low.set == {"nofile": (100, 100), "fsize": (100, 100), "as": (100, 100)}
    infinite = _Resource(hard=_Resource.RLIM_INFINITY)
    set_limits(ARGS, resource=infinite, platform="linux")
    assert infinite.set["fsize"] == (2**30, 2**30)


def test_address_space_refused_is_a_known_gap_on_macos_and_a_refusal_elsewhere(monkeypatch, capsys):
    monkeypatch.setattr("simcore.host.agent_worker.signal.signal", lambda *a: None)
    set_limits(ARGS, resource=_Resource(hard=-1, refuse=frozenset({"as"})), platform="darwin")
    assert "no memory cap" in capsys.readouterr().err
    with pytest.raises(ValueError, match="exceeds"):
        set_limits(ARGS, resource=_Resource(hard=-1, refuse=frozenset({"as"})), platform="linux")


def _sealing(monkeypatch, tmp_path, *, limits=None, latch=None) -> tuple[socket.socket, list[str], Surroundings]:
    """``seal``'s inputs made as a spawned worker's are, its later steps replaced as the test says: the host's end,
    the worker's argv and its surroundings."""
    host_end, worker_end = socket.socketpair()
    home = tmp_path / "home"
    home.mkdir()
    env = worker_environment(home=home.resolve(), run_seed=1, inherited={})
    monkeypatch.setattr(agent_worker, "check_stdio", lambda fd: None)  # pytest's own stdio is the host's
    monkeypatch.setattr(agent_worker, "set_limits", limits or (lambda args, resource, platform: None))
    monkeypatch.setattr(agent_worker, "engage_latch", latch or (lambda: None))  # pytest stays online
    around = Surroundings(env, FLAGS, home, env["HOME"], sys.platform)
    return host_end, ["--fd", str(worker_end.detach()), "--limits", "256,1073741824,8589934592"], around


def _raise(error: BaseException):
    def fail(*args, **kwargs):
        raise error

    return fail


@pytest.mark.parametrize(
    ("plant", "code"),
    [
        (("limits", OSError("setrlimit")), WorkerRefusal.LIMITS),
        (("limits", ValueError("RLIMIT_AS")), WorkerRefusal.LIMITS),
        (("latch", RuntimeError("OfflineUnsupportedPlatform")), WorkerRefusal.LATCH),
    ],
)
def test_main_turns_a_failed_seal_into_its_exit_status(monkeypatch, tmp_path, capsys, plant, code):
    step, error = plant
    plant = {step: _raise(error)}
    host_end, argv, around = _sealing(monkeypatch, tmp_path, **plant)
    with host_end:
        assert agent_worker.main(argv, around=around) == code
    assert "refused to start" in capsys.readouterr().err


def test_a_latch_that_does_not_hold_is_refused(monkeypatch):
    import maxim  # noqa: PLC0415  # the package alone: light, and not an agent or the runtime

    offline = SimpleNamespace(engage=lambda reason: None, is_offline=lambda: False)
    monkeypatch.setitem(sys.modules, "maxim._offline", offline)
    monkeypatch.setattr(maxim, "_offline", offline, raising=False)
    assert _code(agent_worker.engage_latch) is WorkerRefusal.LATCH


def test_a_sealed_worker_serves_until_the_host_closes(monkeypatch, tmp_path):
    host_end, argv, around = _sealing(monkeypatch, tmp_path)
    host_end.close()
    assert agent_worker.main(argv, around=around) == 0


def test_exit_statuses_outside_the_refusals_read_as_none():
    assert [exit_refusal(s) for s in (0, 1, 2, -9, 63, 71)] == [None] * 6
    assert exit_refusal(66) is WorkerRefusal.REAL_HOME


def test_a_worker_builds_one_agent_and_refuses_a_second():
    # checklists "Replay ids": a worker steps one agent on one thread, never a pool
    slot: OneAgent[object] = OneAgent()
    first = slot.build(object)
    assert first is not None
    with pytest.raises(SecondAgentRefused, match="worker of its own"):
        slot.build(object)


def test_the_leak_check_names_maxims_agent_and_runtime_packages_only():
    names = ["maxim", "maxim.embodiment.sem", "maxim.agents", "maxim.runtime.loop", "maxim.agentsx", "maxim_x"]
    assert leaked(names) == ["maxim.agents", "maxim.runtime.loop"]


def test_the_worker_module_is_importable_without_maxim_or_a_latch():
    # Importing the entry (as tests/test_formats.py's scan does) neither imports maxim nor engages anything.
    assert "maxim._offline" not in sys.modules or not sys.modules["maxim._offline"].is_offline()
    assert Path(agent_worker.__file__).name == "agent_worker.py"


def test_a_descriptor_failing_otherwise_than_ebadf_counts_as_open(monkeypatch):
    import errno  # noqa: PLC0415

    def fstat(fd):
        raise OSError(errno.EIO, "unreadable")

    with monkeypatch.context() as m:
        m.setattr("simcore.host.agent_worker.os.fstat", fstat)
        unreadable = agent_worker._is_open(5)
    assert unreadable is True


def test_the_host_clock_reads_the_monotonic_clock_and_a_test_hands_in_a_script():
    from simcore.adapters.agents.clock import HOST_CLOCK, HostClock, WallClock  # noqa: PLC0415

    # named, not called: a test never reads the wall clock (CLAUDE.md, Testing)
    assert (HOST_CLOCK.read.__module__, HOST_CLOCK.read.__name__) == ("time", "monotonic")
    ticks = iter([1.0, 2.5])
    scripted: HostClock = WallClock(lambda: next(ticks))
    assert [scripted.monotonic_s(), scripted.monotonic_s()] == [1.0, 2.5]


def test_a_spawn_that_fails_closes_both_ends_and_raises(monkeypatch, tmp_path):
    from simcore.core.agent_data import WorkerLimits  # noqa: PLC0415
    from simcore.host import agent_channel  # noqa: PLC0415

    def refuse(*args, **kwargs):
        raise OSError("no interpreter")

    with monkeypatch.context() as m:
        m.setattr("simcore.host.agent_channel.subprocess.Popen", refuse)
        with pytest.raises(OSError, match="no interpreter"):  # a leaked end is a ResourceWarning, an error here
            agent_channel.spawn_worker(home=tmp_path, run_seed=1, limits=WorkerLimits(256, 2**30, 2**33), inherited={})


def test_a_drain_that_cannot_start_ends_the_worker_and_closes_its_end(monkeypatch, tmp_path):
    # round 1 CL-N1: the worker is killed and reaped, never left running with no one draining it
    started: list[subprocess.Popen[bytes]] = []
    popen = subprocess.Popen

    def recording(*args, **kwargs):
        started.append(popen(*args, **kwargs))
        return started[-1]

    with monkeypatch.context() as m:
        m.setattr("simcore.host.agent_channel.subprocess.Popen", recording)
        m.setattr(agent_channel, "StderrRing", _raise(RuntimeError("can't start new thread")))
        with pytest.raises(RuntimeError, match="new thread"):
            agent_channel.spawn_worker(home=tmp_path, run_seed=1, limits=WorkerLimits(256, 2**30, 2**33), inherited={})
    assert started[0].returncode == -signal.SIGKILL
    assert started[0].stderr is not None
    assert started[0].stderr.closed  # closed by spawn_worker, not left to the test (delta 1 CL-D4)


class _Ring:
    """A stderr ring whose drain ends only once its group is killed, or never; it logs each call in ``events``."""

    def __init__(self, events: list[str], *, ends_after_kill: bool) -> None:
        self.events, self.ends_after_kill, self.killed = events, ends_after_kill, False

    def join(self, *, timeout_s: float) -> bool:
        self.events.append("join")
        return self.killed and self.ends_after_kill


def _worker(monkeypatch, ring: _Ring, waits: list[int | None]) -> agent_channel.Worker:
    """A worker over a fake process whose ``wait`` gives ``waits`` in turn, ``None`` a timeout."""
    host_end, worker_end = socket.socketpair()
    worker_end.close()

    def kill(self) -> None:
        ring.events.append("kill")
        ring.killed = True

    def wait(timeout: float) -> int:
        ring.events.append("wait")
        if (status := waits.pop(0)) is None:
            raise subprocess.TimeoutExpired("worker", timeout)
        return status

    monkeypatch.setattr(agent_channel.Worker, "_kill_group", kill)
    return agent_channel.Worker(SimpleNamespace(wait=wait, pid=-1), host_end, ring)  # type: ignore[arg-type]


def test_close_kills_the_group_before_it_reaps_and_raises_if_stderr_outlives_the_kill(monkeypatch):
    # round 1 CL-S1, delta 1 EX-D1/CL-D2: bounded waits, the group killed only before the worker is reaped (an
    # unreaped worker keeps its pid, so the group's id can't be another's), then a typed error, never a hang
    events: list[str] = []
    assert _worker(monkeypatch, _Ring(events, ends_after_kill=True), [0]).close(timeout_s=0.01) == 0
    assert events == ["join", "kill", "join", "wait"]
    events = []
    with pytest.raises(agent_channel.WorkerOutlivedItsKill, match="stderr is still open"):
        _worker(monkeypatch, _Ring(events, ends_after_kill=False), [0]).close(timeout_s=0.01)
    assert events == ["join", "kill", "join", "wait"]


def test_a_worker_that_closed_its_stderr_but_runs_on_is_killed_then_reaped(monkeypatch):
    events: list[str] = []
    ring = _Ring(events, ends_after_kill=True)
    ring.killed = True  # its stderr drains at once
    assert _worker(monkeypatch, ring, [None, -9]).close(timeout_s=0.01) == -9
    assert events == ["join", "wait", "kill", "wait"]


@pytest.mark.parametrize("error", [ProcessLookupError(), PermissionError()])
def test_a_group_with_no_live_member_is_no_failure(monkeypatch, error):
    # delta 1 CL-D1: macOS answers EPERM for a group whose one member is the exited, unreaped worker
    with monkeypatch.context() as m:
        m.setattr("simcore.host.agent_channel.os.killpg", _raise(error))
        agent_channel.Worker(SimpleNamespace(pid=-1), None, None)._kill_group()  # type: ignore[arg-type]


def test_a_hash_seed_past_the_modulus_or_zero_is_refused(tmp_path):
    # round 1 TB-S3; the interpreter itself refuses one past 2**32 - 1 before a spawned worker could
    env = worker_environment(home=tmp_path, run_seed=1, inherited={})
    for seed in ("0", "4294967296", "-1", "x"):
        assert _code(check_environment, {**env, "PYTHONHASHSEED": seed}, FLAGS, platform="linux") is (
            WorkerRefusal.ENVIRONMENT
        )


def test_descriptors_that_cannot_be_listed_are_a_refusal(tmp_path):
    assert _code(agent_worker.open_descriptors, str(tmp_path / "none")) is WorkerRefusal.STDIO
    assert 0 in agent_worker.open_descriptors()


def test_a_purge_clears_the_stderr_ring():
    import io  # noqa: PLC0415

    from simcore.host.agent_channel import StderrRing  # noqa: PLC0415

    ring = StderrRing(io.BufferedReader(io.BytesIO(b"a guest's words")))
    assert ring.join(timeout_s=60.0)
    assert ring.tail() == b"a guest's words"
    ring.purge()
    assert ring.tail() == b""


def test_a_process_whose_stdout_is_not_dev_null_fails_the_stdio_seal():
    # pytest's own stdout is its capture file or a terminal, never /dev/null: the host's stdio, as ATR-S1 refuses
    assert _code(agent_worker.check_stdio, 1000) is WorkerRefusal.STDIO


def test_serve_waits_for_the_hosts_close_and_refuses_a_byte_first(capsys):
    host_end, worker_end = socket.socketpair()
    host_end.close()
    assert agent_worker.serve(worker_end) == 0
    host_end, worker_end = socket.socketpair()
    with host_end:
        host_end.sendall(b"{")
        assert agent_worker.serve(worker_end) == WorkerRefusal.UNEXPECTED_FRAME
    assert "before the codec" in capsys.readouterr().err


def test_seal_refuses_a_limit_the_os_refuses(monkeypatch, tmp_path):
    host_end, argv, around = _sealing(monkeypatch, tmp_path, limits=_raise(OSError("setrlimit")))
    with host_end:
        assert _code(agent_worker.seal, argv, around=around) is WorkerRefusal.LIMITS


def test_seal_hands_set_limits_the_os_its_surroundings_name(monkeypatch, tmp_path):
    # delta 2 AR2-1, EX2-1: a platform not the host's, so a literal or sys.platform in the wiring goes red
    seen: list[str] = []
    host_end, argv, around = _sealing(
        monkeypatch, tmp_path, limits=lambda args, resource, platform: seen.append(platform)
    )
    around = dataclasses.replace(around, platform="no-host-has-this-os")
    with host_end:
        agent_worker.seal(argv, around=around).close()
    assert seen == ["no-host-has-this-os"]


def test_surroundings_are_this_processs_read_once():
    around = agent_worker.surroundings()
    assert (around.environ, around.platform, around.cwd) == (dict(os.environ), sys.platform, Path.cwd())
    assert around.environ is not os.environ  # a copy: the seals judge what the worker started with
