# Wire integrity review: `origin/main..f6c23cb` (phase1/velocity-cuts, O188)

Lens: Wire integrity (`docs/code_review.md`): every producer reaches its consumer on the shipped path; no new code
without a caller. All runs below are in an export of f6c23cb at `<scratchpad>/rev-wire/tree` (its own `git init`),
with the worktree's venv and `PYTHONDONTWRITEBYTECODE=1`. Nothing ran in `<worktree>`.

## Result

No BLOCKER. Every wire the diff claims is connected and I exercised each end I could reach locally. Two SHOULD-FIX
items (a coverage-off path that no committed test or CI run has executed yet; a stale `--python` default and docstring in
`remote_gate.py`) and three NITs.

## Wires traced

1. **The GitHub expression.** `test.yml` and `nightly.yml` quote the matrix values (`python-version: ["3.12", "3.14"]`),
   so `matrix.python-version == '3.12'` is a string comparison: `'3.12'` gives `true && 'off'` = `'off'`; `'3.14'` gives
   `false && 'off'` = `false`, then `false || 'on'` = `'on'`. `'off'` is a non-empty string, so the `&&/||` idiom's
   falsy-middle pitfall doesn't apply. Even unquoted, GitHub's `==` coerces the string to a number, so `3.12 == '3.12'`
   still holds. (Reasoned from GitHub's expression rules; I can't run Actions' evaluator here.)
2. **Env reaches the gate.** The variable is set in the `Gate` step's own `env`, the step that runs
   `scripts/prepush.sh`, so it can't leak to other steps or jobs. `tests/test_workflows.py::test_ci_skips_coverage_only_on_3_12_and_a_3_14_leg_of_each_job_measures_it`
   pins that: exactly one occurrence in each of `test.yml` and `nightly.yml`, none elsewhere, and a 3.14 leg in each
   job. `tests/test_check_lock.py`'s word-for-word nightly/test.yml step comparison still passes (54 passed across
   `test_prepush.py`, `test_workflows.py`, `test_check_lock.py`).
3. **Other workflows.** `drift.yml` runs the gate without `PREPUSH_COVERAGE`, so all four drift legs measure coverage
   (on). `golden.yml` doesn't run the gate. Its two `upload-artifact` steps upload golden frames, not `coverage.xml`.
   No workflow, script or test reads `coverage.xml` outside `prepush.sh` (grep of `.github`, `scripts`, `src`, `tests`,
   `pyproject.toml`).
4. **With off, nothing downstream expects coverage.** In `prepush.sh` the only consumer of `coverage.xml` is
   `diff_cover`, which is now inside the same `COVERAGE = on` guard. `lint_coverage.py` reads `fail_under` from
   `pyproject.toml` text, not coverage data. `pyproject.toml` `addopts` carries no `--cov`, so pytest-cov stays idle
   when the flags are dropped. The PASS line's added suffix has no parser on CI: `nightly_report.py` reads the jobs
   JSON, not logs, and `remote_gate.py` parses only the mini's PASS line, which never carries the suffix because the
   mini has no `GITHUB_ACTIONS`.
   *Exercised:* I ran the gate in the export with a stub `PYTHON` that logs its argv
   (`env -i ... GITHUB_ACTIONS=true PREPUSH_COVERAGE=off|on BASE=HEAD`):
   - off: `-m pytest -q -p no:cacheprovider -n auto --dist loadgroup --durations=30` with no `--cov` and no
     `diff_cover` call. The step title reads `branch coverage off`, and the PASS line ends `(coverage skipped: O188)`.
   - on: the `--cov --cov-report=term --cov-report=xml:coverage.xml` flags, then `diff_cover ... --fail-under=95`.
   - `set --` followed by `"$@"` under `set -euo pipefail` works on macOS's `/bin/bash` 3.2.57, where an empty `"$@"`
     expands to nothing with no unbound-variable error. That covers a macOS runner whose `env bash` resolves to the
     system bash.
5. **Local refusal.** `coverage_choice` runs before the `PYTHON` check. `off` without `GITHUB_ACTIONS=true` dies, and so
   does `off` with only `CI` set. Anything other than on, off or empty dies. Tests cover each case.
6. **The tests' `_gate` strips the variable.** `PREPUSH_COVERAGE` is in `_gate`'s `inherited` set. I ran
   `tests/test_prepush.py` with `PREPUSH_COVERAGE=bogus GITHUB_ACTIONS=true` exported and got 19 passed, so the
   developer's shell doesn't reach the tests.
7. **The mini on 3.14.** `remote_gate.py::GATE_SCRIPT` derives `ver` from `--python`, uses `constraints/py${ver}.txt`,
   and stamps the venv with `python path + version + hash(lock, pyproject)`. A 3.14 `--python` therefore rebuilds
   `.venv` from `constraints/py3.14.txt` on its first run. It runs the gate under `env -i`, so `PREPUSH_COVERAGE` can't
   arrive from the caller and the mini always measures coverage.
8. **Ruleset after merge.** I ran the branch's `scripts/check_ruleset.py` on today's live `rules/branches/main`. Main
   still requires `golden`, `prepush (ubuntu-26.04, 3.12)`, `prepush (ubuntu-26.04, 3.14)` and `windows-shaders`. The
   script printed `required on main but not in O102: prepush (ubuntu-26.04, 3.12)` and exited 3. See NIT 1 for what the
   nightly does with that.

## Findings

### SHOULD-FIX 1: `scripts/prepush.sh::coverage_choice` (and its lines 114 to 121): no committed test reaches the off path, and no CI run has executed it yet

**Failure scenario.** Every new `test_prepush.py` test stops at `PAST_THE_REFUSAL` (`"no Python at"`), which comes
before any of the lines the off switch changes. Suppose a later edit makes line 114 pass `--cov` unconditionally, or
drops the `[ "$COVERAGE" = on ]` guard around `diff_cover`. In the first case, CI's 3.12 legs quietly go back to the
doubled time O188 removes, and nothing goes red. In the second, the 3.12 legs fail on a missing `coverage.xml`. Only the
local gate (always on) exercises the on path. The off path's first execution will be this PR's own CI: the branch is not
pushed and has no PR (`gh pr list --head phase1/velocity-cuts` returns `[]`). So the claim "CI's 3.12 jobs skip
coverage" is not yet measured on the shipped path. CLAUDE.md's "A fix ships with a caller" asks that the commit or
hand-off say where it was measured.

**Fix.** Before hand-off, read the ubuntu and macOS 3.12 legs' logs on the PR. They should show
`branch coverage off`, no `--cov` on the pytest line, no diff-coverage step, a PASS line ending
`(coverage skipped: O188)`, and the pytest time drop O188 predicts (604 s to about 300 s on ubuntu 3.12). The 3.14
logs should still show diff coverage. Optionally pin the wire with a test like my run: a stub `PYTHON` that records
argv, run under `GITHUB_ACTIONS=true` with off and with on, asserting the pytest argv and the `diff_cover` call.
**Verified** as a technique: I ran it by hand in the export, with the results under wire 4. Not written as a test.

### SHOULD-FIX 2: `scripts/remote_gate.py` (module docstring `Run:` line, and `main`'s `--python` default `"python3.12"`) contradicts CLAUDE.md's new command

**Failure scenario.** CLAUDE.md now says to pass `--python <abs python3.14>`, and O188 point 3 says the mini's gate
runs on 3.14. The tool's own docstring still says `--python <abs python3.12>`, and its default is `python3.12`. A
session that reads the script, or leaves out `--python`, gates on 3.12. It then pays the coverage cost O188 measured
(166 to 225 s against 98 to 124 s), and its PASS is a 3.12 PASS, not the 3.14 one the ruling describes. The bare
default is also not an absolute path, which the docstring says the remote's non-login shell needs. That makes two
statements of one command that disagree, which is the stale-copy risk "one owner per contract" exists to prevent.

**Fix (unverified).** Change the docstring's `Run:` line to 3.14. Either make `--python` required, or drop the default
and have the help point to CLAUDE.md, so the command is stated in one place.

### NIT 1: `.github/workflows/nightly.yml::ruleset`: the drift window after merge opens an issue that nothing closes

From merge until the owner edits `main-protection`, each nightly's `ruleset` job exits 3 and is red. The first night
opens one issue titled "Required checks on main differ from O102", with the finding above as its body. Later nights
find that issue open and don't duplicate it. The job has no close step, so the issue stays open after the owner's edit
until someone closes it by hand. If the owner edits first, before the merge, the nightly on the old main reports the
mirror finding (`in O102 but not required on main: prepush (ubuntu-26.04, 3.12)`). O188 point 2 says "The owner
updates `main-protection` at merge", and B49 records that the two differ on purpose in such a window, so this is
intended and stated. But nothing in the diff tells the owner to close the issue, or that the edit must land before
07:41 UTC to avoid one. Merging is not blocked: the 3.12 job still runs and passes, so keeping it required does no harm
beyond the red nightly. **Fix (unverified).** Put the exact edit (drop `prepush (ubuntu-26.04, 3.12)`) and "close the
ruleset issue if the nightly opened one" in the hand-off note.

### NIT 2: O188 and CLAUDE.md say "CI's 3.12 jobs skip coverage", but `drift.yml`'s 3.12 legs measure it

`drift.yml` doesn't set the switch (and the new test requires that it doesn't), so its weekly ubuntu and macOS 3.12
legs run with coverage on. That is harmless and arguably right for an unpinned run. But O188 point 1 and CLAUDE.md's
added sentence say all of CI's 3.12 jobs skip coverage, so a reader looking at a slow drift run would be misled.
**Fix (unverified).** Say "the pull-request and nightly 3.12 jobs".

### NIT 3: O188 point 3, "3.12 is then checked by CI's 3.12 jobs and the 3.12 nightly. Nothing a PASS promises changes", leaves out that no 3.12 check now gates a merge

After this change, the required checks are `golden`, ubuntu 3.14 and `windows-shaders`. ubuntu 3.12 and both macOS
legs are advisory, and the mini gates on 3.14. A 3.12-only break (for example, syntax or a stdlib API that only
exists in 3.13+) can merge with every required check green. It is caught only if someone reads an advisory check, or
the next nightly macOS 3.12 run catches it, and acting on that nightly is held by attention (B49's fix-first half). The
owner ruled ubuntu 3.12 advisory, so this is not a defect in the wiring. But the sentence reads as if 3.12 coverage
before merge were unchanged, and CLAUDE.md still promises "Python 3.12 or later". **Fix (unverified).** One clause in
O188: "no 3.12 check gates a merge; a 3.12-only failure surfaces on the advisory jobs or the nightly".

## Not findings (checked)

- `set --` overwrites the script's positional arguments. `prepush.sh` never read any, so nothing is lost.
- The step-title `$COVERAGE` and the PASS suffix exist only for humans. No parser depends on them.
- The macOS 3.12 PR leg and the nightly macOS 3.12 leg also skip coverage, as the expression intends. Each job keeps a
  3.14 leg that measures.
