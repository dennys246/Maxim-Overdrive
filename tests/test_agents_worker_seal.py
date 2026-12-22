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

import errno
import os
import socket
import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

import pytest

from simcore.core.agent_data import WorkerLimits
from simcore.host.agent_channel import (
    COVERAGE_VARIABLES,
    STDERR_RING_BYTES,
    WORKER_MODULE,
    StderrRing,
    Worker,
    WorkerPlatformRefused,
    WorkerRefusal,
    exit_refusal,
    hash_seed,
    prepare_home,
    spawn_worker,
    worker_argv,
    worker_environment,
)

LIMITS = WorkerLimits(open_files=256, file_size_bytes=2**30 + 2**27, address_space_bytes=8 * 2**30)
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
    stdout: int | None = subprocess.DEVNULL,
    flags: tuple[str, ...] = ("-s", "-P"),
    extra_fd: bool = False,
    caps: str | None = None,
) -> tuple[subprocess.Popen[bytes], socket.socket, StderrRing]:
    """A worker as ``spawn_worker`` starts one, with one thing planted: an environment edit, an argv, a driver that
    runs ``seal`` then a planted act, inherited stdout, other interpreter flags, an extra descriptor or other limits
    (``caps``, as ``--limits`` takes them)."""
    home = prepare_home(tmp_path / "home") if (tmp_path / "home").exists() else _new_home(tmp_path)
    host_end, worker_end = socket.socketpair()
    env = worker_environment(home=home, run_seed=7, inherited=_inherited())
    if edit is not None:
        edit(env)
    fd = worker_end.fileno()
    extra = os.open(os.devnull, os.O_RDONLY) if extra_fd else None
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
            stdin=subprocess.DEVNULL,
            stdout=stdout,
            stderr=subprocess.PIPE,
            close_fds=True,
            pass_fds=keep,
        )
    finally:
        worker_end.close()
        if extra is not None:
            os.close(extra)
    return process, host_end, StderrRing(process.stderr)


def _new_home(tmp_path: Path) -> Path:
    (tmp_path / "home").mkdir()
    return prepare_home(tmp_path / "home")


def _ended(process: subprocess.Popen[bytes], channel: socket.socket, ring: StderrRing) -> tuple[int, bytes]:
    channel.close()
    status = process.wait(timeout=TIMEOUT_S)
    ring.join()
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


def test_a_worker_holding_a_descriptor_beyond_stdio_and_its_channel_refuses_to_start(tmp_path):
    assert _refused(tmp_path, extra_fd=True) is WorkerRefusal.STDIO


@pytest.mark.parametrize(
    "argv",
    [[], ["--fd", "x", "--limits", "1,2,3"], ["--fd", "0", "--limits", "1,2,3"], ["--fd", "99", "--limits", "1,1,1"]],
)
def test_a_worker_with_a_bad_argv_or_no_channel_refuses_to_start(tmp_path, argv):
    assert _refused(tmp_path, argv=argv) is WorkerRefusal.ARGV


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
        f.write(b"x" * {2**16 + 1})
        f.flush()
except OSError as e:
    channel.sendall(str(e.errno).encode())
channel.close()
"""


def test_a_write_past_the_file_size_limit_fails_and_the_worker_lives(tmp_path):
    # Trust D-N2: with SIGXFSZ ignored the write fails with EFBIG; without, the kernel would kill the worker.
    # Unmeasured: coverage's own data file would meet the 64 KiB limit too, and be left torn.
    caps = f"{LIMITS.open_files},{2**16},{LIMITS.address_space_bytes}"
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
    assert channel.recv(64) == b"after-burst"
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


def test_an_agent_home_is_absolute():
    with pytest.raises(TypeError, match="absolute"):
        worker_environment(home=Path("home"), run_seed=1, inherited={})


def test_a_worker_that_outlives_its_close_is_killed_and_reaped(tmp_path):
    process, channel, ring = _spawn(tmp_path, driver=_driver("import signal\nsignal.pause()"))
    assert Worker(process, channel, ring).close(timeout_s=0.5) < 0  # killed by a signal
