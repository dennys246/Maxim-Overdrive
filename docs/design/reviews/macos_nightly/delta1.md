# macOS nightly review, Delta 1: Executor, Architecture and Wire integrity (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `adc7779` against `74a775a`. Its fold table sets round 1's statuses (O25).

---

Delta review of adc7779 on top of 74a775a. Lenses: Executor, Architecture and Wire integrity. No blocker. I changed no files, and `git status` is clean.

Fold table (each status read from the tree)
- Exec SF1: fixed. `decide` matches the exact title, and the test has a longer title that a phrase search would match.
- Exec SF2: fixed. 7 tests pass (test_nightly_report.py, plus the nightly test in test_check_lock). mypy and ruff are clean. The rule is now in tested Python.
- Exec SF3: fixed. O102 now says "GitHub may delay or drop a scheduled run, and a night that never started opens no issue". The 60-day disable isn't named, but "drop" covers it, and this repo is busy.
- Exec N4 / Wire N2: fixed. The close path exists and is tested.
- Exec N5: fixed. The report job has `if: ... github.ref == 'refs/heads/main'`.
- Wire SF1: fixed, and checked against real runs. In the capacity cancels in runs 46469876823, 46461477885 and 46459195429, each cancelled leg has `conclusion 'cancelled'` and 0 steps. `ran()` keys on steps, which is right. Run 46511885879 has the `name`/`conclusion`/`steps` shape per job that the script assumes.
- Wire N1: deferred. Reason: a schedule can't run off main. Trigger: a manual dispatch after merge, before the ruleset edit. That plan is written only in the commit message. A passing dispatch exercises only the `none` path; `create`/`comment` first run on a real bad night.
- Wire N3: fixed. O102 now says "1.2 to 1.5 hours" and "we found no workflow setting", and names the red push-to-main commit.
- Arch A1: fixed. test.yml's push-to-main macOS run is named, and "within a day" is gone.
- Arch A2 and A3: deferred to B49, with a cited row, and B11 now cites O102. But B49's trigger is already met: see SF2 below.
- Arch A4: fixed. `same()` compares every key except strategy and permissions. test.yml's prepush job has only strategy, runs-on and steps, so that comparison is complete today.

New findings

SHOULD-FIX 1: scripts/nightly_report.py::report_body. A leg that ran and was then cancelled is blamed on GitHub. `failed` counts only `conclusion == "failure"`. If a leg runs and is then cancelled (a hang that hits the 360-minute job timeout, or the runner lost mid-gate), it has steps but conclusion `cancelled`. It is listed as "cancelled" and the advice reads "GitHub didn't run or finish it. Rerun the night." So a hang on main, for example Godot hanging on macOS, is reported as a rerun night after night, never as a bug. Fix (unverified): only zero-step legs are "never placed"; any leg that ran and didn't succeed is treated as a bug on main, or at least gets its own advice. Add a test for a leg with steps and conclusion `cancelled`. I did not see a real timed-out job's conclusion; I am inferring that it reads `cancelled`.

SHOULD-FIX 2: B49 (docs/standards_backlog/B49-…md, `lands_with`). The trigger is already met. Unauthenticated `curl https://api.github.com/repos/<repo>/rulesets` returned 200 (verified). `/rules/branches/main` also returned the `required_status_checks` rule without a token. So "a scheduled job with a token allowed to read main-protection" exists today: a plain scheduled workflow, or a step in this nightly's report job, can compare the required checks with O102's list now. The row defers a buildable check behind a condition that is already true. Either build the check, or record the real reason it waits. The ruleset today still requires both macOS checks (read via `gh api`), as expected before the owner's edit.

SHOULD-FIX 3: .github/workflows/nightly.yml, report job `permissions`. `gh run view --json jobs` calls the Actions jobs endpoint, but the job grants only `contents: read` and `issues: write`. That works only while the repo is public: the jobs endpoint returned 200 to me unauthenticated (verified). Memory records that this repo has been private before. If it goes private, the token has `actions: none` and the report step gets a 403 every night (unverified, from GitHub's permission model). No issue is opened, and the only signal is a red scheduled run. Fix (unverified): add `actions: read`.

NIT 1: tests/test_check_lock.py::test_the_nightly_runs_the_pull_request_gate_on_macos_and_reports_every_night_it_did_not_pass. The name is stale: the report now runs every night. The `case` check only looks for the labels: `close) gh issue reopen ...` or `comment) ;` would stay green. I verified this by reading the regex, not by running a mutation. That is about as far as a text check can go; the dispatch after merge has to cover the rest.

NIT 2: scripts/nightly_report.py::decide reads `i["title"]` and `j["name"]` with bare indexing. If gh output is missing a key, the error is a KeyError traceback, not a clear refusal. That's acceptable, because the step fails loudly either way.

Checked, no problem found:
- Shell: GitHub's default `bash -e` stops when `decision="$(python3 …)"` fails, and there is no pipe that would need pipefail.
- ubuntu-latest has jq and Python 3.12; the script is stdlib only.
- `gh issue close --comment` exists.
- The report job checks out the code with `contents: read` (it runs the script from the tree).
- A pass with no open issue does nothing, so a run every night adds no noise.
- The report job's own entry (conclusion "" while running) is left out by name.
- Sizes are well under the limits.
- The `pragma: no cover` has a reason.
- The tests write only to `tmp_path` and start no process, so no ALLOWED_SPAWNS entry is needed.
- `sys.modules` registration follows the importlib pattern.
