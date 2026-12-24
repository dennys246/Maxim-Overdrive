"""The NPC worker starts sealed (agent_channel.md §2, §3; agents part 2): each seal observed as the worker's typed
refusal to start, its exit status, never a test-only hook.

Red-first test 2 is ``test_red_first_2_a_worker_that_could_read_the_real_home_refuses_to_start``: the worker's
environment, probed, with a planted real-home read (no ``HOME``, so ``~`` falls back to the account's real home; and a
home variable pointing outside the agent home).

Every worker here is spawned at ``_spawn`` (``tests/test_isolation.py::ALLOWED_SPAWNS``) or through the shipped
``spawn_worker``, each with an explicit environment whose HOME is under ``tmp_path``. A driver (``-c``) runs the
worker's own ``seal`` and then one planted act, reporting through the channel, so the planted act runs in a sealed
worker exactly as the shipped one would.
"""

from __future__ import annotations

import contextlib
import errno
import fcntl
import os
import resource
import signal
import socket
import subprocess
import sys
import threading
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path

import pytest

import simcore
from maxim_overdrive.data import agents
from simcore.host.agent_channel import (
    COVERAGE_VARIABLES,
    STDERR_RING_BYTES,
    WORKER_MODULE,
    StderrRing,
    Worker,
    WorkerOutlivedItsKill,
    WorkerPlatformRefused,
    WorkerRefusal,
    exit_refusal,
    hash_seed,
    prepare_home,
    spawn_worker,
    worker_argv,
    worker_environment,
)

LIMITS = agents().limits  # the shipped data/agents/worker.yaml, as a host passes it (O254; round 1 WI-S1)
TIMEOUT_S = 60.0  # a worker that hasn't finished by then is a failure, not a wait
Edit = Callable[[dict[str, str]], None]


def _inherited() -> Mapping[str, str]:
    """What the test process hands a host: its environment, so coverage's variables follow the child (ST-S2)."""
    return dict(os.environ)


def _spawn(
    tmp_path: Path,
    *,
    edit: Edit | None = None,
    argv: list[str] | None = None,
    driver: str | None = None,
    stdin: int = subprocess.DEVNULL,
    stdout: int | None = subprocess.DEVNULL,
    flags: tuple[str, ...] = ("-s", "-P"),
    extra_fd: int | None = None,
    caps: str | None = None,
) -> tuple[subprocess.Popen[bytes], socket.socket, StderrRing]:
    """A worker as ``spawn_worker`` starts one, with one thing planted: an environment edit, an argv, a driver that
    runs ``seal`` then a planted act, inherited stdout, other interpreter flags, an extra descriptor numbered at least
    ``extra_fd``, or other limits (``caps``, as ``--limits`` takes them)."""
    home = prepare_home(tmp_path / "home") if (tmp_path / "home").exists() else _new_home(tmp_path)
    env = worker_environment(home=home, run_seed=7, inherited=_inherited())
    if edit is not None:
        edit(env)
    extra = _descriptor_at_least(extra_fd) if extra_fd is not None else None  # before the pair: a failure leaks none
    try:
        host_end, worker_end = socket.socketpair()
    except OSError:
        if extra is not None:
            os.close(extra)
        raise
    fd = worker_end.fileno()
    args = argv if argv is not None else worker_argv(fd, LIMITS)[5:]
    if caps is not None:
        args[3] = caps
    entry = ["-c", driver] if driver is not None else ["-m", WORKER_MODULE]
    keep = (fd,) if extra is None else (fd, extra)
    try:
        process = subprocess.Popen(
            [sys.executable, *flags, *entry, *args],
            env=env,
            cwd=home,
            stdin=stdin,
            stdout=stdout,
            stderr=subprocess.PIPE,
            close_fds=True,
            pass_fds=keep,
            start_new_session=True,  # as spawn_worker does: close kills the worker's group
        )
    finally:
        worker_end.close()
        if extra is not None:
            os.close(extra)
    return process, host_end, StderrRing(process.stderr)


def _descriptor_at_least(lowest: int) -> int:
    """``/dev/null`` open at the lowest free descriptor numbered ``lowest`` or more."""
    first = os.open(os.devnull, os.O_RDONLY)
    try:
        return fcntl.fcntl(first, fcntl.F_DUPFD, lowest)
    finally:
        os.close(first)


def _new_home(tmp_path: Path) -> Path:
    (tmp_path / "home").mkdir()
    return prepare_home(tmp_path / "home")


def _ended(process: subprocess.Popen[bytes], channel: socket.socket, ring: StderrRing) -> tuple[int, bytes]:
    channel.close()
    if process.stdin is not None:  # a planted stdin pipe
        process.stdin.close()
    status = process.wait(timeout=TIMEOUT_S)
    assert ring.join(timeout_s=TIMEOUT_S)
    return status, ring.tail()


def _refused(tmp_path: Path, **plant: object) -> WorkerRefusal | None:
    status, tail = _ended(*_spawn(tmp_path, **plant))  # type: ignore[arg-type]
    assert status != 0, tail
    return exit_refusal(status)


def _driver(act: str) -> str:
    """A worker that seals as the shipped one does, then runs ``act`` with ``channel`` bound, then exits 0."""
    head = "import sys\nfrom simcore.host.agent_worker import seal, surroundings\n"
    return f"{head}channel = seal(sys.argv[1:], around=surroundings())\n{act}\nsys.exit(0)\n"


def _report(tmp_path: Path, act: str, **plant: object) -> bytes:
    """What a driver running ``act`` sends back over the channel, and its exit status 0."""
    process, channel, ring = _spawn(tmp_path, driver=_driver(act), **plant)  # type: ignore[arg-type]
    channel.settimeout(TIMEOUT_S)
    got = b""
    while chunk := channel.recv(4096):
        got += chunk
    status, tail = _ended(process, channel, ring)
    assert status == 0, tail
    return got


# -- red-first test 2: the environment, probed, with a planted real-home read ---------------------------------------


def _without_home(env: dict[str, str]) -> None:
    del env["HOME"]  # the plant: os.path.expanduser("~") now reads the account's real home from the password file


def _home_elsewhere(env: dict[str, str]) -> None:
    env["HOME"] = str(Path(env["HOME"]).parent)  # a home the agent home doesn't hold, as the real one is


def _cache_elsewhere(env: dict[str, str]) -> None:
    env["XDG_CACHE_HOME"] = str(Path(env["HOME"]).parent / "cache")


@pytest.mark.parametrize("plant", [_without_home, _home_elsewhere, _cache_elsewhere])
def test_red_first_2_a_worker_that_could_read_the_real_home_refuses_to_start(tmp_path, plant):
    assert _refused(tmp_path, edit=plant) in (WorkerRefusal.REAL_HOME, WorkerRefusal.ENVIRONMENT)
    if plant is not _without_home:  # a missing variable is the allowlist's refusal; a moved one is the home's
        assert _refused(tmp_path, edit=plant) is WorkerRefusal.REAL_HOME


def test_red_first_2_the_real_home_read_is_what_the_missing_home_would_reach(tmp_path):
    # The plant's premise, probed in a sealed worker's own interpreter: with HOME present, ~ is the agent home.
    home = _report(tmp_path, "channel.sendall(__import__('os').path.expanduser('~').encode())")
    assert Path(home.decode()) == (tmp_path / "home").resolve()


def test_a_sealed_worker_spawned_by_the_host_waits_for_the_host_and_exits_cleanly(tmp_path):
    (tmp_path / "home").mkdir()
    worker = spawn_worker(home=tmp_path / "home", run_seed=7, limits=LIMITS, inherited=_inherited())
    assert worker.close(timeout_s=TIMEOUT_S) == 0, worker.stderr.tail()


@pytest.mark.parametrize(
    "name", ["ANTHROPIC_API_KEY", "MAXIM_OFFLINE", "TZ", "PYTHONPATH", "LD_PRELOAD", "PYTHONSTARTUP"]
)
def test_a_variable_outside_the_allowlist_is_refused(tmp_path, name):
    def plant(env: dict[str, str]) -> None:
        env[name] = "1"

    assert _refused(tmp_path, edit=plant) is WorkerRefusal.ENVIRONMENT


@pytest.mark.parametrize("name", ["PYTHONHASHSEED", "OMP_NUM_THREADS", "TMPDIR", "HF_HOME"])
def test_a_variable_missing_from_the_allowlist_is_refused(tmp_path, name):
    assert _refused(tmp_path, edit=lambda env: env.pop(name)) is WorkerRefusal.ENVIRONMENT


@pytest.mark.parametrize("flags", [("-s",), ("-P",), ("-s", "-P", "-E"), ("-I",)])
def test_a_worker_run_without_s_and_p_or_with_e_or_i_is_refused(tmp_path, flags):
    assert _refused(tmp_path, flags=flags) is WorkerRefusal.ENVIRONMENT


# -- stdio (ATR-S1), argv, the channel ---------------------------------------------------------------------------------


def test_a_worker_given_the_hosts_stdout_refuses_to_start(tmp_path):
    assert _refused(tmp_path, stdout=None) is WorkerRefusal.STDIO


def test_a_worker_whose_stdin_is_a_pipe_refuses_to_start(tmp_path):
    # round 1 EX-S2: pytest's capture puts /dev/null on its own fd 0, so an inherited stdin proved nothing
    assert _refused(tmp_path, stdin=subprocess.PIPE) is WorkerRefusal.STDIO


def test_the_host_gives_a_worker_dev_null_for_stdin_and_stdout(monkeypatch, tmp_path):
    # round 1 EX-S2, the host's half: what spawn_worker asks Popen for, read where it asks
    asked: dict[str, object] = {}
    popen = subprocess.Popen

    def spy(*args, **kwargs):
        asked.update(kwargs)
        return popen(*args, **kwargs)

    monkeypatch.setattr("simcore.host.agent_channel.subprocess.Popen", spy)
    (tmp_path / "home").mkdir()
    worker = spawn_worker(home=tmp_path / "home", run_seed=7, limits=LIMITS, inherited=_inherited())
    assert worker.close(timeout_s=TIMEOUT_S) == 0
    assert (asked["stdin"], asked["stdout"], asked["close_fds"]) == (subprocess.DEVNULL, subprocess.DEVNULL, True)
    assert asked["start_new_session"] is True  # its own group, which close kills (round 1 CL-S1)


def test_a_worker_whose_stderr_is_not_the_hosts_pipe_refuses_to_start(tmp_path):
    home = _new_home(tmp_path)
    host_end, worker_end = socket.socketpair()
    try:
        process = subprocess.Popen(
            [sys.executable, "-s", "-P", "-m", WORKER_MODULE, *worker_argv(worker_end.fileno(), LIMITS)[5:]],
            env=worker_environment(home=home, run_seed=7, inherited=_inherited()),
            cwd=home,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            pass_fds=(worker_end.fileno(),),
        )
    finally:
        worker_end.close()
    host_end.close()
    assert exit_refusal(process.wait(timeout=TIMEOUT_S)) is WorkerRefusal.STDIO


@contextlib.contextmanager
def _soft_open_files_at_least(count: int) -> Iterator[None]:
    """This process's soft open-files limit raised to ``count`` within its hard limit, and restored: a gate's shell
    may start pytest at 256, below a descriptor the test must open."""
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    assert hard == resource.RLIM_INFINITY or hard >= count, f"this process's hard limit {hard} is below {count}"
    resource.setrlimit(resource.RLIMIT_NOFILE, (max(soft, count), hard))
    try:
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))


@pytest.mark.parametrize("lowest", [3, 400])  # 400: above the worker's open-files limit (round 1 TB-S1, CL-S3)
def test_a_worker_holding_a_descriptor_beyond_stdio_and_its_channel_refuses_to_start(tmp_path, lowest):
    with _soft_open_files_at_least(lowest + 1):
        assert _refused(tmp_path, extra_fd=lowest) is WorkerRefusal.STDIO


@pytest.mark.parametrize(
    "argv",
    [[], ["--fd", "x", "--limits", "1,2,3"], ["--fd", "0", "--limits", "1,2,3"], ["--fd", "99", "--limits", "-"]],
)
def test_a_worker_with_a_bad_argv_or_no_channel_refuses_to_start(tmp_path, argv):
    if argv[-1:] == ["-"]:  # a descriptor that isn't open, under limits that are good: the channel is what's missing
        argv = [*argv[:-1], worker_argv(3, LIMITS)[-1]]
    assert _refused(tmp_path, argv=argv) is WorkerRefusal.ARGV


@pytest.mark.parametrize("caps", ["3,1,1", "4,4096,1", "64,1048576,1"])
def test_limits_outside_the_worker_files_format_are_refused_before_any_seal(tmp_path, caps):
    # round 1 TB-S4: "3,1,1" crashed inside import maxim (EMFILE) and "4,4096,1" sealed; the format's ranges hold now
    assert _refused(tmp_path, caps=caps) is WorkerRefusal.ARGV


def test_a_byte_before_the_codec_is_refused_not_answered(tmp_path):
    process, channel, ring = _spawn(tmp_path)
    channel.sendall(b"{")
    status, tail = _ended(process, channel, ring)
    assert exit_refusal(status) is WorkerRefusal.UNEXPECTED_FRAME, tail


def test_off_posix_the_host_refuses_to_spawn_with_a_typed_error(tmp_path):
    with pytest.raises(WorkerPlatformRefused, match="POSIX"):
        spawn_worker(home=tmp_path, run_seed=7, limits=LIMITS, inherited={}, platform="nt")
    assert not (tmp_path / "tmp").exists()  # refused before anything was made


# -- the latch and the limits, in the sealed worker -------------------------------------------------------------------

_LATCH = """
from maxim import _offline
channel.sendall(b"pair-ok;")  # the pre-opened pair survives engage(): the residual this design relies on
for name, act in (
    ("connect", lambda: __import__("socket").create_connection(("127.0.0.1", 9), timeout=1)),
    ("spawn", lambda: __import__("subprocess").run(["true"])),
    ("adopt", lambda: __import__("socket").socket(fileno=__import__("os").dup(channel.fileno()))),
):
    try:
        act()
    except _offline.OfflineRefusal:
        channel.sendall(name.encode() + b"-refused;")
channel.close()
"""


def test_the_latch_is_up_and_the_pre_opened_pair_survives_it(tmp_path):
    assert _report(tmp_path, _LATCH) == b"pair-ok;connect-refused;spawn-refused;adopt-refused;"


_LIMITS = """
import resource
for name in ("RLIMIT_NOFILE", "RLIMIT_FSIZE"):
    channel.sendall(("%s=%d,%d;" % (name, *resource.getrlimit(getattr(resource, name)))).encode())
channel.close()
"""


def test_the_limits_are_hard_soft_equal_to_hard(tmp_path):
    report = _report(tmp_path, _LIMITS).decode()
    assert report == f"RLIMIT_NOFILE={LIMITS.open_files},{LIMITS.open_files};" + (
        f"RLIMIT_FSIZE={LIMITS.file_size_bytes},{LIMITS.file_size_bytes};"
    )


_OVERSIZED = f"""
try:
    with open("big", "wb") as f:
        f.write(b"x" * {2**20 + 1})
        f.flush()
except OSError as e:
    channel.sendall(str(e.errno).encode())
channel.close()
"""


def test_a_write_past_the_file_size_limit_fails_and_the_worker_lives(tmp_path):
    # Trust D-N2: with SIGXFSZ ignored the write fails with EFBIG; without, the kernel would kill the worker.
    # Unmeasured: coverage's own data file would meet the 1 MiB limit (the format's least) too, and be left torn.
    caps = f"{LIMITS.open_files},{2**20},{LIMITS.address_space_bytes}"
    assert _report(tmp_path, _OVERSIZED, caps=caps, edit=_unmeasured) == str(errno.EFBIG).encode()


def _unmeasured(env: dict[str, str]) -> None:
    for name in COVERAGE_VARIABLES:
        env.pop(name, None)


_BURST = f"""
sys.stderr.buffer.write(b"e" * {2**20})
sys.stderr.buffer.flush()
channel.sendall(b"after-burst")
channel.close()
"""


def test_a_stderr_burst_never_stalls_the_channel_and_the_ring_keeps_the_last_64_kib(tmp_path):
    # Concurrency D-N3: the pipe holds less than 1 MiB, so without the ring's own thread the worker blocks on stderr
    # and never sends; the ring keeps the newest bytes and drops the rest.
    process, channel, ring = _spawn(tmp_path, driver=_driver(_BURST))
    channel.settimeout(TIMEOUT_S)
    got = b""
    while len(got) < len(b"after-burst") and (chunk := channel.recv(64)):  # a stream may split it (round 1 CL-N3)
        got += chunk
    assert got == b"after-burst"
    status, tail = _ended(process, channel, ring)
    assert status == 0
    assert len(tail) == STDERR_RING_BYTES
    assert set(tail) == {ord("e")}


# -- the environment the host builds ---------------------------------------------------------------------------------


def test_the_host_builds_the_allowlist_and_takes_only_coverages_variables_by_name(tmp_path):
    inherited = {
        "COVERAGE_PROCESS_START": "c",
        "ANTHROPIC_API_KEY": "k",
        "MAXIM_OFFLINE": "1",
        "TZ": "UTC",
        "HOME": "/",
    }
    env = worker_environment(home=tmp_path, run_seed=2**53 - 1, inherited=inherited)
    assert env["COVERAGE_PROCESS_START"] == "c"
    assert not {"ANTHROPIC_API_KEY", "MAXIM_OFFLINE", "TZ"} & set(env)
    assert env["HOME"] == str(tmp_path)
    assert env["TMPDIR"] == str(tmp_path / "tmp")
    assert set(COVERAGE_VARIABLES) >= set(env) - set(worker_environment(home=tmp_path, run_seed=1, inherited={}))


@pytest.mark.parametrize(("run_seed", "seed"), [(0, "1"), (4294967294, "4294967295"), (4294967295, "1")])
def test_the_hash_seed_is_the_run_seed_mod_2_to_the_32_minus_1_plus_1_never_0(run_seed, seed):
    assert hash_seed(run_seed) == seed


@pytest.mark.parametrize("run_seed", [True, -1, 2**53, 1.0])
def test_a_run_seed_that_is_not_a_whole_number_below_2_to_the_53_is_refused(run_seed):
    with pytest.raises(TypeError, match="run seed"):
        hash_seed(run_seed)


def test_an_agent_home_is_absolute():
    with pytest.raises(TypeError, match="absolute"):
        worker_environment(home=Path("home"), run_seed=1, inherited={})


def _closed_within(worker: Worker, *, timeout_s: float) -> int:
    """``worker.close(timeout_s=...)``'s status, run on a thread the test bounds: a close that hangs is a failure
    within TIMEOUT_S, never a hung run (round 1 CL-S2; CI has no per-test timeout)."""
    result: list[int | Exception] = []

    def run() -> None:
        try:
            result.append(worker.close(timeout_s=timeout_s))
        except (WorkerOutlivedItsKill, subprocess.TimeoutExpired, OSError) as e:  # named below (delta 1 EX-D2)
            result.append(e)

    closer = threading.Thread(target=run, daemon=True)
    closer.start()
    closer.join(TIMEOUT_S)
    if not result or isinstance(result[0], Exception):  # end and reap what's left, so a failing run leaves no
        with contextlib.suppress(ProcessLookupError, PermissionError):  # process (round 1 CL-N4; delta 1 CL-D5)
            os.killpg(worker.process.pid, signal.SIGKILL)
        worker.process.wait(timeout=TIMEOUT_S)
    assert result, "close did not return: it would freeze the host"
    assert isinstance(result[0], int), f"close raised {result[0]!r}"
    return result[0]


def test_a_worker_that_outlives_its_close_is_killed_and_reaped(tmp_path):
    process, channel, ring = _spawn(tmp_path, driver=_driver("import signal\nsignal.pause()"))
    assert _closed_within(Worker(process, channel, ring), timeout_s=0.5) == -signal.SIGKILL


_FORKS = """
import ctypes
if ctypes.CDLL(None).fork() == 0:  # past the latch's os.fork: a child that holds the worker's stderr
    ctypes.CDLL(None).pause()
channel.sendall(b"forked")
channel.recv(1)
"""


def test_a_child_the_worker_forked_never_holds_its_close_open(tmp_path):
    # round 1 CL-S1: the worker exits at EOF, but a child it forked keeps its stderr open; close kills the group
    process, channel, ring = _spawn(tmp_path, driver=_driver(_FORKS), edit=_unmeasured)
    channel.settimeout(TIMEOUT_S)
    assert channel.recv(6) == b"forked"
    assert _closed_within(Worker(process, channel, ring), timeout_s=0.5) == 0


@pytest.mark.parametrize(
    "plant",
    [
        lambda env: env.update(PATH=f"{env['HOME']}:/usr/bin"),  # a PATH the model's home could shadow
        lambda env: env.update(PYTHONHASHSEED="0"),  # hash randomisation off
        lambda env: env.update(OMP_NUM_THREADS="64"),
        lambda env: env.update(LANG="C"),
    ],
)
def test_a_fixed_variable_at_another_value_is_refused(tmp_path, plant):
    # round 1 TB-S3: names alone sealed with any of these
    assert _refused(tmp_path, edit=plant) is WorkerRefusal.ENVIRONMENT


@pytest.mark.parametrize("value", ["", "tmp", "./tmp", "<outside>"])
def test_a_home_variable_that_is_empty_relative_or_elsewhere_is_refused(tmp_path, value):
    # round 1 TB-S2: "" and "tmp" resolved against the cwd and sealed, and tempfile then chose the system's
    def plant(env: dict[str, str]) -> None:
        env["TMPDIR"] = str(Path(env["HOME"]).parent / "tmp") if value == "<outside>" else value

    assert _refused(tmp_path, edit=plant) is WorkerRefusal.REAL_HOME


@pytest.mark.parametrize("rel", ["tmp", ".config"])
def test_a_home_directory_that_is_a_symlink_out_of_the_home_is_refused(tmp_path, rel):
    # delta 1 TB-D1: the host's value is right, but the directory it names leads outside; a home kept from an earlier
    # run, or restored, could link .config to the account's real one
    home = _new_home(tmp_path)
    outside = tmp_path / "outside"
    outside.mkdir()
    (home / rel).rmdir()
    (home / rel).symlink_to(outside, target_is_directory=True)
    assert _refused(tmp_path) is WorkerRefusal.REAL_HOME


def test_a_worker_runs_the_code_under_test(tmp_path):
    # round 1 WI-S2: -s -P and no PYTHONPATH, so a worker imports simcore from the venv's install. A venv installed
    # from another checkout would run that checkout's worker and test nothing here: give this worktree its own venv.
    seen = _report(tmp_path, "import simcore\nchannel.sendall(simcore.__file__.encode())")
    assert Path(seen.decode()) == Path(simcore.__file__), "this venv's simcore is another checkout's"
