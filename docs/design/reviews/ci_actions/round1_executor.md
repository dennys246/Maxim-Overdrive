# CI actions review, Round 1: Executor (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `f8d1b70` against `852c2cd` (a commit later rewritten into `a6f5517` and `410a5ee` after the owner's SHA-pin ruling, O101).

---

Executor lens: phase1/ci-actions-node24 (f8d1b70)

What I checked
- The diff, the commit message and CLAUDE.md's Testing section.
- Every `uses:` in .github/workflows: there are 6, all of them actions/*@v7. There are no .yaml files and no .github/actions directory.
- GitHub facts, read-only:
  - action.yml `runs.using` at each ref: checkout v4 node20, v5 and v7 node24; setup-python v5 node20, v6 and v7 node24; upload-artifact v5 node20, v6 and v7 node24. So NODE24_MAJOR {checkout: 5, setup-python: 6, upload-artifact: 6} is correct, including the claim that upload-artifact v5 still defaulted to Node 20 (its v6 notes say so).
  - The floating v7 tags exist for all three, and v7 is each action's latest major (latest releases: v7.0.1, v7.1.0, v7.0.2).
- The release-note claims in the commit message, against the v6.0.0 and v7.0.0 notes:
  - checkout v6 persists credentials in a separate file: true.
  - checkout v7 blocks fork PR checkouts: true.
  - setup-python v6 moved to Node 24 and v7 removed pip-install: true.
  - upload-artifact v6 made Node 24 the default and v7 added `archive: false` (direct uploads): true.
  - None of these inputs or triggers is used here: grep finds no pip-install, archive or persist-credentials, and the triggers are push, pull_request, schedule and workflow_dispatch.
- The checklist entry's evidence:
  - #76: run 45571005441, attempt 1 failed in "Build the golden image".
  - #93: run 46472867930, attempts 1 and 2 both failed in that step (about 18 and 30 minutes wall time).
  - Consistent with the entry. I did not open the logs to confirm the 503s themselves.
- The new test passes on HEAD. I ran these mutations and restored each; `git status` is clean:
  - golden.yml upload-artifact@v7 changed to @v5: red (the major floor).
  - checkout changed to a 40-hex SHA: red at line 268 (the regex).
  - A job-level `uses:` (reusable workflow) added in a new .yml file: red with KeyError at line 264.
  - A new extra.yaml containing actions/checkout@v4: GREEN (see SHOULD-FIX 1).

BLOCKER
None.

SHOULD-FIX
1. tests/test_client_project.py::test_every_action_is_a_known_one_at_a_major_that_runs_on_node_24 globs only "*.yml".
   - Failure scenario: a future `.github/workflows/release.yaml` with `actions/checkout@v4` passes the test while GitHub runs it on Node 20 with the deprecation warning. "Hold them there" breaks silently. Verified: I added a .yaml file with checkout@v4 and the test passed.
   - Fix (unverified): iterate over `.yml` and `.yaml` together.

NIT
1. Same test: a job with no `steps` key fails with a bare KeyError on `job["steps"]`, not with a message saying what was refused.
   - Failure scenario: someone adds a reusable-workflow job (job-level `uses:`), the test goes red with KeyError, and the author has to work out why. It is loud, so it is not a hole, and job-level `uses:` is also never checked against the table.
   - Fix (unverified): use `job.get("steps", [])`, check `job.get("uses")` as well, and accept `./` local refs explicitly, or assert they are absent with a message.
2. Same test: the regex refuses SHA-pinned refs (verified above). That is a policy choice, not a bug, but it forbids the supply-chain hardening GitHub itself now recommends (setup-python v7's notes: "Pin SHA commits").
   - Failure scenario: a later hardening branch pins SHAs and has to rewrite this test.
   - Fix: none needed now. If the owner prefers SHA pins later, the test could accept `@<40 hex> # vN` and read the major from the comment. Worth one line in the commit, or a backlog row, saying vN tags were chosen over SHAs on purpose.
3. Same test: it cannot tell whether the tag exists. `actions/checkout@v99` passes, and fails only on CI at run time. Acceptable, since CI catches it on the PR. Just noting the test is a floor, not an existence check.
4. Commit message: "v7 blocks fork checkouts under pull_request_target". The change also covers `workflow_run` (checkout PR #2454). That is unused here too, so the claim's conclusion stands; it is only incomplete.

Claims in the commit message
None is false. "Proved: red on main's v4/v5 refs before the bump" and the three drift.yml mutations: I did not rerun those exact ones, but I ran equivalent ones (a v5 major and a non-vN ref) and they went red.
