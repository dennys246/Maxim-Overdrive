# Round 1: Concurrency and lanes

Reader: Concurrency and lanes. Branch `phase1/agents-worker` at a970b28e, read in `<export>` (`work_concurrency`), run
with `<venv>/bin/python`, `PYTHONPATH=src:.`, `-p no:cacheprovider`, HOME under the scratch area. `import simcore`
resolves to `<export>/src` in the host process.

**Caveat on method.** Spawned workers get the allowlisted environment (no `PYTHONPATH`), so the child interpreter imports
`simcore` from `<venv>`'s editable install, which points at the branch's worktree, not at `<export>`. Host-side
mutations (`agent_channel.py`, the tests) were therefore measurable here; worker-side mutations (`agent_worker.py`)
were not, and I made none. The worktree's `agent_worker.py` is the same commit as the export's, so the unmutated
behaviour observed is the branch's. A side effect: under `--cov` in `<export>`, `agent_worker.py` reports 0 %, which
is this export's path mismatch, not a branch defect.

Summary: 0 BLOCKER, 3 SHOULD-FIX, 4 NIT.

## What held up (measured)

- **Flakiness under xdist.** `tests/test_agents_worker_seal.py` (38 tests), `-n 8 -p no:randomly`, 3 runs: 38 passed
  each (about 2 s). Then `-n 16` with 12 `yes` CPU burners running, 10 runs: 38 passed each (4.1 to 4.9 s). Then
  `-n 8 --cov`, 3 runs: 38 passed each. No flake seen, including the 0.5 s kill test and the 1 MiB stderr burst.
- **fd and thread lifetimes on the success path.** A probe spawned 48 workers concurrently from 16 threads through the
  shipped `spawn_worker`, closed all 48 concurrently with `close(timeout_s=60)`, three rounds, under `-W error`:
  2 host fds and 1 drain thread per live worker; after each round fds back to baseline (+0), threads +0, every status 0,
  `os.waitpid(-1, WNOHANG)` reports no child left (no zombies), no `ResourceWarning`.
- **Popen failure path.** `spawn_worker`'s `except BaseException: host_end.close()` is guarded: replacing that line with
  `pass` turns `tests/test_agents_worker_units.py::test_a_spawn_that_fails_closes_both_ends_and_raises` red
  (`PytestUnraisableExceptionWarning`), restored after. `worker_end` is closed in `finally` on both paths; Popen closes
  its own stderr pipe on a failed exec.
- **pass_fds / close_fds.** Both socketpair ends and the stderr pipe are created non-inheritable; `close_fds=True` with
  `pass_fds=(worker_end,)` makes only the worker's end inheritable, in that child only, so concurrent spawns from
  several threads cannot leak one worker's host end into another worker (consistent with the 48-way probe: every
  worker passed `check_stdio`).
- **Drain lock discipline.** One lock guards the buffer; `tail`/`purge` copy or clear under it; the drain thread owns
  and closes the stream at EOF; trim keeps the newest `STDERR_RING_BYTES`. Nothing in the host takes the lock while
  blocking. No finding.
- **Latch vs. forking.** In a latched interpreter, `os.fork`, `os.posix_spawn`, `os.system` and `os.forkpty` all raise
  `OfflineRefusal` (probe against the locked pymaxim). This matters for CL-S1: the Python-level spawn paths are shut.

## Findings

### CL-S1 — SHOULD-FIX — `src/simcore/host/agent_channel.py::Worker.close` (and `StderrRing.join`)

**Defect.** After the kill, `close` calls `self.stderr.join()` with no timeout. The drain thread only ends at EOF on the
stderr pipe, and EOF only arrives when *every* holder of the pipe's write end has closed it. `kill()` signals the
worker's pid alone, not its process group, so any descendant that inherited fd 2 keeps the pipe open and `close`
blocks for as long as that descendant lives. The docstring claims §11 ("it never freezes the host"); this path can.

**Failure scenario.** A worker (or a native library it loads) forks at the C level after the latch, for example a C
extension calling `fork()`/`popen()`, or `ctypes` `libc.fork()`; the latch patches Python's spawn APIs, not libc. The
worker then hangs; the host calls `close(timeout_s=…)`; the worker is killed and reaped (status −9), and then the host
thread blocks in `join()` until the grandchild exits, which may be never. If that thread is the world loop, the world
freezes, which is exactly what §11 forbids.

**Evidence.** Probe (`_spawn` + `_driver` from the seal tests): the sealed worker forks via `ctypes`
`libc.fork()`, the grandchild closes fds 3..255 and sleeps 30 s, the worker sends `forked` then `signal.pause()`s.
`Worker(...).close(timeout_s=0.5)` run in a thread: after 10 s the thread was still alive, `process.returncode == -9`
(the kill and reap happened; the join is what blocks).

**Fix.** (a) Bounded join, e.g. `StderrRing.join(timeout)` and `self.stderr.join(timeout_s)` in `close`:
**verified** for liveness with the same probe (close returned −9 after 1.01 s). It leaves the daemon drain thread and
the pipe's read end alive until the descendant exits, and the descendant itself survives, so it bounds the freeze but
leaks; the author decides whether that is acceptable or whether a leak needs reporting. (b) `start_new_session=True`
plus `os.killpg` on timeout would kill descendants that don't `setsid` themselves; **unverified**, and it changes
terminal signal delivery (a Ctrl-C no longer reaches workers), which is a design choice, not mine to make.

**Status:** open.

### CL-S2 — SHOULD-FIX — `tests/test_agents_worker_seal.py::test_a_worker_that_outlives_its_close_is_killed_and_reaped`

**Defect.** The test that holds §11's kill path cannot go red: it hangs. With `self.process.kill()` deleted from
`Worker.close`, `TimeoutExpired` is still caught and the following unbounded `self.process.wait()` waits forever on a
worker sitting in `signal.pause()`. There is no `pytest-timeout` in the venv and no `timeout-minutes` in any
`.github/workflows/*.yml`, so the gate never prints PASS or FAIL locally and a CI job runs to GitHub's 6-hour default.
CLAUDE.md: "Prove a guard by deleting what it guards ... watch the test go red"; a hang is not red. The assertion
`< 0` is also loose: any signal death passes, not specifically the kill.

**Failure scenario.** A refactor of `close` drops or misorders the kill (or `kill` is moved after an unbounded wait);
every gate run hangs instead of naming the broken test; under xdist the hung worker process holds a CI runner for
hours. The same applies to any future regression that makes `close` block (CL-S1's join included).

**Evidence.** Mutant `self.process.kill()` → `pass`: `pytest -k outlives` still running after 25 s (killed by hand,
orphaned `signal.pause` worker cleaned up). `grep -rn timeout .github/workflows/` finds nothing; `import pytest_timeout`
fails.

**Fix.** Run `close` in a daemon thread, `join(TIMEOUT_S)`, kill and reap the process if the thread is still alive, and
assert the result is `[-signal.SIGKILL]`. **Verified:** unmutated it passes (0.6 s); with the kill mutant (and
`TIMEOUT_S` lowered to 5 s only to shorten the run) it fails in 5.1 s instead of hanging. Restored after.

**Status:** open.

### CL-S3 — SHOULD-FIX — `src/simcore/host/agent_worker.py::check_stdio`

**Defect.** The descriptor scan is `range(3, open_files)`, where `open_files` is the `--limits` value the worker is
about to set, and it runs *before* `set_limits`. Lowering `RLIMIT_NOFILE` does not close descriptors already open
above it, so any descriptor numbered at or above `open_files` (256 in `data/agents/worker.yaml`) passes the seal and
stays open for the worker's life. The docstring's "checked over every descriptor the hard limit allows" is the hard
limit after the seal, not the one in force when the descriptors arrived (here the host's is 1,048,576 soft, unlimited
hard). ATR-S1's claim, "no descriptor but stdio and the channel is open", is not what is checked.

**Failure scenario.** The host's fd numbers grow with load (2 fds per live worker, measured, plus client sockets and
logs); past about 125 NPCs, or with many clients, new descriptors are numbered above 256. A later change that
regresses `close_fds` or adds a descriptor to `pass_fds` hands the worker a host descriptor (a client socket, the
intent log) numbered above 256; the seal that exists to catch exactly that passes, and the worker holds the host's
descriptor. The shipped path today passes only the channel (`close_fds=True`), so this is a guard that does not cover
its claim, not a live leak.

**Evidence.** Probe: host `dup2`s `/dev/null` to fd 300 and passes it with `pass_fds=(channel, 300)`; a driver running
the shipped `seal` then `os.fstat(300)` reported `sealed with fd300 open=1`, exit 0. The existing test
`test_a_worker_holding_a_descriptor_beyond_stdio_and_its_channel_refuses_to_start` only plants a low-numbered fd, so
it cannot see this.

**Fix.** Enumerate the open descriptors instead of probing a range (`/dev/fd` on macOS, `/proc/self/fd` on Linux,
discounting the directory's own fd), or scan up to the soft `RLIMIT_NOFILE` in force at check time; plus a test
planting a descriptor above `open_files`. **Unverified** (cost of the full scan at a 1M soft limit not measured).
Overlaps the Trust boundary lens.

**Status:** open.

### CL-N1 — NIT — `src/simcore/host/agent_channel.py::spawn_worker`

**Defect.** `StderrRing(process.stderr)` is built after the `try` that protects the spawn. If it raises (thread
creation fails: `RuntimeError: can't start new thread` under a thread or memory limit), the running worker, `host_end`
and the stderr pipe are all leaked and the worker is never reaped; with no drain, a chatty worker also blocks on a
full stderr pipe.

**Failure scenario.** A host near its thread limit (one drain thread per NPC, measured) fails to spawn the next
worker and leaves a live, unreaped process behind with the host's end of its channel unowned.

**Fix.** Construct the ring inside the protected region and on failure close `host_end`, kill and reap the process.
**Unverified.** Trigger: the step that spawns workers on the shipped path (restarts, §11).

**Status:** open.

### CL-N2 — NIT — `src/simcore/host/agent_channel.py::Worker.close`

**Defect.** `close` is the worker's only stop, and it is graceful-then-kill: it blocks its caller up to `timeout_s`
before the kill, then `wait()` without a bound. §11 says a hung worker "is killed"; if the pump routes a hung worker
through `close`, the world loop waits `timeout_s` per hung NPC before the kill (CL-S1 aside). Part 2 has no caller on
the world loop, so nothing freezes today.

**Failure scenario.** Part 3's pump detects `hung` on the world thread and calls `close(timeout_s=T)`: each tick that
retires a hung NPC stalls by T; several at once stall by n×T.

**Fix.** None proposed (a design question for the pump). Trigger: part 3 / the pump step that implements §11.

**Status:** open.

### CL-N3 — NIT — `tests/test_agents_worker_seal.py::test_a_stderr_burst_never_stalls_the_channel_and_the_ring_keeps_the_last_64_kib`

**Defect.** `channel.recv(64) == b"after-burst"` assumes one `recv` returns the whole 11-byte `sendall`. A stream
socket may split it. Not observed in 13 loaded runs; AF_UNIX on macOS and Linux delivers it whole in practice.

**Failure scenario.** A rare red on a loaded runner, read as a ring regression.

**Fix.** Read until 11 bytes or EOF, as `_report` does. **Unverified.**

**Status:** open.

### CL-N4 — NIT — `tests/test_agents_worker_seal.py::_report`, `_refused`, `_ended`

**Defect.** On a failure path (a `recv` timeout in `_report`, an assertion before `_ended`), the spawned worker is
neither killed nor reaped, and `_ended`'s `ring.join()` is unbounded (CL-S1's hang, in the test helpers).

**Failure scenario.** A regression that makes a driver hang leaves orphan workers behind under xdist, and a stderr
holder (CL-S1's scenario) hangs the helper rather than failing.

**Fix.** A fixture or `try/finally` that kills and reaps the process and joins the ring with a bound. **Unverified.**

**Status:** open.
