# Delta 1: Executor

Branch `phase1/agents-worker` at e5ebdce1 (fold 20e3d020 and the gate fix), read in `<export>`, a `git archive` copy
without `spikes/`. Scope: the fold's diff (a970b28e..e5ebdce1) and my round 1 findings.

## How I ran it

As in round 1, a spawned worker runs `-s -P` with no `PYTHONPATH`, so it imports `simcore` from whatever the
interpreter has installed. I built a private venv `<export>/.xvenv` on the same base Python 3.14.6, with one `.pth`
listing `<export>/src`, `<export>` and `<venv>`'s site-packages (its editable `.pth` is not processed). From outside
the tree, `python -s -P -c "import simcore"` resolves to `<export>/src/simcore`. `HOME` was inside `<export>`, and
`PYTHONDONTWRITEBYTECODE=1` was set for every mutation; each was restored with `git checkout .`.

The canary works both ways. `test_a_worker_runs_the_code_under_test` passes under `.xvenv`. Under the brief's old
recipe (`PYTHONPATH=src:. <venv>/bin/python -m pytest`) it fails with "this venv's simcore is another checkout's". The
WI-S2 guard is real, and it is the reason the mutation results below can be trusted.

| Run | Result |
|---|---|
| `pytest tests/test_agents_worker_*.py` | 130 passed, 15.6 s |
| plus `test_determinism.py`, `test_lint_gates.py`, `test_tooling_config.py`, `test_isolation.py`, `test_input_allowlist.py` | 496 passed, 3 failed. All three are the round 1 failures on `spikes/` paths the export leaves out (`spikes/specgen1b/scorer.py`, the spikes tests directories), so they are not the branch's |
| the fd-400 test under `ulimit -Sn 256` (the gate's soft limit) | passes. With `_soft_open_files_at_least` replaced by a null context it fails at `[400]`, so e5ebdce1's fix is load-bearing |

## Status of my round 1 findings

| Id | Status | Read from the tree |
|---|---|---|
| EX-S1 | **fixed** | `check_stdio` scans `open_descriptors()` (`os.listdir("/dev/fd")`, filtered by `_is_open`) instead of `range(3, open_files)`. Test `[400]` is red when the scan goes back to `range(3, 256)` and red under `fd < 300`; the `[3]` case stays green under both. `open_descriptors` returning `[]` on `OSError` fails `test_descriptors_that_cannot_be_listed_are_a_refusal`. Verified on macOS only. Linux (`/proc/self/fd`) is covered by CI's ubuntu jobs, not by me |
| EX-S2 | **fixed** | Worker side: the mutation `for fd in (0, 1)` → `(1,)`, which was green in round 1, now fails `test_a_worker_whose_stdin_is_a_pipe_refuses_to_start`. Host side: deleting `stdin=subprocess.DEVNULL` from `spawn_worker` fails `test_the_host_gives_a_worker_dev_null_for_stdin_and_stdout` (the spy reads the `Popen` keywords) |
| EX-S3 | **fixed** | The test now asserts `== -signal.SIGKILL` and runs `close` on a thread bounded by `TIMEOUT_S`. Replacing the kill with `terminate()`: red in 1.2 s (status −15). Deleting the kill (an unbounded `wait()`): red at 60 s, not hung, and the test's own `killpg` left no process behind (`ps` checked) |
| EX-N1 | **deferred** (by me) | Not folded. The parametrized test still spawns twice for two plants, and the module docstring (lines 4–6) still says the missing-`HOME` plant reaches "the account's real home". The inline comment at line 170 now says it is the allowlist's refusal. The `~` branch of `check_home` is still unreachable in a spawned worker, because `HOME` must equal the home now. Reason: there is no defect today, only a docstring that overcounts. Trigger: part 3, or any change that lets `HOME` differ from the agent home (the `~` check then becomes live and needs a spawned test), or the next edit to this test |
| EX-N2 | **fixed** | `parse_args` has its own `fd < 3` check with its own message. The units case `["--fd", "2", "--limits", "64,1048576,268435456"]` goes red when the check is removed (`argv8`). Its limits are inside the format, so the case reaches the descriptor rule and not `WorkerLimits` |
| EX-N3 | **deferred** (by me) | `OneAgent` still has no caller, and the worker builds no agent before part 3. Reason: there is nothing to build yet. Trigger: part 3 builds its agent through `OneAgent` in the spawned worker and points the test at it |
| EX-N4 | **deferred** (by me) | `test_the_worker_module_is_importable_without_maxim_or_a_latch` keeps its name, and the leak fixture still cascades. Reason: cosmetic, and the first error names the leaking test. Trigger: the next edit to `tests/test_agents_worker_units.py` or `tests/conftest.py::_real_maxim_stays_off_the_test_process` |

## The fold's guards, mutated

Each row is a mutation of a mechanism the fold added. I checked whether a test turns red.

| Mutation | Result |
|---|---|
| `_kill_group` uses `os.kill(pid)`, not `os.killpg` | RED: `test_a_child_the_worker_forked_never_holds_its_close_open` (close raises, the thread finds no result) |
| no group kill when stderr outlives the worker | RED, same test |
| `start_new_session=True` removed from `spawn_worker` | RED: the spy test |
| `except ProcessLookupError` in `_kill_group` disabled | RED: `test_a_group_already_gone_is_no_failure` |
| the drain-failure path skips `kill()`/`wait()` | RED: `test_a_drain_that_cannot_start_ends_the_worker_and_closes_its_end` |
| `parse_args` builds limits without validating them (`object.__new__`) | RED: `test_limits_outside_the_worker_files_format_are_refused_before_any_seal[3,1,1]` |
| the fixed-values check disabled | RED: `test_a_fixed_variable_at_another_value_is_refused` |
| the `is_absolute()` check dropped from `check_home` | RED at `[tmp]`. `[""]` stays green, because `""` resolves to the home, not `home/tmp`, so the resolve comparison refuses it anyway. Only `tmp` and `./tmp` reach the absolute check |
| `PYTHONHASHSEED` lower bound 0 / upper bound dropped | RED (spawned `[<lambda>1]`) / RED (units, `4294967296`) |
| `hash_seed` type and range check disabled | RED: `[True]` |
| streams use `PCG64` instead of `Philox` | RED: `test_one_npcs_first_draws_are_pinned` |

I also ran a real probe of the path the fold's docstring describes: the worker forks a child that calls `setsid()`
and holds the worker's stderr. `close(timeout_s=0.5)` raised `WorkerOutlivedItsKill` after 1.25 s. The worker was
reaped with status 0, and the child sat in its own group, so nothing hung. The probe does not touch the tree. That
same run is the evidence for EX-D1.

## New findings

### EX-D1 (SHOULD-FIX): `close` can kill a group with no members, which contradicts its docstring

- **Where:** `src/simcore/host/agent_channel.py::Worker.close` and `Worker._kill_group`.
- **The claim:** the docstring says: "The group is killed only while it has a member, so its id can't yet name another
  process's group (POSIX reserves it while one lives)."
- **The defect:** both group kills can run after `self.process.wait` has already reaped the worker, which is the
  group's leader.
  - The first case is the stderr path after a normal exit.
  - The second is the second kill on the hung path, after the first kill and the reap.
  - If whatever holds stderr open has left the group (`setsid`, which is exactly the `WorkerOutlivedItsKill` case),
    the group has no members at the moment of `killpg`. POSIX then no longer reserves the id. The code never checks
    for a member; the claim only holds when the holder stayed in the group.
- **Evidence:** in the `setsid` probe above, the worker (pid and pgid N) was reaped with status 0, and the escaped child
  had pgid ≠ N. The `killpg(N)` that followed could only have reached an empty group: it hit `ProcessLookupError`,
  which `_kill_group` swallows. In that run it was harmless, because the id had not been reused.
- **Failure scenario:** a worker escapes its group (by defeating the latch with `ctypes`, as the fold's own fork test
  does) and keeps stderr open. During the `timeout_s` window between the reap and `killpg(N)`, the pid N is recycled
  by a new group leader. The host itself makes those: every worker is spawned with `start_new_session=True`. The host
  then SIGKILLs an unrelated NPC's worker, or any other session leader that got N. Reuse inside one window needs the
  pid space to wrap, so this is rare. But the docstring states the opposite as a guarantee, and that guarantee is the
  stated reason the kill is safe.
- **Fix (unverified):** kill the group before reaping the leader. Wait for exit without reaping, then `killpg`, then
  reap:
  - poll `os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)` until it reports an exit or the timeout ends;
  - while the leader is an unreaped zombie, its id cannot be reused.

  Alternatively, if the owner accepts the race, correct the docstring and record it as a known gap with the window's
  length. Leaving the claim as written is the one option that is wrong.

### EX-D2 (NIT): `_closed_within`'s clean-up can replace the failure it reports

- **Where:** `tests/test_agents_worker_seal.py::_closed_within`.
- **The defect:** when `close` raised and the group is already empty (an escaped holder, as in EX-D1), the clean-up
  `os.killpg(worker.process.pid, SIGKILL)` raises `ProcessLookupError`. That error comes before the
  `assert result, "close did not return a status..."` line, so the test still goes red, but with an unexplained
  `ProcessLookupError`. The exception `close` raised appears only as a separate teardown error,
  `PytestUnhandledThreadExceptionWarning`; I saw that duplicate in the `os.kill` mutation.
- **Failure scenario:** a future regression makes `close` raise `WorkerOutlivedItsKill` in the hung-worker test. The
  report names a `killpg` lookup failure in test code, not the regression.
- **Fix (unverified):** wrap the clean-up kill in `contextlib.suppress(ProcessLookupError)`, and have the thread record
  the exception `close` raised so the assertion message carries it.

## Summary

- The three SHOULD-FIXes and EX-N2 are fixed: each fold's test goes red when the mechanism it guards is removed, and
  this was checked with spawned workers that run the export's code (confirmed by the canary).
- I deferred EX-N1, EX-N3 and EX-N4, with triggers.
- Every new guard in the fold fails when its mechanism is deleted.
- New findings: one SHOULD-FIX (EX-D1: the docstring's "only while it has a member" guarantee for the group kill is
  false in the escape case, where a recycled pid could get an unrelated group killed) and one NIT. No BLOCKER.
