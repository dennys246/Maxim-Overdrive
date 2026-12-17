# Round 1, Concurrency and lanes: phase1/velocity-suite (c74e5aa..087ef4f)

Reader: Concurrency and lanes. Read-only; mutations and runs happened only in my own export
(`<scratchpad>/rev-concurrency/tree`, `git archive HEAD` with a throwaway git init so the git-reading tests work).

## What I ran

- The whole default-tier suite plus the Godot modules, in the export, with the branch's distribution:
  `PYTHONDONTWRITEBYTECODE=1 MAXIM_OVERDRIVE_GODOT=1 .venv/bin/python -m pytest -q -p no:cacheprovider -n 4
  --dist loadgroup --durations=15`. Result: **6905 passed, 13 skipped, 8 xfailed in 497.75 s**, exit 0. The 8-core
  machine was shared and heavily loaded throughout (load average 98 one-minute, then about 40-47 when the run ended),
  so this was a stress run for timing-sensitive tests, not a clean timing.
  Not covered by my run: `--cov` (no combined-coverage check) and `MAXIM_OVERDRIVE_ALL_TIERS` (the brief forbids it).
- After the run, `git status --short --ignored` in the export: the only new paths were `.hypothesis/` and
  `__pycache__/` directories (from subprocesses spawned with explicit environments that don't carry
  `PYTHONDONTWRITEBYTECODE`). No test wrote any other file inside the tree, so no two workers shared a writable path
  inside the worktree in this run.

## Findings

### SHOULD-FIX 1: `scripts/remote_gate.py::GATE_SCRIPT` + `scripts/prepush.sh` (the pytest line): concurrent gates on the mini each take every core, and nothing on the remote can cap them

The remote lock (`gatelock`, `mkdir` atomic) is per branch (`${name}.lock` in each session's own clone). It never
serialized gates of different sessions, and it didn't need to while each gate's pytest used one core. Now `-n auto`
spawns one worker per core (12 on the mini) in every gate. Two or three sessions gating at once (the memory notes say
suites and gates go to the mini by default) put 24 to 36 busy workers on 12 cores, plus Godot and the import-linter
subprocesses. xdist would honour `PYTEST_XDIST_AUTO_NUM_WORKERS` to cap `-n auto` (checked in the installed
`xdist/plugin.py::_auto_num_workers_envvar`), but `GATE_SCRIPT` runs the gate under `env -i PATH HOME LANG GODOT`, so a
session can't pass a cap through, and `prepush.sh` hard-codes `-n auto`.

Failure scenario: three sessions gate on the mini together. Each gate is slower than serial-per-core would suggest,
and the wall-clock limits in the suite get tighter in relative terms: `tests/test_godot_gate_fixtures.py`
`HANG_TIMEOUT_S = 5.0` is the whole budget for Godot to start, parse and refuse in
`test_the_golden_scene_refuses_a_headless_run_instead_of_hanging`, and to start and print its error before the kill in
`test_a_runtime_error_before_quit_hangs_and_the_timeout_ends_it` (that assertion also needs the "Out of bounds" line
inside the 5 s). The same applies to `tests/test_godot_net.py` `CLOSE_WAIT_S = 5.0` and `tests/test_host.py`
`WAIT_S = 10.0`. A miss turns a branch red with nothing wrong in it.

How bad: this is a capacity and flake risk, not a correctness bug. My stress run on an 8-core machine at load 40 to 98
passed all of those tests, so the margin is wider than I feared. But the 150 s "whole gate" figure the plan now
quotes (`docs/plans/dev_velocity.md` §1) holds only for an idle mini, and the commit message doesn't say whether the
mini was idle while it was measured. Fix (unverified): let `GATE_SCRIPT` pass `PYTEST_XDIST_AUTO_NUM_WORKERS` through
`env -i` when the caller sets it, or have `remote_gate.py` take a `--workers` option, and say in the plan that the
150 s figure is for an idle mini. A machine-wide lock on the mini would be the stronger fix and is a design choice for
the owner.

### SHOULD-FIX 2: `tests/test_isolation.py::test_nothing_writes_outside_its_worktree_or_binds_a_fixed_port`: the plan's "already isolated" premise doesn't cover what xdist adds, and nothing guards it

`docs/plans/dev_velocity.md` V1 says the tests "are already isolated for concurrent sessions (`tmp_path`, port 0,
`tests/test_isolation.py`), which is what makes this cheap". The scan guards against *cross-session* sharing: shared
temp dirs, home, fixed ports, inherited `GIT_DIR`. By design it allows writes inside the worktree (`ROOT / ...`).
Under xdist the new hazard is two workers *in the same worktree* writing one fixed in-tree path (`ROOT / "build" /
...`, which is `scripts/godot_check.py::main`'s default `work_parent`; `ROOT / ".remote_gate"`, the default `--work`;
a generated doc a test regenerates in place). Today no test does this: my run left only `.hypothesis/` and
`__pycache__/`. But nothing stops the next test from doing it. It would race only sometimes, depending on scheduling,
and the seeded shuffle the author ran wouldn't catch it reliably either.

Failure scenario: a later branch adds a test that calls `gc.main([...])` without `work_parent=tmp_path`, or calls a
script with its in-tree default output. Under serial pytest it passes every time. Under `-n auto` two such tests
sometimes overlap on `build/`, and one fails or removes the other's work directory (`godot_check.main` deletes its work
directory when it finishes, which `test_the_clean_client_passes_the_whole_gate` asserts).

Fix (unverified): either make the claim true with a check (a session-finish hook, or a gate step, that compares
`git status --porcelain --ignored` before and after pytest and fails on any new path other than `.hypothesis/`,
`__pycache__/` and the `.coverage*` data), or record the gap as a backlog row the plan cites instead of "already
isolated". The second is cheap. The first is the actual guard.

### NIT 3: `scripts/remote_gate.py::gate_branch` / `Remote.keep`: a refused second run of the same branch overwrites the log while the first gate is still running

`keep` writes `cfg.work / f"{name}.log"` for every ssh return, refusals included. If a session starts a second
`remote_gate.py` for a branch whose gate is still running, the remote lock refuses it straight away ("a gate for ... is
still running"), and that refusal replaces the running gate's earlier log, or creates a log holding only the refusal.
The first gate's own write at its end puts the real log back, so this window only misleads someone reading the log
mid-run. It sits next to an existing race that this diff didn't make and that is outside its scope: `copy()` replaces
the remote `<name>.bundle` *before* `GATE_SCRIPT` takes the lock, so the refused run's scp can land while the first
run is still at its `git fetch` of the bundle. Fix (unverified): write the log only when the remote got past the lock,
or name it per run. Low priority.

### NIT 4: `tests/test_tooling_config.py::test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker`: "Godot-gated" means only "its `pytestmark` names `MAXIM_OVERDRIVE_GODOT`"

A module that runs real Godot but gates it some other way (a fixture-level `pytest.skip`, a mark on each function, a
`pytestmark` that isn't a list literal, which `_module_marks` reads as `[]`) slips past the check and runs ungrouped.
That costs speed, not correctness: every Godot run already gets its own `tmp_path` home through `godot_env`, so an
ungrouped module doesn't collide, it just imports the client once per worker. The check also covers only `tests/`,
not the spike test roots in `testpaths` (none runs Godot today; `tests/test_golden_run.py` uses a stand-in Godot).
Acceptable as is. Mentioned so the guard's scope is on record.

## Checked, nothing found

- **Godot runs**: every real Godot call in tests goes through `godot_check.run_godot` with `godot_env(home)` under
  `tmp_path` or `tmp_path_factory` (`imported` session fixture, `project` module fixture in `test_godot_net.py`).
  Copies are made with `copy_project` into per-worker temp dirs, and the import cache `.godot/` is never shared. The
  `xdist_group("godot")` is a speed choice. Correctness doesn't depend on it, and the code comments say so. The
  group's two modules each import the client once on their shared worker, as they did serially.
- **Session/module fixtures**: `materials` and `limits` (conftest, session) are loaded per worker and only read;
  `test_input_allowlist.py` and `test_lint_inputs_corpus.py` module fixtures only read the tree. Nothing relies on one
  session-wide instance across workers.
- **Ports**: test servers bind port 0 (`asyncio.start_server(capture, BIND, 0)`, `start(HostConfig(...))`); the scan
  enforces it.
- **Caches**: the gate keeps `-p no:cacheprovider`, so workers never share `.pytest_cache`. The inner-loop `--lf` uses
  it, but only locally and on one module. Hypothesis's `DirectoryBasedExampleDatabase` keeps one directory per test,
  and xdist runs each test on one worker, so workers don't write the same keys. The `derandomize=True` tests use no
  database.
- **Coverage data**: `rm -f .coverage .coverage.* coverage.xml` before the run clears data a killed earlier run left
  behind, so nothing stale gets combined. No test or script reads `.coverage`/`coverage.xml` (grep), and none reads
  `PYTEST_XDIST_WORKER`/`worker_id`. Subprocess coverage isn't enabled (no `COVERAGE_PROCESS_START`, pytest-cov
  7.1.0), so nested Pythons write no data files. That was already true before the branch. I did not run `--cov`
  under xdist myself. The combine-and-floor claim rests on the author's mini run.
- **git calls**: tests run git only through `tests/_gitutil.py::git` in their own tmp repositories, with `GIT_*`
  dropped. Nothing touches the worktree's git state, so concurrent workers can't contend on `.git/index.lock`.
- **Subprocess spawns**: the branch adds none. `ALLOWED_SPAWNS` is unchanged. `test_prepush.py::_gate` runs the copied
  gate with a missing Python, so it stops before pytest and can't start xdist inside a worker.
- **Remote gate stream**: dropping `| tail -n 40` keeps the ssh output in memory (`Remote.lines`). A gate log is a few
  hundred KB, so that's fine. `exit "$?"` after `set +e` returns the gate's own status now that there's no pipe
  (`PIPESTATUS` was right to go). The lock's `trap ... EXIT` still clears it on every exit path.
- **Lockfiles**: `pytest-xdist==3.9.0` and `execnet==2.1.2` are present in `constraints/py3.12.txt` (diff read). The
  installed venv matches.

## Summary

0 BLOCKER, 2 SHOULD-FIX, 2 NIT.

- SHOULD-FIX 1 `scripts/remote_gate.py::GATE_SCRIPT`: concurrent mini gates each take every core under `-n auto`;
  `env -i` drops `PYTEST_XDIST_AUTO_NUM_WORKERS`, so they can't be capped. Flake risk for the 5 s and 10 s timing
  tests, and the 150 s figure holds only on an idle mini.
- SHOULD-FIX 2 `tests/test_isolation.py`: the scan doesn't cover two workers writing one fixed path inside the
  worktree, the hazard xdist adds. None today (measured), but unguarded, and the plan says "already isolated".
- NIT 3 `scripts/remote_gate.py::Remote.keep`: a refused second run overwrites the running gate's log (beside an
  older bundle race that this diff didn't make).
- NIT 4 `tests/test_tooling_config.py`: the group guard only sees modules whose `pytestmark` list names the Godot
  switch. It costs speed only.
