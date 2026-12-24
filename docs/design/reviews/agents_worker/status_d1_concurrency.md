# Delta 1 status pass: Concurrency and lanes

| Finding | Status | Read from the tree |
|---|---|---|
| CL-D1 | **fixed** | `Worker._kill_group` catches `(ProcessLookupError, PermissionError)`, and its docstring says why. The unit test is parametrized over both errors. A stdlib probe (python3.12 -I) confirms that `killpg` on a zombie-only group still raises EPERM on this Mac. |
| CL-D2 | **open** (half fixed) | Fixed half: `close` now runs join, kill, join, wait, so every kill lands before the reap, and a unit test pins that order. Open half: when the host is loaded, a slow drain still kills the group and then raises `WorkerOutlivedItsKill` for a clean worker, because the drain has no bound of its own. The docstring cites "§11 says", but §11 (`agent_channel.md`:154–163) says nothing about the drain. "Its status is the kill's" is false when the worker had already exited 0. No ruling or deferral is recorded. |
| CL-D3 | **deferred** | §2 now carries `start_new_session=True` and its reason. Trigger: part 8, the production caller, ends every worker's group at host shutdown. Recorded at `docs/plans/checklists.md`:641–646, and `roadmap.md`:145 schedules part 8. |
| CL-D4 | **fixed** (2e64fe9f) | `with process: process.kill()`. `Popen.__exit__` closes stderr, then reaps. The test asserts `stderr.closed`. A stdlib probe under `-W error` printed `True -9` with no warning. |
| CL-D5 | **fixed** | `_closed_within` now reaps after its kill, suppresses ESRCH and EPERM, and reports what `close` raised. `_spawn` closes `extra` if `socketpair` fails. |
| CL-D6 | **fixed** (documented) | The `close` docstring names `subprocess.TimeoutExpired`, which was one of the two offered fixes. Handling it is part 8's job (checklists.md:646). |

No tests were run: there is no venv in the export, and other checkouts were off-limits. These statuses come from reading the code plus the two probes.

## New, for the coordinator

- `agent_channel.py::Worker.close`: the worst case is now 4 × `timeout_s` (join, join, wait, wait), but CL-N2's deferral note says 3 ×. If part 3's pump budgets from that note, it comes up one `timeout_s` short.
- `tests/test_agents_worker_seal.py::_closed_within`: `run` catches only three exception types. Any other exception from `close` leaves `result` empty, and the test fails as "it would freeze the host", which reports a hang that didn't happen.
