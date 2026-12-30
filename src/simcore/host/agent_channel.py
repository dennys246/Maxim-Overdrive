"""The host side of the agent channel (agent_channel.md §1 to §3): spawning an NPC's worker, sealed, and reading how it
ended. The codec (§4 to §10) is the agent line's part 3; until it lands the worker answers no message, and its exit
status carries its refusals only (part 3 moves the success report to ``hello``).

A worker is a fresh interpreter run ``-s -P``, never ``-I`` (which implies ``-E`` and so ignores ``PYTHONHASHSEED``,
ATR-B1) and never ``multiprocessing`` (whose ``Connection.recv`` unpickles). It talks over one end of a
``socket.socketpair()`` passed by descriptor; the host closes its copy of that end at once. Its environment is an
allowlist built here (§3), never a scrub of the host's, and its stdin and stdout are ``/dev/null``: nothing of the
host's stdio reaches it (ATR-S1). Its stderr is drained concurrently into a bounded ring, never written to disk, so a
burst can't stall the channel (D-N3).

POSIX only: Maxim's offline latch ships for POSIX alone, so off it the host refuses to spawn with a typed error
(``known_gaps/real-npcs-run-on-macos-and-linux-only.md``); the scripted double, which needs neither, is unaffected.
"""

from __future__ import annotations

import os
import signal
import socket
import subprocess
import sys
import threading
from collections.abc import Mapping
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path

from simcore.core.agent_data import WorkerLimits
from simcore.core.checks import RUN_SEED_LIMIT

WORKER_MODULE = "simcore.host.agent_worker"
STDERR_RING_BYTES = 64 * 2**10  # per agent, oldest bytes dropped (§2)
HASH_SEED_MODULUS = 4294967295  # boundaries.md §6.3: PYTHONHASHSEED is (run_seed mod this) + 1, never 0
MINIMAL_PATH = "/usr/bin:/bin"
# §3's allowlist. The agent home's own variables, each a path under it (an unset HOME falls back to the real one,
# ATR-B2); the thread pins; the locale; and coverage's, admitted by name only when the host has them (ST-S2), so the
# gate measures the worker. No key, no MAXIM_*, no TZ.
HOME_VARIABLES: Mapping[str, str] = {
    "HOME": ".",
    "XDG_CONFIG_HOME": ".config",
    "XDG_CACHE_HOME": ".cache",
    "XDG_DATA_HOME": ".local/share",
    "TMPDIR": "tmp",
    "HF_HOME": ".cache/huggingface",
}
FIXED_VARIABLES: Mapping[str, str] = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "LANG": "C.UTF-8",
    "PATH": MINIMAL_PATH,
}
COVERAGE_VARIABLES = ("COVERAGE_PROCESS_CONFIG", "COVERAGE_PROCESS_START")
REQUIRED_VARIABLES = frozenset({"PYTHONHASHSEED", *HOME_VARIABLES, *FIXED_VARIABLES})
ALLOWED_VARIABLES = REQUIRED_VARIABLES | frozenset(COVERAGE_VARIABLES)


class WorkerRefusal(IntEnum):
    """Why a worker refused to start: its exit status (sysexits' range, clear of Python's own 1 and 2). Closed and
    append-only; the host reads anything else as a crash."""

    ARGV = 64  # its argv isn't ``--fd <n> --limits <nofile>,<fsize>,<as>``
    ENVIRONMENT = 65  # a variable outside the allowlist, missing or not at its fixed value, a hash seed outside
    # [1, HASH_SEED_MODULUS], or a flag not -s -P (delta 1 WI-D5)
    REAL_HOME = 66  # a home variable not its place, or leading out, or ``~`` outside: the real home could be read
    STDIO = 67  # stdin or stdout isn't /dev/null, or a descriptor beyond stdio and the channel is open
    LIMITS = 68  # a hard limit couldn't be set where the OS allows it
    LATCH = 69  # Maxim's offline latch didn't engage
    UNEXPECTED_FRAME = 70  # bytes arrived before the codec exists (part 3)


class WorkerPlatformRefused(RuntimeError):
    """The host refused to spawn a worker on a platform Maxim's offline latch doesn't hold on (not POSIX)."""


class WorkerOutlivedItsKill(RuntimeError):  # who handles it: part 8, which maps exits to agent_failed (WI-N3)
    """A worker's stderr was still held open after its process group was killed: something it started escaped the
    group (a new session). The worker itself is reaped; the host was not frozen waiting for the rest (§11)."""


def hash_seed(run_seed: int) -> str:
    """The workers' ``PYTHONHASHSEED`` for ``run_seed`` (boundaries.md §6.3), never 0. The run seed is the host's own
    value, so one that isn't a whole number below 2**53 is a programming error (round 1 DR-N3)."""
    if isinstance(run_seed, bool) or not isinstance(run_seed, int) or not 0 <= run_seed < RUN_SEED_LIMIT:
        raise TypeError(f"a run seed is a whole number below 2**53, got {run_seed!r}")
    return str(run_seed % HASH_SEED_MODULUS + 1)


def worker_environment(*, home: Path, run_seed: int, inherited: Mapping[str, str]) -> dict[str, str]:
    """§3's allowlist for a worker whose agent home is ``home`` (absolute): every value built here, and from
    ``inherited`` (the host's environment) only coverage's variables, by name."""
    if not home.is_absolute():  # the host's own value: a programming error, not bad input
        raise TypeError(f"an agent home is an absolute path, got {home}")
    homes = {name: str(home / rel) if rel != "." else str(home) for name, rel in HOME_VARIABLES.items()}
    measured = {name: inherited[name] for name in COVERAGE_VARIABLES if name in inherited}
    return {"PYTHONHASHSEED": hash_seed(run_seed), **FIXED_VARIABLES, **homes, **measured}


def worker_argv(fd: int, limits: WorkerLimits) -> list[str]:
    """The worker's command line (§2): a fresh interpreter, ``-s -P``, its channel's descriptor and its limits."""
    caps = f"{limits.open_files},{limits.file_size_bytes},{limits.address_space_bytes}"
    return [sys.executable, "-s", "-P", "-m", WORKER_MODULE, "--fd", str(fd), "--limits", caps]


def prepare_home(home: Path) -> Path:
    """``home`` resolved, with the directories its variables name made: a worker's cwd and every path it may write."""
    real = home.resolve(strict=True)
    for rel in HOME_VARIABLES.values():
        (real / rel).mkdir(parents=True, exist_ok=True)
    return real


class StderrRing:
    """A worker's stderr, drained by its own thread into the last ``STDERR_RING_BYTES``, oldest dropped (§2)."""

    def __init__(self, stream: object) -> None:
        self._buffer = bytearray()
        self._lock = threading.Lock()
        self._thread = threading.Thread(target=self._drain, args=(stream,), name="agent-stderr", daemon=True)
        self._thread.start()

    def _drain(self, stream: object) -> None:
        read = stream.read1  # type: ignore[attr-defined]  # a BufferedReader: Popen's stderr pipe
        with stream:  # type: ignore[attr-defined]  # closed by the thread that drains it, at the worker's EOF
            while chunk := read(STDERR_RING_BYTES):
                with self._lock:
                    self._buffer += chunk
                    del self._buffer[: max(0, len(self._buffer) - STDERR_RING_BYTES)]

    def tail(self) -> bytes:
        with self._lock:
            return bytes(self._buffer)

    def purge(self) -> None:
        with self._lock:
            self._buffer.clear()

    def join(self, *, timeout_s: float) -> bool:
        """Wait at most ``timeout_s`` for the drain to reach the worker's EOF; whether it did."""
        self._thread.join(timeout_s)
        return not self._thread.is_alive()


@dataclass(frozen=True)
class Worker:
    """A spawned worker: its process, the host's end of its channel and its stderr ring."""

    process: subprocess.Popen[bytes]
    channel: socket.socket
    stderr: StderrRing

    def close(self, *, timeout_s: float) -> int:
        """Close the host's end (the worker reads EOF and exits), drain its stderr and reap it; its exit status.
        Every wait is bounded (§11: it never freezes the host). A stderr still open after ``timeout_s`` (the worker
        hung, or something it forked holds it, round 1 CL-S1) gets the worker's process group killed, and a worker
        still running after its drain gets the same; a stderr open even then is a ``WorkerOutlivedItsKill``, raised
        once the worker is reaped. The group is killed only before the worker is reaped: an unreaped worker, even
        exited, keeps its pid, so the group's id can't name another process's group (delta 1 EX-D1, WI-D3, CL-D2).
        A drain slower than ``timeout_s`` reads as a hung worker, even one that exited 0; part 8 bounds the drain
        apart from the kill (CL-D2, `checklists.md`). Every wait is ``timeout_s``, so close can block for four of
        them. A worker the kernel can't end even then raises ``subprocess.TimeoutExpired`` (CL-D6)."""
        self.channel.close()
        drained = self.stderr.join(timeout_s=timeout_s)
        if not drained:
            self._kill_group()
            drained = self.stderr.join(timeout_s=timeout_s)
        try:
            status = self.process.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            self._kill_group()
            status = self.process.wait(timeout=timeout_s)
        if not drained:
            raise WorkerOutlivedItsKill(f"worker {self.process.pid} exited {status}; its stderr is still open")
        return status

    def _kill_group(self) -> None:
        """SIGKILL to the worker's process group (its own session, ``spawn_worker``); a group with no live member
        left is no failure. Linux answers that ``ESRCH``; macOS answers ``EPERM`` when the group's one member is the
        exited, unreaped worker (delta 1 CL-D1, 4 of 180 probe runs)."""
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):  # no live member: nothing to kill
            return


def spawn_worker(
    *, home: Path, run_seed: int, limits: WorkerLimits, inherited: Mapping[str, str], platform: str = os.name
) -> Worker:
    """A worker for the agent whose home is ``home``, sealed as §2 and §3 say, or a ``WorkerPlatformRefused`` off
    POSIX. ``inherited`` is the host's environment, read for coverage's variables alone."""
    if platform != "posix":
        raise WorkerPlatformRefused(
            f"real NPCs need Maxim's offline latch, which holds on POSIX only (os.name is {platform!r})"
        )
    real = prepare_home(home)
    host_end, worker_end = socket.socketpair()
    try:
        process = subprocess.Popen(
            worker_argv(worker_end.fileno(), limits),
            env=worker_environment(home=real, run_seed=run_seed, inherited=inherited),
            cwd=real,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            close_fds=True,
            pass_fds=(worker_end.fileno(),),
            start_new_session=True,  # its own process group, so close can kill whatever it forks (round 1 CL-S1)
        )
    except BaseException:
        host_end.close()
        raise
    finally:
        worker_end.close()  # the host's copy of the child's end, at once (§2)
    try:
        ring = StderrRing(process.stderr)
    except BaseException:  # the drain couldn't start: end the worker rather than leak it (round 1 CL-N1)
        host_end.close()
        with process:  # Popen's exit closes the stderr pipe no drain will (delta 1 CL-D4), then reaps
            process.kill()
        raise
    return Worker(process, host_end, ring)


def exit_refusal(status: int) -> WorkerRefusal | None:
    """The refusal a worker's exit status names, or None for any other status (a crash, a signal, or 0)."""
    return next((r for r in WorkerRefusal if r.value == status), None)
