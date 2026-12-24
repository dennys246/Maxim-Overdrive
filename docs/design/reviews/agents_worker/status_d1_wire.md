# Delta 1 status pass: Wire integrity

| Finding | Status | Read from the tree |
|---|---|---|
| WI-D1 | **fixed** | `agent_channel.md` §2 (diff hunk, tree line 26-28): the call now carries `start_new_session=True`, and "reaps with `wait()`" is now "reaps within bounds, killing its process group if it hangs or its stderr outlives it". §11 is untouched. That matches my proposed fix, which left the exception to WI-D2. |
| WI-D2 | **deferred** | `docs/plans/checklists.md:640-646` records it: part 8, the production caller, "handles `WorkerOutlivedItsKill` (WI-D2)". The class carries a comment naming part 8 (`agent_channel.py::WorkerOutlivedItsKill`). Reason: part 8 maps exits to `agent_failed` (O19). Trigger: part 8's first caller of `close`. |
| WI-D3 | **fixed** | `Worker.close` now joins, kills the group and joins again, all before `process.wait`, and the timeout branch kills before its second wait. No `killpg` runs after the reap. `tests/test_agents_worker_units.py::test_close_kills_the_group_before_it_reaps_and_raises_if_stderr_outlives_the_kill` pins `["join","kill","join","wait"]`. I read the test; I did not run it. |
| WI-D4 | **fixed** | `clock.py` line 7 cites `agents-clock-is-the-hosts` ("only the host's agent channel may import it"). A grep for `agents-step-path-has-no-clock` outside `reviews/` finds nothing. |
| WI-D5 | **open** | Two of its three texts are fixed: `worker.yaml` is now in the future tense ("which its check will hold"), and `REAL_HOME`'s comment covers the not-its-place and leading-out cases. `ENVIRONMENT`'s comment is still short one cause. It added "one not at its fixed value" but not a `PYTHONHASHSEED` outside `[1, HASH_SEED_MODULUS]`, which `agent_worker.py::check_environment` (lines 101-103) refuses as `ENVIRONMENT`. That was exactly the failure scenario. The README's "overstated texts point at the checklist item" doesn't match the tree either: neither comment cites the checklist. |

## New, for the coordinator

- `src/simcore/host/agent_channel.py::Worker._kill_group`: it catches `PermissionError` as "no live member", but on Linux `EPERM` from `killpg` means a live member that this uid may not signal (for example something the worker exec'd setuid). That kill fails silently. `close` then waits on stderr, raises `WorkerOutlivedItsKill` or returns, and the surviving process is never reported as a failed kill. The test parametrizes `PermissionError` only for the macOS zombie case.
- `docs/design/agent_channel.md` §2: the new sentence says the host kills the group "if it hangs or its stderr outlives it". It doesn't say that `close` can then raise instead of returning a status. That is left to WI-D2's part-8 item, so it is noted, not a new finding, unless the coordinator wants §2 to carry it.
