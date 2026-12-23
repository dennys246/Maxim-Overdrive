"""An NPC worker's entry (agent_channel.md §1 to §3): ``python -s -P -m simcore.host.agent_worker --fd <n> --limits
<nofile>,<fsize>,<as>``, spawned by ``simcore.host.agent_channel``, never imported by the host process.

Before anything of Maxim's runs, the worker seals itself, in order: it adopts its channel's descriptor (adoption
without a family is refused once the latch is up, so it comes first; the pre-opened pair survives ``engage()``),
checks its environment is §3's allowlist and its home is the agent home, checks its stdio is not the host's, sets
hard limits (soft equal to hard, so it can't raise them) and engages Maxim's offline latch. A step that fails exits
with its ``WorkerRefusal``: the exit status carries refusals only, and part 3 moves the success report to ``hello``.
Until part 3's codec exists the worker answers no message: it waits for the host to close its end, and refuses any
byte that arrives first.

It is the one agent module that imports ``maxim`` (boundaries.md §8.1), and it builds one agent, on one thread,
never a pool: Maxim's determinism claim covers single-threaded loop paths only (``OneAgent``).
"""

from __future__ import annotations

import errno
import os
import signal
import socket
import stat
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from simcore.core.agent_data import WorkerLimits
from simcore.core.refusals import Refused
from simcore.host.agent_channel import (
    ALLOWED_VARIABLES,
    FIXED_VARIABLES,
    HASH_SEED_MODULUS,
    HOME_VARIABLES,
    REQUIRED_VARIABLES,
    WorkerRefusal,
)

_FLAGS_REQUIRED = ("no_user_site", "safe_path")  # -s -P
# Names the OS itself adds to a process's environment, never the host's: macOS's CoreFoundation sets this one (its
# value is the user's text encoding and uid) in any process started without it.
OS_ADDED = {"darwin": frozenset({"__CF_USER_TEXT_ENCODING"})}
_FLAGS_REFUSED = ("ignore_environment", "isolated")  # -E or -I would ignore PYTHONHASHSEED (ATR-B1)


class Refusal(Exception):
    """A seal that failed: the worker exits with ``code``."""

    def __init__(self, code: WorkerRefusal, why: str) -> None:
        super().__init__(f"{code.name}: {why}")
        self.code = code


@dataclass(frozen=True)
class Args:
    fd: int
    limits: WorkerLimits


def parse_args(argv: Sequence[str]) -> Args:
    """``--fd <n> --limits <nofile>,<fsize>,<as>``, each a whole number written in ASCII digits, the limits within
    ``data/agents/worker.yaml``'s format (O254), or ARGV."""
    if len(argv) != 4 or argv[0] != "--fd" or argv[2] != "--limits":
        raise Refusal(WorkerRefusal.ARGV, f"expected --fd <n> --limits <a>,<b>,<c>, got {len(argv)} arguments")
    words = [argv[1], *argv[3].split(",")]
    if len(words) != 4 or not all(w.isascii() and w.isdigit() and len(w) <= 18 for w in words):
        raise Refusal(WorkerRefusal.ARGV, "the descriptor and the three limits are whole numbers")
    fd, nofile, fsize, address = (int(w) for w in words)
    if fd < 3:
        raise Refusal(WorkerRefusal.ARGV, "the channel's descriptor follows stdio")
    try:
        limits = WorkerLimits(nofile, fsize, address)
    except Refused as e:  # a limit outside the format's range: the host's data didn't make this argv
        raise Refusal(WorkerRefusal.ARGV, str(e)) from e
    return Args(fd, limits)


def adopt_channel(fd: int) -> socket.socket:
    """The channel, adopted from its descriptor before the latch: once it is up, adoption without a family is
    refused, and a pair opened before it keeps working (Maxim's ``_offline`` residual, which this relies on)."""
    try:
        channel = socket.socket(fileno=fd)
    except OSError as e:
        raise Refusal(WorkerRefusal.ARGV, f"descriptor {fd} is not a socket: {e}") from e
    if channel.family != socket.AF_UNIX or channel.type != socket.SOCK_STREAM:
        channel.close()
        raise Refusal(WorkerRefusal.ARGV, f"descriptor {fd} is not one end of a stream socketpair")
    return channel


def check_environment(environ: Mapping[str, str], flags: object, *, platform: str) -> None:
    """The environment is §3's allowlist (and the names ``platform``'s OS adds itself), and the interpreter runs
    ``-s -P``, never ``-E`` or ``-I``."""
    names = set(environ) - OS_ADDED.get(platform, frozenset())
    if extra := sorted(names - ALLOWED_VARIABLES):
        raise Refusal(WorkerRefusal.ENVIRONMENT, f"variables outside the allowlist: {extra}")
    if missing := sorted(REQUIRED_VARIABLES - names):
        raise Refusal(WorkerRefusal.ENVIRONMENT, f"variables missing: {missing}")
    if wrong := sorted(name for name, value in FIXED_VARIABLES.items() if environ[name] != value):
        raise Refusal(WorkerRefusal.ENVIRONMENT, f"variables not at their fixed values: {wrong}")
    seed = environ["PYTHONHASHSEED"]
    if not (seed.isascii() and seed.isdigit() and 1 <= int(seed) <= HASH_SEED_MODULUS):
        raise Refusal(WorkerRefusal.ENVIRONMENT, "PYTHONHASHSEED is not a run's hash seed (never 0, which disables it)")
    if not all(getattr(flags, f) for f in _FLAGS_REQUIRED) or any(getattr(flags, f) for f in _FLAGS_REFUSED):
        raise Refusal(WorkerRefusal.ENVIRONMENT, "the worker runs -s -P, never -E or -I")


def check_home(environ: Mapping[str, str], cwd: Path, expanded: str) -> None:
    """The agent home is the worker's cwd, every home variable is the absolute path §3 gives it under that home
    (``HOME`` the home itself) and resolves inside it, never through a link out of it, and ``~`` (``expanded``)
    resolves inside it, so no default path of Maxim's or a library's reaches the account's real home (ATR-B2). An
    empty or relative value is refused: it would follow the cwd, which a later ``chdir`` moves."""
    home = cwd.resolve()
    for name, rel in HOME_VARIABLES.items():
        value = Path(environ[name])
        if not value.is_absolute() or value.resolve() != (home / rel).resolve():
            raise Refusal(WorkerRefusal.REAL_HOME, f"{name} is not its place in the agent home")
        if not value.resolve().is_relative_to(home):  # its place is a link out of the home (delta 1 TB-D1)
            raise Refusal(WorkerRefusal.REAL_HOME, f"{name} leads out of the agent home")
    if not Path(expanded).resolve().is_relative_to(home):
        raise Refusal(WorkerRefusal.REAL_HOME, "the user's home directory is outside the agent home")


def check_stdio(channel_fd: int) -> None:
    """stdin and stdout are ``/dev/null``, stderr is a pipe (the host's ring; a pipe is all the worker can see), and
    no descriptor but stdio and the channel is open, whatever its number (ATR-S1): nothing of the host's reaches the
    worker."""
    null = os.stat(os.devnull)
    for fd in (0, 1):
        st = os.fstat(fd)
        if not stat.S_ISCHR(st.st_mode) or st.st_rdev != null.st_rdev:
            raise Refusal(WorkerRefusal.STDIO, f"descriptor {fd} is not {os.devnull}")
    if not stat.S_ISFIFO(os.fstat(2).st_mode):
        raise Refusal(WorkerRefusal.STDIO, "stderr is not a pipe")
    if extra := [fd for fd in open_descriptors() if fd > 2 and fd != channel_fd]:  # past stdio
        raise Refusal(WorkerRefusal.STDIO, f"descriptors beyond stdio and the channel are open: {extra}")


def open_descriptors(listing: str = "/dev/fd") -> list[int]:
    """Every descriptor this process holds open, at any number: ``listing`` (``/dev/fd``, on Linux a link to
    ``/proc/self/fd``) names them, and the one its own listing opened is closed again by the time each is checked.
    A listing that can't be read is a refusal, never an empty answer."""
    try:
        names = os.listdir(listing)
    except OSError as e:
        raise Refusal(WorkerRefusal.STDIO, f"the open descriptors can't be listed: {e}") from e
    return [fd for fd in sorted(int(n) for n in names if n.isdigit()) if _is_open(fd)]


def _is_open(fd: int) -> bool:
    """Whether ``fd`` is open: only a closed descriptor answers ``EBADF``, so any other failure counts as open, and
    the seal refuses it."""
    try:
        os.fstat(fd)
    except OSError as e:
        return e.errno != errno.EBADF
    return True


def set_limits(args: Args, *, resource: object, platform: str) -> None:
    """Hard limits, soft equal to hard (§3): open files, file size and, where the OS allows it, address space.
    A hard limit already below the one asked for stays (no process can raise its own). A write past the file-size
    limit fails with ``EFBIG`` rather than killing the worker: ``SIGXFSZ`` is ignored (Trust D-N2). CPython ignores it
    at start already; the seal says so again, so nothing imported before it can have restored the default."""
    signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
    caps = {"RLIMIT_NOFILE": args.limits.open_files, "RLIMIT_FSIZE": args.limits.file_size_bytes}
    for name, cap in caps.items():
        _set(resource, name, cap)
    try:
        _set(resource, "RLIMIT_AS", args.limits.address_space_bytes)
    except ValueError:  # macOS refuses RLIMIT_AS: a known gap, so the worker runs on with no memory cap
        if platform != "darwin":  # a parameter, as check_environment's: mypy reads no OS into it
            raise
        print("agent worker: this OS refuses RLIMIT_AS; no memory cap (a known gap)", file=sys.stderr)


def _set(resource: object, name: str, cap: int) -> None:
    which = getattr(resource, name)
    _, hard = resource.getrlimit(which)  # type: ignore[attr-defined]
    value = cap if hard == resource.RLIM_INFINITY else min(cap, hard)  # type: ignore[attr-defined]
    resource.setrlimit(which, (value, value))  # type: ignore[attr-defined]


def engage_latch() -> None:
    """Maxim's offline latch, raised for good before the first frame (agent_channel.md §3)."""
    from maxim import _offline  # noqa: PLC0415  # after the limits: the worker imports nothing of Maxim's before them

    _offline.engage("an Overdrive NPC worker (agent_channel.md §3)")
    if not _offline.is_offline():
        raise Refusal(WorkerRefusal.LATCH, "the offline latch did not hold")


@dataclass(frozen=True)
class Surroundings:
    """What a worker reads of its process to judge its seals: its environment, its interpreter's flags, its cwd,
    where ``~`` leads, and its OS (``sys.platform``)."""

    environ: Mapping[str, str]
    flags: object
    cwd: Path
    tilde: str
    platform: str


def seal(argv: Sequence[str], *, around: Surroundings) -> socket.socket:
    """Every seal, in order, or a ``Refusal``; the adopted channel, closed if a later seal refuses."""
    args = parse_args(argv)
    channel = adopt_channel(args.fd)
    try:
        _seal_process(args, around)
    except Refusal:
        channel.close()
        raise
    return channel


def _seal_process(args: Args, around: Surroundings) -> None:
    check_environment(around.environ, around.flags, platform=around.platform)
    check_home(around.environ, around.cwd, around.tilde)
    check_stdio(args.fd)
    import resource  # noqa: PLC0415  # POSIX's; the host never spawns a worker elsewhere

    try:
        set_limits(args, resource=resource, platform=around.platform)
    except (ValueError, OSError) as e:
        raise Refusal(WorkerRefusal.LIMITS, str(e)) from e
    try:
        engage_latch()
    except RuntimeError as e:  # OfflineUnsupportedPlatform, or a callback the latch re-raised
        raise Refusal(WorkerRefusal.LATCH, str(e)) from e


def surroundings() -> Surroundings:
    """This process's, read once at start. ``~`` is read only to be judged: inside the agent home, or refused."""
    tilde = os.path.expanduser("~")  # shared-path-ok: read to refuse a home outside the worker's own agent home
    return Surroundings(dict(os.environ), sys.flags, Path.cwd(), tilde, sys.platform)


def serve(channel: socket.socket) -> int:
    """Until part 3's codec: wait for the host to close its end (0), and refuse any byte that comes first."""
    with channel:
        if channel.recv(1):
            print("agent worker: a frame arrived before the codec exists", file=sys.stderr)
            return WorkerRefusal.UNEXPECTED_FRAME
    return 0


class SecondAgentRefused(RuntimeError):
    """A worker asked to build a second agent: one worker steps one agent, on one thread."""


class OneAgent[T]:
    """The worker's one agent: built once, never a second (checklists, "Replay ids"; Maxim's determinism claim
    covers single-threaded loop paths only, so a worker never holds a pool)."""

    def __init__(self) -> None:
        self._agent: T | None = None

    def build(self, factory: Callable[[], T]) -> T:
        if self._agent is not None:
            raise SecondAgentRefused("this worker already holds its agent; each NPC gets a worker of its own")
        self._agent = factory()
        return self._agent


def main(argv: Sequence[str], *, around: Surroundings) -> int:
    """The worker: sealed, then served; its exit status."""
    try:
        channel = seal(argv, around=around)
    except Refusal as e:
        print(f"agent worker refused to start: {e}", file=sys.stderr)
        return e.code
    return serve(channel)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], around=surroundings()))
