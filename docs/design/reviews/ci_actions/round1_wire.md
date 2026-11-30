# CI actions review, Round 1: Wire integrity (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `f8d1b70` against `852c2cd` (later rewritten into `a6f5517` and `410a5ee`, O101).

---

Wire integrity, phase1/ci-actions-node24 (f8d1b70 over origin/main)

Contracts touched: the action refs in all three workflows (consumers are the runner, prepush.sh's BASE/merge-base/diff-cover, golden's artifact, drift's issue step), the new NODE24_MAJOR table (its consumer is any future workflow edit), and the commit-message and checklist claims. Each was checked against the upstream source with read-only gh api calls.

BLOCKER: none.

SHOULD-FIX: none.

NIT
1. tests/test_client_project.py::test_every_action_is_a_known_one_at_a_major_that_runs_on_node_24. The regex `([\w-]+/[\w-]+)@v(\d+)` accepts only a major tag, so it refuses a commit-SHA pin. Step 2's review left S2W-N2 (pin actions by SHA, with the tag in a comment) unfolded as "a repo-wide change" (docs/design/reviews/step2/fold.md:70). This test now turns that fix red. Failure scenario: someone folds S2W-N2, writes `actions/checkout@3d3c42e5... # v7`, and the test fails with "an unknown form". It's acceptable if that's intended, but the test's comment or the S2W-N2 row should say the vN-only form is a decision and not an accident. Unverified (no fix proposed beyond the note).
2. The NODE24_MAJOR table repeats facts from upstream release notes. The test cites them in its comment, which is fine: the table is the only place in this repo that states them, so there's no one-owner problem. No action needed. I'm only recording that I checked.

Consumer checks, all pass:
- checkout@v7: the major tag resolves (3d3c42e). Its action.yml has `using: node24`, `fetch-depth` default 1 (both gate jobs set 0) and `persist-credentials` default true. Nothing in v5, v6 or v7's notes changes how remote-tracking refs are fetched. With fetch-depth 0, refs/remotes/origin/main still exists, so prepush.sh:57's `git rev-parse --verify origin/main`, the merge-base and diff-cover `--compare-branch` all keep working. The gate never fetches, so v6's move of credentials to a separate file can't affect it. drift's `gh issue create` uses GH_TOKEN from the environment, not checkout's credentials. golden mounts $PWD read-only into Docker, and run.sh and golden_run.py don't call git. v7's fork block covers only pull_request_target and workflow_run, and no workflow uses either (I grepped .github).
- setup-python@v7: the tag resolves (6d4fd22) and action.yml says `using: 'node24'`. `python-version` is still an input, and v7 removed only `pip-install`, which nothing here uses. actions/python-versions has 3.14 releases up to 3.14.10, so the 3.14 matrix leg resolves. v7 also removed EOL Pythons, which doesn't touch 3.12.
- upload-artifact@v7: the tag resolves (cf430e0) and action.yml says `using: 'node24'`. `archive` defaults to 'true', so the golden directory is still zipped under name golden-frames. test_the_golden_job_renders_under_xvfb_and_keeps_its_frames still matches on its `startswith("actions/upload-artifact")`.
- Permissions: none of the three releases documents a new token scope. `contents: read` (golden, test) and `contents: read, issues: write` (drift) still cover checkout and the issue step.
- drift.yml: the schedule and workflow_dispatch triggers are unchanged. Its steps match test.yml's apart from the unpinned install, and the Godot-before-Gate test still reads it.

Commit-message claims, each checked against its release:
- checkout v6 "Persist creds to a separate file" (PR 2286): true. v7 "block checking out fork pr for pull_request_target and workflow_run" (PR 2454): true. The message names only pull_request_target, which slightly understates it, but neither trigger is used.
- setup-python v5 is Node 20 (v5.0.0 notes): true. v6 "Upgrade to node 24" (PR 1164): true. v7 "Remove the pip-install input" (PR 1336): true.
- upload-artifact v5 still defaulted to Node 20 and v6 made Node 24 the default (v6.0.0 notes say so in those words): true. v7 added the opt-in `archive: false` single-file mode: true.
- The checklist claim (#93's golden job failed twice in "Build the golden image"): confirmed. Run 46472867930, attempts 1 and 2, both failed at that step. The wall clock was about 18 and 30 minutes from run start, against the "15 and 29 minutes" written. That is consistent if the figures are step durations, which I didn't check. I didn't check #76's 503 either.

Not checked: that the GitHub warning text named exactly these three actions (that needs the run logs), and the commit's "proved red by mutation" claim (I ran no tests, as briefed).
