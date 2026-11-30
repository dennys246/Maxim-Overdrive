# macOS nightly review, Round 1: Executor (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `74a775a` against `3e2f151`.

---

Executor lens, phase1/macos-nightly @ 74a775a. Tree restored (cmp against a saved copy matches, git status and git diff empty).

BLOCKER: none.

SHOULD-FIX

1. .github/workflows/nightly.yml::report (the gh issue list line). `in:title "<phrase>"` is a phrase search, not an exact-title match. I checked it on the live repo: searching for "Dependency drift: the gate fails unpinned" returns issues #60 to #63, whose titles are longer and contain that phrase. Failure scenario: someone opens "Nightly macOS gate did not pass on 3.14: flaky?" or a discussion issue with the phrase in its title. `.[0].number` then picks whichever the search ranks first, and the night's report goes onto the wrong thread while the real tracking issue goes quiet. Fix (unverified): ask for `number,title` and filter with `--jq 'map(select(.title == "Nightly macOS gate did not pass"))[0].number // empty'`.

2. The report script is not tested at all. Three mutations kept all 5 relevant tests green: `.[0]` changed to `.[1]` (it would then file a new issue every night), the GH_REPO line deleted, and RESULT reading `needs.report.result`. Verified by mutation. The new test checks only the `if` string, `needs` and `runs-on`. So "opens one issue, or comments on the open one" is untested. Either pin the script text in the test or move it into a tested script.

3. The O102 claim "any night that isn't a pass ... opens or updates one issue" holds only for nights that ran. GitHub can delay or drop scheduled runs under load, and it disables schedules in public repositories after 60 days with no activity. A night that never ran opens no issue, and nothing notices the gap. The "required macOS signal" then silently stops. At minimum, record this in O102 as an accepted limitation (unverified that the owner wants more than that).

NIT

4. nightly.yml::report: nothing closes the issue when a later night or a rerun passes. So an open issue doesn't mean main is red now, and comments pile up.

5. nightly.yml::on.workflow_dispatch: a manual run from a feature branch that fails files "Nightly macOS gate did not pass", which O102 reads as "a bug on main". Put `$GITHUB_REF_NAME` in the body, or limit the report to main.

Checked and sound

- prepush.sh on a scheduled run of main: refuse_main_branch skips when GITHUB_ACTIONS=true. On main, BASE=origin/main gives MERGE_BASE=HEAD and an empty diff. The push-to-main run 46494605614 (852c2cd) logged "No lines with coverage information in this diff." and then "prepush: PASS ... (isolation check skipped: GitHub Actions)" on both macOS jobs. The nightly's steps are identical to those (tested), so it will pass.
- Matrix aggregation: `needs.nightly.result` is `success` only when every matrix job succeeded. Any failure gives failure, and a cancel (including success plus cancelled) is not success. Because the condition is `!= 'success'`, every non-pass fires it. I reasoned this from GitHub's documented semantics and did not run a mixed matrix (unverified by run). `always()` lets the report run after a capacity cancel and after a manual cancel.
- Shell: the default `run` shell is `bash -e {0}` (no pipefail). If gh fails inside `open="$(...)"`, the assignment's exit status fails the step loudly. An empty search: `.[0].number` on `[]` printed an empty string with rc=0 (ran live), so the script takes the create branch, which is correct. GH_REPO is set, so gh works without a checkout.

Mutation proofs (5 targeted tests in test_check_lock.py and test_client_project.py)

- report `if: failure()`: 1 failed
- matrix os `[self-hosted]`: 2 failed
- report `runs-on: self-hosted`: 2 failed (so the glob over every workflow works)
- gate `BASE: main`: 1 failed (the steps-equal assertion)

The commit message's proved-red list agrees with these where they overlap. I found no false claim in the commit message, apart from the overreach of "whenever a night is not a pass" in item 3.
