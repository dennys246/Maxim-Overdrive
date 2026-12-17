# Round 1, Executor lens: phase1/velocity-suite (c74e5aa..087ef4f)

Reader: Executor. Method: read the three commits and their diff; exported HEAD with `git archive` to
`<scratchpad>/rev-executor/tree` and ran the touched modules there under xdist (`-n 4 --dist loadgroup --cov`)
with the worktree venv; planted defects in the export only (`PYTHONDONTWRITEBYTECODE=1`), restoring each.

Three failures in the export (`test_the_gate_runs_every_tests_directory_in_the_tree`,
`test_ruff_lints_every_tracked_python_file`, `test_no_nested_ruff_config_can_override_the_root_one`) come from the
export not being a git repository (`git ls-files` exits 128). They are not findings.

## Findings

### SHOULD-FIX 1: `tests/test_tooling_config.py::_module_marks` misses Godot-gated modules not written as a list
The guard finds "Godot-gated" modules only when `pytestmark` is a plain `Assign` of an `ast.List` whose elements
are `ast.Call`s. A module written as `pytestmark = pytest.mark.skipif(not os.environ.get("MAXIM_OVERDRIVE_GODOT"), ...)`
(single mark, a common pytest form), an annotated `pytestmark: list[...] = [...]`, or a list holding a named mark
(`_GODOT = pytest.mark.skipif(...)`; `pytestmark = [_GODOT]`) is never classed as gated, so it may omit
`xdist_group("godot")` and the guard stays green. The branch's claim "holds each Godot-gated module to the group"
holds only for the two modules named in the `>=` assertion.
Failure scenario: a third Godot module lands with a one-mark `pytestmark`; xdist spreads it over every worker and
each imports the client in its own fixture, the cost V1 set out to remove, with the guard green.
Verified: planted `tests/test_planted_godot.py` with `pytestmark = pytest.mark.skipif(not os.environ.get("MAXIM_OVERDRIVE_GODOT"), reason="runs Godot")`
and no group: `-k every_core` passed (2 passed). (Moving the existing `test_godot_net.py` to a named mark does go
red, but only because of the hard-coded superset assertion.)
Proposed fix (unverified): accept `Assign`/`AnnAssign`, a single `Call` as well as a list/tuple, and resolve a
`Name` element to its module-level assignment; or classify gated modules by the env-var string appearing anywhere in
a module-level `skipif` reachable from `pytestmark`.

### SHOULD-FIX 2: `CLAUDE.md` (Commands note) recommends pytest-testmon, which the gate's lock check refuses
"pytest-testmon may speed the inner loop locally, but never the gate" reads as "install it in your venv, just don't
rely on it in the gate". But `scripts/check_lock.py` (docstring and `differences`, lines 45-59) fails on "an
installed package the lock doesn't name", precisely because a stray package would still load as a pytest plugin.
Failure scenario: a session installs testmon into its worktree `.venv` per the note; its next `scripts/prepush.sh`
dies at step 1 with `pytest-testmon is installed but not in the lock` (and testmon's plugin would load into the gate's
pytest run if the check were skipped). Not run; read from `check_lock.py`.
Proposed fix (unverified): say where it may live (a separate venv, never the one the gate uses), or drop the line.

### NIT 3: `CLAUDE.md` inner-loop comment misdescribes `--lf`
`-x --lf` is annotated "last failures first". `--lf` runs only the last failures (all tests if none failed);
"failures first, then the rest" is `--ff`. A reader expecting the rest of the module to run after the previous
failures pass will get only those failures. Fix: reword ("only the last failures, or all if none") or use `--ff`.

### NIT 4: `scripts/remote_gate.py::Remote.keep` keeping stderr in the log is untested
Verified: changing `keep` to write `self.lines` only (dropping `self.errors`) leaves all 50 tests in
`tests/test_remote_gate.py` green (`-n 4`, 50 passed). Stderr after the HEAD line carries the "no lockfile" and pip
install failure tails (exit 2/4), whose `GateRefused` now names the log; the log could silently lose them. Diff
coverage can't see this (same line). Fix (unverified): in an existing venv-build or no-lockfile failure test,
assert the stderr text appears in `<WT>.log`.

### NIT 5: `scripts/remote_gate.py::gate_branch` keeps no log when `ssh()` refuses, leaving a stale one
`ssh()` raises `GateRefused` itself when the remote exits nonzero before printing `remote-gate: HEAD` (gate lock busy,
worktree on another branch, fetch failure), so `keep` never runs and a previous run's `<branch>.log` (possibly a
PASS) stays in `--work`. The refusal doesn't name the log, so the risk is a reader opening the documented
`.remote_gate/<branch>.log` and taking an old result for the new one. Read from code, not run. Fix (unverified):
remove the branch's log before the ssh call, or write the refusal into it.

### NIT 6: commit 7b9e2d9 / prepush comment overstate "one worker imports the client once"
`test_godot_gate_fixtures.py::imported` is session-scoped and `test_godot_net.py::project` is module-scoped and
separate, so the group's worker imports the client twice (once per module). Grouping still removes the
per-worker repetition; the wording is just inexact.

### NIT 7: the flags assertion in the same guard is a bare substring
`assert "-n auto --dist loadgroup" in gate` passes if the string survives only in a comment. Verified: replacing the
pytest line's flags with `--durations=30` alone and appending `# was: -n auto --dist loadgroup` left
`test_the_gate_runs_the_tests_on_every_core_with_each_godot_module_on_one_worker` green. Low likelihood; fix
(unverified): match it on the pytest command's continuation line, and check `--durations` too.

## Checked, nothing found
- Remote gate mechanism: `tail -n 40` / `PIPESTATUS` removed; `set +e` then `exit "$?"` keeps the gate's exit code.
  The log passes the same mask (`shown`); planting an unmasked write turns
  `test_the_whole_log_is_kept_masked_and_a_failure_names_it` red (verified). Removing the `{log}` suffix from the
  re-raised `GateRefused` turns it red (verified). The failure line carries `path.name`, no absolute path.
  `test_a_passing_gate_keeps_its_log_too` covers the pass path. `.remote_gate/` is gitignored.
- Coverage of the changed `remote_gate.py` lines under `-n 4 --cov`: the file is 100% covered (skipped as complete
  in term-missing) by `tests/test_remote_gate.py` alone.
- xdist + coverage: pytest-cov 7.1's collocated workers `save()` their data with a suffix and the controller combines
  (`pytest_cov/engine.py`), so `fail_under = 100` and `coverage.xml` read the whole suite. `.coverage.<host>.<pid>.*`
  is not gitignored (only `.coverage`), which could dirty the tree if a run died during combine; I killed an
  `-n 2 --cov` run mid-way and it left no data files (workers write only at finish), so no finding.
- Lock move: only `execnet==2.1.2` and `pytest-xdist==3.9.0` added to both lockfiles (diffed the pin lines against
  c74e5aa); `scripts/check_lock.py` PASS in the worktree venv. `prepush.sh`'s import probe names `xdist`.
- `xdist_group` marker exists under `--strict-markers` (registered by xdist; the runs passed).
- Not reproducible here: the author's mini timings (546 s / 121 s / 150 s) and the full-suite xdist and shuffled
  runs. Method question only: "serial 546 s" and "parallel 121 s" are one sample each on a shared machine.

## Summary
0 BLOCKER, 2 SHOULD-FIX, 5 NIT.
- SHOULD-FIX 1 `tests/test_tooling_config.py::_module_marks`: single-mark/annotated/named `pytestmark` Godot modules escape the group guard (planted, green).
- SHOULD-FIX 2 `CLAUDE.md` Commands: testmon note leads to a gate refused by `check_lock.py`.
- NIT 3 `CLAUDE.md`: `--lf` is "only last failures", not "first".
- NIT 4 `scripts/remote_gate.py::Remote.keep`: stderr in the log untested (dropping it stays green).
- NIT 5 `scripts/remote_gate.py::gate_branch`: no log on an `ssh()` refusal; stale log remains.
- NIT 6 commit 7b9e2d9 / `prepush.sh` comment: the client is imported twice on the godot worker, not once.
- NIT 7 `tests/test_tooling_config.py`: flags assertion satisfied by a comment (planted, green).
