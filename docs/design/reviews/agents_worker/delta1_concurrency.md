# Delta 1: Concurrency and lanes

Reader: Concurrency and lanes. Read: the fold's diff (a970b28e..e5ebdce1) in `<export>` (`work_concurrency`, one commit
of e5ebdce1), with my round 1 report, the author's fold table and `agent_channel.md` §2 and §11.

**Method.** Unlike round 1, worker-side code was measured too: a private venv `<export>/.xvenv` whose first `.pth`
puts `<export>/src` on the path and whose second adds `<venv>`'s site-packages with `site.addsitedir`. A sealed worker
started with `-s -P` imports `simcore` from `<export>/src` (checked by hand, and
`test_a_worker_runs_the_code_under_test` passes in it); a worker-side mutation (W1 below) reached the spawned
workers. HOME was under the scratch area; every probe's tmp dirs were under it too. After each stress and mutation run
I listed `agent_worker`, `ctypes` and `signal.pause` processes: none of mine was left (the one escaped grandchild my
`setsid` probe made on purpose, and one hung worker from the Ctrl-C probe, were killed by pid).

Summary: 0 BLOCKER, 3 SHOULD-FIX, 3 NIT new. Of round 1's seven: 5 fixed, 2 deferred.

## Status of round 1's findings

| Finding | Status | Read from the tree |
|---|---|---|
| CL-S1 | **fixed** (the reported scenario) | Round 1's probe rerun on e5ebdce1: the sealed worker forks with `libc.fork()`, the grandchild closes fds 3..255, keeps stderr and sleeps 30 s, the worker `signal.pause()`s. `close(timeout_s=0.5)` returned `-9` in 0.51 s and the grandchild was gone (it was in the worker's group). Variant: the grandchild `setsid()`s out of the group; `close` raised `WorkerOutlivedItsKill` after 1.19 s, the host thread was free, the escapee lived on (killed by me). Mutant M2 (no kill after the join fails): `test_a_child_the_worker_forked_never_holds_its_close_open` red in 3 s. The new code has its own defects: CL-D1, CL-D2, CL-D3. |
| CL-S2 | **fixed** | Mutant M1 (no `_kill_group` on the timeout path): `test_a_worker_that_outlives_its_close_is_killed_and_reaped` red in under 2 s (`close did not return a status`), no hang. It asserts `== -signal.SIGKILL`. |
| CL-S3 | **fixed** | `check_stdio` now lists `/dev/fd`. Mutant W1 (worker-side: drop listed fds ≥ 256): the `lowest=400` case red (`assert 0 != 0`, the worker sealed). On macOS 26.5 the listing names fds 300, 10239, 10240 and 60000 (dup2'd in a probe) and excludes its own fd (4 listed by `os.listdir`, not returned); 1.1 ms. |
| CL-N1 | **fixed**, with a residual leak (CL-D4) | `test_a_drain_that_cannot_start_ends_the_worker_and_closes_its_end` passes; the worker is `-SIGKILL` and reaped. The stderr pipe's read end is left open by the shipped code and closed by the test. |
| CL-N2 | **deferred** | Not folded, and no fold-table row. Reason: a design question for the pump, with no world-loop caller in part 2. Trigger: part 3, the step that routes `hung` (§11) through `close`. Note for that step: `close` now blocks up to about 3 × `timeout_s` on its worst path (wait, kill, wait, join, kill, join; 1.19 s measured at `timeout_s=0.5` on the escape path) and the timeout path's second `wait` can raise a bare `TimeoutExpired` (CL-D6). |
| CL-N3 | **fixed** | The burst test reads until 11 bytes or EOF. |
| CL-N4 | **deferred** (the remainder; the hanging part is fixed) | `_ended`'s join is bounded (`assert ring.join(timeout_s=TIMEOUT_S)`), and `_closed_within` kills the group when `close` fails. Still open: `_report`'s `recv` timeout and `_ended`'s `wait` timeout leave the worker running, unreaped. Reason: cleanup on an already-red path, no hang. Trigger: a seal test leaving a worker behind in any run, or part 3's rework of these helpers into a fixture. |

## Stress

`tests/test_agents_worker_seal.py` and `tests/test_agents_worker_units.py` (95 tests) under `<export>/.xvenv`:

- `-n 8 -p no:randomly` in a shell at `ulimit -Sn 256` (the gate's), 5 runs: 95 passed each (8.7 to 14.1 s). The
  e5ebdce1 ordering (extra descriptor before the pair, soft limit raised and restored) holds.
- `-n 8` with randomisation and 12 `yes` CPU burners, 8 runs: 95 passed each (7.6 to 12.8 s). No leftover worker,
  forked grandchild or `pause` process afterwards.

## New findings

### CL-D1 — SHOULD-FIX — `src/simcore/host/agent_channel.py::Worker._kill_group`

**Defect.** On macOS, `killpg` on a group whose only member is a zombie fails with `EPERM`, not `ESRCH`. `_kill_group`
catches `ProcessLookupError` alone, so the `PermissionError` escapes `close`. Measured on this Mac (26.5): a child that
exits in its own session, unreaped; `os.killpg(pid, SIGKILL)` raises `PermissionError: [Errno 1]`. On the timeout path
the worker is unreaped by construction, so a worker that exits between `wait(timeout=...)` expiring and the `killpg`
is a zombie when the kill lands.

**Failure scenario.** A worker that takes about `timeout_s` to exit (a slow shutdown under load) races the timeout:
`close` raises `PermissionError` instead of returning a status or `WorkerOutlivedItsKill`. The worker is left
unreaped (a zombie until the `Popen` is collected) and its drain is never joined. Part 3's pump, written against the
documented outcomes, meets an untyped error; the fold's "every wait is bounded, ending in `WorkerOutlivedItsKill`"
does not hold. Linux delivers to a zombie-only group without error, so this shows on the macOS dev box and macOS CI
only.

**Evidence.** Probe: sealed drivers that sleep `timeout_s − 0.15 … timeout_s` s after the host's close, then exit;
`close(timeout_s=0.2)`, 180 runs: `0` ×147, `-9` ×29, **`PermissionError` ×4, each leaving the worker unreaped**.

**Fix.** (a) Catch `PermissionError` with `ProcessLookupError` (both mean nothing signallable is left; a live member
makes `killpg` succeed, checked: a zombie leader with a live `sleep` in its group, `killpg` returned and the group was
empty after). **Verified** with the same probe: 180 runs, `0` ×152, `-9` ×28, no exception, none unreaped. The
handler's comment must say why EPERM is "nothing to kill" here. (b) The structural fix that also answers CL-D2 is in
CL-D2. A test for (a) needs the zombie state reached deterministically (a worker that exits on its own, not reaped,
then `_kill_group`), not the race.

### CL-D2 — SHOULD-FIX — `src/simcore/host/agent_channel.py::Worker.close` (docstring and fold-table claim; the second `_kill_group`)

**Defect.** The docstring and the fold table claim "the group is killed only while it has a member, so its id can't
yet name another process's group". That is false on the stderr path. That path runs after the worker is reaped,
whenever the drain didn't reach EOF within `timeout_s`, and a slow drain is not evidence that anything holds the
pipe: the drain thread needs the GIL to read the last ≤ 64 KiB and the EOF. So the host signals a process-group id
whose only member it has already reaped, and the id is free for reuse. A second consequence: the same slow drain then
fails the second bounded join and `close` raises `WorkerOutlivedItsKill` for a worker that started nothing, discarding
its real exit status. One `timeout_s` bounds three different waits (the worker's graceful exit, the reap after the
kill, the host's own drain), and the third depends on the host's scheduling, not on the worker.

**Failure scenario.** The world loop, CPU-bound, closes a clean worker that wrote 64 KiB to stderr before exiting, with
a short `timeout_s`. The drain hasn't finished; `close` signals the empty group, then raises `WorkerOutlivedItsKill`.
Part 3 logs a `crashed`/escape for a worker that exited 0. Rarer: in a host that spawns many workers with
`start_new_session=True` (so each new worker's pgid is its own pid), the reaped worker's pid is reused within the
window by a new worker, and the `killpg` kills that unrelated NPC. This needs a pid wrap within `timeout_s`: remote on
macOS (99,999 pids), not on a busy Linux host with a small `pid_max`. It is not what the code claims to guarantee.

**Evidence.** Probe: 16 CPU-spinning Python threads in the host, a sealed driver that writes 64 KiB to stderr, then
exits at EOF; `close(timeout_s=0.05)`, 20 runs: 18 returned, **2 raised `WorkerOutlivedItsKill`** with nothing forked.
4 calls to `_kill_group` in all. An instrumented rerun probed each group with `killpg(pid, 0)` before the kill: 3 kills
landed on an **empty group whose worker was already reaped** (status 0, 0, −9). At `timeout_s=0.5` (20 runs) and
`0.01`: no false error. The bound is load-dependent, not absent.

**Fix.** **Unverified.** Keep the group's id reserved until the decision is made: wait for exit without reaping
(`os.waitid(P_PID, pid, WEXITED | WNOWAIT)`, polled or bounded), join the drain and `killpg` while the zombie still
holds the pid and pgid (the EPERM of CL-D1 then means "nothing but the zombie is left"), and only then reap with
`process.wait()`. Give the drain its own bound rather than reusing the graceful-exit `timeout_s`. Whatever is chosen,
correct the docstring and the fold table's sentence.

### CL-D3 — SHOULD-FIX — `src/simcore/host/agent_channel.py::spawn_worker` (`start_new_session=True`) vs `docs/design/agent_channel.md` §2

**Defect.** §2 is the contract's owner for how a worker is started, and it states the `Popen` call field by field
without `start_new_session`. The code now differs from its contract, and nothing records the consequences, which round
1 named as a design choice. In its own session a worker no longer receives the terminal's signals: a Ctrl-C reaches
the host's group only.

**Failure scenario.** A developer or player stops the server with Ctrl-C while an NPC's worker is hung in a model call.
The host dies; a worker that is reading its channel gets EOF and exits, but a hung one is reparented to init/launchd
and lives on, holding its memory (no RLIMIT_AS on macOS, a known gap) and its agent home, until someone kills it by hand.
Before the fold, the SIGINT reached it too. A host crash orphaned a hung worker before and after the fold alike; the
regression is the interactive stop.

**Evidence.** Probe: a host process (its own group) spawns a sealed `signal.pause()` worker through `_spawn` (which
mirrors `spawn_worker`'s `start_new_session=True`), then `os.killpg(host, SIGINT)`, as a terminal does: the host exits
with `KeyboardInterrupt`; one second later the worker is alive (`kill(pid, 0)` succeeds). Killed by me. `grep` for
`start_new_session`, `process group` or `killpg` in `docs/`: only the fold table.

**Fix.** **Unverified.** Add `start_new_session=True` and its reason to §2 (the owner), and record the shutdown
consequence: either a host-side shutdown that kills every worker's group (a `close` sweep on SIGINT/SIGTERM and at
exit), with its trigger in part 3 or the server step, or a known gap if it waits.

### CL-D4 — NIT — `src/simcore/host/agent_channel.py::spawn_worker` (the drain-failure path)

**Defect.** When `StderrRing` can't start, the worker is killed and reaped and `host_end` closed, but
`process.stderr` (the pipe's read end) is never closed. The test closes it on the code's behalf
(`started[0].stderr.close()`).

**Failure scenario.** Each failed spawn on a host at its thread limit leaks one descriptor until the `Popen` is
collected, then emits a `ResourceWarning`, an error under the suite's `-W error`. Removing the test's close: the test
reports `PytestUnraisableExceptionWarning ... unclosed file <_io.FileIO name=14 mode='rb'>`.

**Fix.** `process.stderr.close()` after `process.wait()` in the `except`, and the test asserts
`started[0].stderr.closed` instead of closing it. **Verified:** with both changes the test passes under `-W error`, no
warning; restored after.

### CL-D5 — NIT — `tests/test_agents_worker_seal.py::_closed_within`, `_spawn`

**Defect.** (a) On failure `_closed_within` sends `killpg` but never reaps the `Popen`: under M1 the test failed as it
should, plus an error, `ResourceWarning: subprocess ... is still running`. (b) If `close` raised after reaping (the
escape path, or CL-D1/CL-D2), the group may be empty and the helper's own `os.killpg` raises `ProcessLookupError`,
which replaces the helper's assertion message. (c) `_spawn`'s comment says opening the extra descriptor "before the
pair: a failure leaks none", but if `socket.socketpair()` itself fails, the extra descriptor leaks.

**Failure scenario.** A regression in `close` turns red with a misleading or doubled error (an unreaped-process warning
or a `ProcessLookupError` from the helper rather than "close did not return a status"), which costs a debugging round.
No hang and no false green.

**Fix.** Reap after the kill (`worker.process.wait(timeout=TIMEOUT_S)`), tolerate `ProcessLookupError` in the
helper's own kill, and close `extra` if the pair fails. **Unverified.**

### CL-D6 — NIT — `src/simcore/host/agent_channel.py::Worker.close` (timeout path's second `wait`)

**Defect.** After the group kill, `self.process.wait(timeout=timeout_s)` can raise `subprocess.TimeoutExpired`: a
process in uninterruptible sleep doesn't die on SIGKILL at once. That exception leaves `close` undocumented, with the
drain unjoined. The docstring lists `WorkerOutlivedItsKill` as the only error outcome.

**Failure scenario.** A worker stuck in a kernel wait (a hung filesystem under its home) makes `close` raise
`TimeoutExpired`. Part 3 has to know to catch it and to call `close` again or reap later. Not measured (I can't
produce a D-state process here).

**Fix.** Document it, or map it to `WorkerOutlivedItsKill` with the process left for a later reap. Trigger: part 3's
pump. **Unverified.**

## Read and found sound

- **`open_descriptors`.** The listing's own descriptor is open during `os.listdir` and closed before `_is_open` runs,
  so it is filtered out (measured: fd 4 listed, not returned). An unreadable listing is a `STDIO` refusal (tested). A
  descriptor that another thread opened at the freed number before the check would be counted open: a refusal,
  fail-closed. One opened after the listing would be missed, but the seal runs before the latch and the first frame,
  in the worker's main thread. Linux's `/dev/fd` is `/proc/self/fd`, same behaviour; a container without `/proc` fails
  loudly. No finding.
- **The drain's bounded join** returns `not is_alive()` after `join(timeout)`, so a thread that finished on time
  reports `True`. No finding beyond CL-D2's choice of bound.
- **`_soft_open_files_at_least`** raises and restores the soft limit of the xdist worker process alone. A soft limit
  lowered below an open descriptor closes nothing, and the extra descriptor is closed in `_spawn`'s `finally` before
  the restore anyway. Under `ulimit -Sn 256` and `-n 8` it passed 5 of 5.
- **The CL-N1 kill** uses `process.kill()` (the worker alone, not its group). That is enough at that point: the worker
  hasn't sealed and has started nothing.
