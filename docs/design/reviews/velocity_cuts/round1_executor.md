# Executor lens: `origin/main..f6c23cb` (phase1/velocity-cuts, O188)

The report as the reviewer returned it (the harness refused the reviewer a file write); saved by the author unedited
apart from this line and the table's layout.

Setup: exports under `<scratchpad>/rev-executor/` (`tree/` is f6c23cb; `m1/`, `m2/` one planted defect each; `m3/`,
`m4/` a records fix), with `<worktree>/.venv/bin/python` and `PYTHONDONTWRITEBYTECODE=1`. Nothing run, edited or
committed in `<worktree>`.

## What I ran and what held

- `tests/test_prepush.py`, `test_workflows.py`, `test_remote_gate.py`, `test_tooling_config.py`,
  `test_client_project.py` on the export: 147 passed.
- bash 3.2.57 (`/bin/bash`, macOS) with `set -euo pipefail`: `set --` then `"$@"` expands to nothing with no
  unbound-variable error, inside a function too; `${PREPUSH_COVERAGE:-on}` with an empty value takes `on`; the script
  takes no arguments of its own, so `set --` clobbers nothing.
- Refusals hold: `off` without `GITHUB_ACTIONS=true` dies before the Python check; `CI=true` or `CI=1` alone doesn't
  exempt; other values (`no`, `OFF`, `0`) die; `SKIPPED` is set before `coverage_choice`, so `set -u` is satisfied.
- Workflows: the switch is only at the Gate step, the same expression in `test.yml` and `nightly.yml`; matrix
  versions are quoted strings, so `==` compares strings; `tests/test_check_lock.py` (steps equal) passes.
- No code reads `coverage.xml` (grepped `*.py`, `*.yml`, `*.sh`). The only other text calling ubuntu 3.12 required is
  historical: `docs/plans/dev_velocity.md` and O153's record of the rename.

## Findings

**BLOCKER-1: `tests/test_prepush.py::test_coverage_is_measured_unless_it_is_turned_off`, `scripts/prepush.sh` lines
114 and 118: nothing tests that a local gate still measures coverage, and the test named for it can't fail on it.**
Every new test stops at the precondition stage (`PAST_THE_REFUSAL`, "no Python at"); none reaches the `set -- --cov
...` line, the pytest call or the diff-cover step. O188's central promise (every local gate measures branch coverage,
its floor and diff coverage) rests on two `if [ "$COVERAGE" = on ]` branches no test executes, and diff-cover doesn't
measure shell. Proved by planting, each in its own export, running `test_prepush`, `test_workflows`,
`test_remote_gate`, `test_tooling_config`, `test_client_project` and `test_check_lock`:
- m1: `on) ;;` to `on) COVERAGE=off ;;`: 173 passed, 0 failed. Every local gate and the mini skip coverage and diff
  coverage, and the PASS line doesn't say so (`SKIPPED` is appended only in the `off` arm);
  `test_coverage_is_measured_unless_it_is_turned_off[on]` and `[""]` stay green.
- m2: line 114 a bare `set --`, and the diff-cover `if` reading `if false; then`: every existing and new test green.
Before this diff the `--cov` arguments were literal in the pytest command; now one token in a conditional turns off
the floor and diff coverage everywhere with a clean PASS line. The commit's three proofs cover the refusal, the
workflow expression and `REQUIRED`; none covers the measuring path. Failure: a later edit mistypes the condition and
every gate prints `prepush: PASS <sha>` without measuring. Proposed fix (verified): drive the whole gate with a fake
Python that logs its arguments (as `test_the_gate_compares_against_origin_main_before_a_stale_local_main` already
does with an `exit 0` stub), parametrized over (`GITHUB_ACTIONS` unset, on), (true, on), (true, off), asserting the
pytest line carries `--cov-report=xml:coverage.xml` and diff_cover runs exactly when measured, and that the PASS line
ends `(coverage skipped: O188)` exactly when not. On f6c23cb: 3 passed in about 10 s; on m1 and m2 the two `on` cases
go red (2 failed each); ruff check, ruff format --check and mypy clean. It also covers the PASS suffix, the skipped
diff-cover step and the empty `"$@"` path end to end (with the bash on `PATH`; bash 3.2 checked by hand above). Then
rename `test_coverage_is_measured_unless_it_is_turned_off` for what it checks (the switch is accepted), or fold it in.

**SHOULD-FIX-1: `docs/design/decisions/boundaries/O188-...md` front matter: amends O102 in prose but not in its
record.** O153 and O169, which also changed the list, carry `amends: [O102, ...]`; the generated index still shows
O102 as `live; amended by O153; amended by O169`, so a reader starting from O102 reads that both Linux jobs are
required. Fix (verified): `amends:\n- O102` and `scripts/records.py index`; in m3 this regenerated three files and
O102's status became `live; amended by O153; amended by O169; amended by O188`; in m4, with origin/main as the base
commit, `scripts/lint_standards.py --base HEAD~1` printed `PASS (0 finding(s))`.

**SHOULD-FIX-2: `scripts/remote_gate.py` docstring usage line (31) and `--python` default (379) still say 3.12.**
O188 point 3 and CLAUDE.md say the mini gates on 3.14. Failure: a session that follows the docstring or `--help`, or
omits `--python`, gates on 3.12 and pays the 166 to 225 s O188 measured; the ruling isn't carried out on that path.
Fix (unverified): move both to 3.14, or make `--python` required; check `tests/test_remote_gate.py` for an assertion
on the default.

**NIT-1: `scripts/prepush.sh` line 132: the dirty-tree PASS line drops `$SKIPPED`.** Pre-existing for the other
notes; unreachable on CI's fresh clone, and a dirty PASS never clears a hand-off.

**NIT-2: `.github/workflows/test.yml` and `nightly.yml`: the `fetch-depth: 0` comment** ("diff coverage needs the
merge base") is no longer the reason on 3.12 legs; full history is still needed for the lint ratchets.

## Claims checked against the commit message

- `off` honoured only under Actions, refused elsewhere, other values refused: holds.
- With `off`: no `--cov`, diff coverage skipped, PASS suffix: holds by reading and in the proposed test; no committed
  test checks it (BLOCKER-1).
- `set --`/`"$@"` safe under bash 3.2 with `set -u`: holds (bash 3.2.57).
- Workflows set `off` on 3.12 legs only: holds; the test pins the expression and its site.
- `REQUIRED` drops ubuntu 3.12: holds; the author's proof not re-planted.
- Three guard proofs: plausible for what they name; none covers the measuring path.
- The mini gates on 3.14: only CLAUDE.md says so; the script still says 3.12 (SHOULD-FIX-2).

## Summary

The diff's claims hold when run, but one BLOCKER: no test reaches the gate's coverage branches, and two separate
planted defects (`on` silently becoming `off`; the `--cov` arguments and diff coverage dropped) left every test green
while disabling the floor and diff coverage on every local gate with a clean PASS line. The proposed logging-fake test
is verified. Two SHOULD-FIX (O188 lacks `amends: O102`, verified; `remote_gate.py` still defaults to 3.12) and two
NITs.
