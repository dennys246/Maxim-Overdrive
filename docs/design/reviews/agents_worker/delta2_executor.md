# Delta 2: Executor

Scope: ba3ce6c2..c26a2e24 (`src/simcore/host/agent_worker.py`, `tests/test_agents_worker_units.py`).

## Checks run

- **The claim.** With the old line restored (`if sys.platform != "darwin":`), `mypy --platform linux src/simcore/host/agent_worker.py` gives `agent_worker.py:174: error: Statement is unreachable`, which is CI's error. At c26a2e24, mypy passes with `--platform linux` and with `--platform darwin`, on the module and on `tests/test_agents_worker_units.py`. The fix does what it says.
- **Callers.** The one production caller is `_seal_process`, which passes `around.platform`. `surroundings()` fills that from `sys.platform`, so production behaviour on darwin and Linux is the same as before. The tests' stand-in in `_sealing` takes the new `platform` argument. `scripts/gate_rows_agents.py` only names the symbol. No caller is left that passes no platform: the parameter is a required keyword, so a missing one is a `TypeError`.
- **Both branches, proved by mutation** (in a private copy of src and tests; units run in-process with `pytest -q tests/test_agents_worker_units.py`; baseline 39 passed):
  - `!=` changed to `==`: red (`test_address_space_refused_is_a_known_gap_on_macos_and_a_refusal_elsewhere`)
  - the condition replaced by `True` (always raise): red, darwin half
  - the condition replaced by `False` (never raise): red, linux half
  - reverting to `sys.platform`: red on a darwin host (linux half). On a Linux host the darwin half would go red instead (reasoned, not run). Either way the test now pins the parameter and not the host OS, which the old `monkeypatch` of `sys.platform` could not do once mypy narrowed it.
- The two `platform="linux"` calls in `test_a_hard_limit_already_lower_stays_and_an_infinite_one_takes_the_cap` never reach the except branch (no `refuse`). They are correct and fail where they should.

## Findings

**EX2-1 NIT — `tests/test_agents_worker_units.py::_sealing`, and the path `_seal_process` → `set_limits`.**
The stand-in `lambda args, resource, platform: None` throws `platform` away, so no unit test checks that `_seal_process` passes `around.platform`.
- Mutation `platform="darwin"` in `_seal_process`: all 39 units stay green. On Linux this changes behaviour only on a host whose kernel refuses `RLIMIT_AS`. There, an uncapped worker would run on silently instead of being refused. That is an unusual case, but it is the very one the branch exists to refuse.
- Mutation `platform="linux"`: the units also stay green. The real-spawn tests in `tests/test_agents_worker_seal.py` would catch it on macOS, where `RLIMIT_AS` is refused (reasoned; not run, because the spawned worker imports the worktree's install and not a mutated copy).
- Suggested fix (unverified): in one seal test, have the `limits=` stand-in record `platform` and assert it equals `around.platform`, with `around` built with a platform other than `sys.platform`. This wiring was also untested before this commit, when `sys.platform` was read directly, so it is not a regression.

No BLOCKER or SHOULD-FIX findings.

## Process note

Under pytest, the repo's `pythonpath = ["src"]` puts the export's `src` ahead of `PYTHONPATH`. My first round of mutations therefore ran unmutated code (all green). I redid them in a full copy of src and tests with its own `pyproject.toml`; the results above come from that copy. The shared `mut/` directory also vanished part-way through the review. I had run `rm -rf mut/*` on it twice before moving to `mut/executor/`, so if another reader kept files there, I may have deleted them.
