# Delta 2: Architecture

Scope: c26a2e24 alone (`fix.diff`, ba3ce6c2..c26a2e24).

## Verdict on the lens questions

- **Root cause, not a band-aid.** The defect was that `set_limits` read the OS from a module global, and mypy fixes `sys.platform` at check time, so on one OS the other OS's branch is dead code. Making the OS an input removes that for every OS. It does not route around mypy: there is no `type: ignore`, no `--platform` trick and no `cast`.
- **It matches the module's existing pattern.** `check_environment(..., *, platform: str)` already takes the OS as a parameter. `Surroundings.platform` is read once in `surroundings()` (`sys.platform`), and `_seal_process` now gives both seals the same `around.platform`. The test change also removes a `monkeypatch` of `agent_worker.sys.platform`, so the test now uses the module's real interface.
- **The collaborator is keyword-only.** `platform` comes after `*`, has no default and is required, so a call that leaves it out is a `TypeError`, not a silent `sys.platform`.
- **The comment is true.** "a parameter, as check_environment's: mypy reads no OS into it" is accurate. The docstring of `set_limits` doesn't mention `platform`, but its "where the OS allows it" already covers what the parameter does. No change needed.
- **No other site has the same defect.** I grepped `src/`, `scripts/` and `tests/` for `sys.platform`/`os.name` used in `if`/`assert`/`while`/`startswith`. Every remaining `sys.platform` is passed in as a value (`scripts/godot_check.py::find_godot`, `scripts/golden_run.py`, `scripts/chrome.py::find`'s default, `agent_worker.surroundings`). `agent_channel.spawn_worker` takes `platform: str = os.name` as a parameter. `environment.py` uses `platform.system()`, which mypy doesn't narrow. The only test hit (`test_agents_worker_units.py:367`) compares values and doesn't branch on them.
- **mypy on both OSes, verified.** I ran the gate's own `mypy` config from the export with `--platform linux` and `--platform darwin`: "Success: no issues found in 253 source files" both times.

## Findings

**AR2-1 NIT: `src/simcore/host/agent_worker.py::_seal_process`, nothing tests the new wire from `around.platform` to `set_limits`.**
Failure scenario: a later edit passes a literal (`platform="darwin"`) or the wrong field. On macOS the behaviour doesn't change. On Linux a real seal never reaches the `except ValueError`, because Linux accepts `RLIMIT_AS`. The unit fixture's stub `lambda args, resource, platform: None` ignores the argument. So the mutant goes unseen, and a refused `RLIMIT_AS` on a non-darwin host would be silently downgraded to "no memory cap" instead of `WorkerRefusal.LIMITS`.
Verified: I planted `platform="darwin"` in a scratch copy and ran `tests/test_agents_worker_units.py` with that copy on `PYTHONPATH`. Every unit test passed. The one seal-file failure (`test_a_worker_runs_the_code_under_test`) came from my `PYTHONPATH` setup, not the mutant, and failed the same way without the mutant. The subprocess seal tests import the venv's install, so they can't catch the mutant either, and by the reasoning above they wouldn't on either OS.
Proposed fix (unverified): in a `_sealing`-based test, pass a recording `limits` stub that asserts it received `platform == around.platform`, using a `Surroundings` whose platform isn't the host's (for example `"linux"` on macOS, with an env that `check_environment` accepts for it). Then plant the literal and watch the test go red.

## Out of scope, noted only

`mypy --platform win32` reports 22 errors in 6 files: `adapters/loaders.py`, `host/agent_channel.py`, `host/agent_worker.py` and three test files (`SIGKILL`, `mkfifo` and similar POSIX-only names). No workflow runs mypy on Windows: `golden.yml`'s `windows-2025` job runs only the golden test. So this is not a CI failure today. It becomes one only if the gate is ever run on Windows. That is not a finding against this commit.
