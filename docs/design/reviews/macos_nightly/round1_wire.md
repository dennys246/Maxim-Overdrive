# macOS nightly review, Round 1: Wire integrity (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `74a775a` against `3e2f151`.

---

Wire integrity: phase1/macos-nightly (74a775a)

No BLOCKERs. I found one SHOULD-FIX and three NITs.

What I checked against the live repo:
- Ruleset main-protection (id 27865484) is active on ~DEFAULT_BRANCH, and the default branch is main. Its required checks are exactly: golden, prepush (ubuntu-latest, 3.12), prepush (ubuntu-latest, 3.14), prepush (macos-latest, 3.12), prepush (macos-latest, 3.14). All five use integration_id 15368, which is GitHub Actions. The two macOS contexts O102 says to drop exist exactly as written. Dropping them leaves golden and both Linux checks, as O102 says. strict_required_status_checks_policy=true is unaffected.
- The nightly's check names (nightly (macos-latest, 3.12)/(3.14), report) are not required, and they must never be. Scheduled runs attach to main's HEAD commit and never run on a PR, so requiring them would block every merge for good. The commit is right to leave them out.
- Capacity cancels: run 46469876823 (push to main), 46461477885 and 46459195429. Each macOS job was cancelled about 15 minutes after it was created (17:08 to 17:23, 16:24 to 16:39/16:40, 16:38 to 16:53), with 0 steps run. The annotation reads "The job was not acquired by Runner of type hosted even after multiple attempts". So "about 15 minutes" and the quoted message are accurate. #92, #93 and #94 are the PRs named, all merged, and every job that ran passed.
- Schedule: GitHub runs `schedule` only from the default branch's latest commit, and a workflow file added there is scheduled once it lands. workflow_dispatch also needs the file on the default branch. So nothing on this PR can exercise the nightly or its report job before merge (see N1).
- The gate on main: the nightly runs prepush.sh on main with HEAD equal to origin/main. That is the same situation as test.yml's push-to-main runs, which passed (e.g. 46494605614). refuse_main_branch is skipped because GITHUB_ACTIONS=true.
- The report job's inputs are fine. GH_REPO means no checkout is needed. issues: write covers both `gh issue list` and create/comment. When nothing is found, `--jq '.[0].number'` prints an empty line, not "null", so `[ -n "$open" ]` takes the create branch (verified: I ran the same command against a title that doesn't exist).

SHOULD-FIX S1: nightly.yml::report, the body text. A capacity cancel may arrive labelled "failure", and the issue body then tells the owner to treat it as a bug on main.
- What I saw: the job conclusion is "cancelled", but the run conclusion of 46469876823 is "failure", and the annotation level is "failure".
- What I could not confirm: how `needs.nightly.result` combines a matrix where one leg is cancelled and the other succeeded or failed. GitHub's docs don't pin it down.
- Failure scenario: 3.14 passes, 3.12 is never placed, and the result comes through as failure. The issue then says "Result: failure ... A failure is a bug on main, fixed first", and the owner goes hunting for a bug that doesn't exist.
- Fix (unverified): have the body list each leg's conclusion, from `gh run view $RUN_ID --json jobs`, and flag zero-step jobs as never placed. Or drop the failure/cancel advice from the text.

NIT N1: no part of the shipped path has ever run.
- Failure scenario: a bad token scope or a search quirk shows up only on the first real non-pass night, which is exactly when the signal is needed.
- Suggest: right after merge, before the ruleset edit, run `gh workflow run nightly`. A pass doesn't exercise the report job, though, so also run the report script once by hand, or accept the gap and say so in the hand-off.

NIT N2: nightly.yml::report never closes the issue.
- Failure scenario: a failed night is followed by passing nights, but the issue stays open, so the open-issue list keeps saying macOS is broken when it isn't. Weeks later a new failure lands only as a comment on that old issue, which notifies only people already participating in or watching it.
- Fix (unverified): close the issue on success, or record the closing rule in O102.

NIT N3: two claims in the O102 text and the commit message are loose.
- "for hours": #94's queued-and-rerun span was 20:59 to 22:24, about 1.5 h. #92 and #93 were held about 16:12 to 17:24, about 1.2 h, measured over all their runs together.
- "no workflow setting extends that wait": consistent with what we observed (timeout-minutes limits run time, not queue time), but I did not find a GitHub doc that says so (unverified).
- Also, after O102, pushes to main still run macOS in test.yml, so a capacity cancel will still mark main's commit red, as it did in run 46469876823. That doesn't block merges any more, but O102 doesn't mention it.

Contract table:
- Required checks: owned by main-protection and O102. The live ruleset matches the text.
- Gate steps: owned by test.yml, mirrored in nightly.yml. Held equal by test_check_lock.py::test_the_nightly_runs_the_pull_request_gate_on_macos_and_reports_every_night_it_did_not_pass.
- Per-job token: owned by test_client_project.py::PERMISSIONS. nightly.yml matches it.
- needs.nightly.result: produced by GitHub's matrix aggregation and read by the report job (see S1).
