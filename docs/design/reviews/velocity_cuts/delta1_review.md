# Velocity cuts, delta 1: `f6c23cb..97f0bfd`

One reviewer read the fold commit through all five lenses (Executor, Architecture, Wire integrity, Determinism and
replay, Concurrency and lanes). The reviewer could not write a file; the author saved the report as returned,
condensed only where it repeats the statuses now in `round1_fold.md`.

**Verdict:** no BLOCKER, no SHOULD-FIX, four new NITs. Every claimed guard proof reproduced. Wire SF1 can't be closed
from the tree: the PR's CI 3.12 logs must be read before hand-off.

## Statuses

Set from the tree at 97f0bfd and copied into `round1_fold.md`: fixed for Executor B1, SF1, SF2, NIT-1, NIT-2;
Architecture S1 to S5, N2, N4; Concurrency SF1; Determinism D1; Wire SF2, N2, N3 (the last two through the owner's
ruling or the O188 rewrite). Deferred: Wire SF1 (trigger: the PR's next CI run, read the ubuntu and macOS 3.12 logs
for `branch coverage off`, no diff-cover step and the `(coverage skipped: O188)` suffix; it blocks hand-off) and
Concurrency N2 (trigger: the hand-off note). Rejected: Architecture N1 and N3, Concurrency N3, Determinism D2, Wire N1,
each as moot or no defect once ubuntu 3.12 stays required.

## New findings

**NIT 1: `tests/test_prepush.py::_logging_python` and the whole-gate test.** The fake exits 0 for every call and the
test only checks that `-m diff_cover.diff_cover_tool coverage.xml` appears: dropping ` --fail-under=95` or appending
`|| true` to the diff-cover line both stayed green (24 passed each). Failure: an edit drops the 95% bar or swallows its
failure and the gate still passes. Fix (unverified): assert `--fail-under=95` and `--compare-branch=` in the logged
line, and a case where the fake exits 1 on diff_cover and the gate must exit non-zero; quote `{calls}`.

**NIT 2: `tests/test_workflows.py::_reads_the_python_version`.** Misses `import sys as _s; _s.version_info`,
`getattr(sys, "version_info")`, and feature detection (`try: from itertools import batched / except ImportError`,
`hasattr(module, ...)`), the commonest 3.12-only arm. Failure: a feature-detect fallback's 3.12 arm is never measured
and O188's reopen trigger never fires. Fix (verified as a probe): track `sys`/`platform` aliases, flag
`getattr`/`hasattr` on them and `except ImportError`/`ModuleNotFoundError`; over src/ and scripts/ the probe finds
`scripts/check_lock.py`, `src/simcore/host/environment.py` and `src/simcore/adapters/sem/bridge.py` (its `maxim`
fallback, not version-dependent).

**NIT 3: `scripts/prepush.sh`, the `if [ "$COVERAGE" = off ]` block.** Its comment restates O188's reason. `PYV="$(...)"`
has no failure message: a failing query ends the gate under `set -e` with rc 1 and no `prepush: FAIL` line (fails
closed, cause invisible); an empty one refuses with `on Python : ...` (also closed). Fix (unverified):
`|| die "could not read $PY's version"`, and cut the comment to "(O188)".

**NIT 4: O188's title and point 1; `tests/test_check_lock.py::NUMERICAL_STACK`.** The title says "CI's Python 3.12
jobs" though `drift.yml`'s weekly 3.12 legs measure coverage; say "the pull-request and nightly 3.12 jobs". And
`NUMERICAL_STACK = ("numpy", "scipy")` restates the package half of `simcore.host.intent_log.BIT_ENTRIES`; derive it.

## Checked clean

A third lockfile (copy of `py3.14.txt` as `py3.13.txt`) passes, and goes red without scipy. `remote_gate.py`'s 3.14
default picks its lockfile from the interpreter and the venv stamp includes the Python. `PREPUSH_COVERAGE` is set only
at the Gate step of `test.yml` and `nightly.yml`; each job keeps a measuring 3.14 leg. `lint_standards.py --base
origin/main`: PASS.

## What was run

In an export of 97f0bfd with its own git commit, the worktree's 3.12 venv, `PYTHONDONTWRITEBYTECODE=1`, every plant
restored: the three touched test modules (61 passed); Executor B1 re-plants (`on` to `off` 4 failed, `--cov` dropped 3,
diff-cover arm unreachable 3, 3.12 check removed 1, PASS note removed 1, `--fail-under=95` dropped 0, `|| true` 0);
numpy 2.5.99 in `py3.12.txt` alone 1 failed; AST probes as above; the version check under `env -i` with a fake
interpreter; the records lint in a scratch clone. Not run: the full gate, CI, the mini.
