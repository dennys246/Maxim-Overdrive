# CI actions review, Round 1: Architecture (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `f8d1b70` against `852c2cd` (later rewritten into `a6f5517` and `410a5ee`, O101).

---

Architecture lens: phase1/ci-actions-node24 (f8d1b70)

BLOCKER: none.

SHOULD-FIX

1. tests/test_client_project.py::test_every_action_is_a_known_one_at_a_major_that_runs_on_node_24 enforces floating tags, which goes against a live decision, and nothing records the exception. O32 (docs/design/decisions/boundaries.md, live) says "Lock every dependency". Everything else CI rests on is pinned exactly: the Python lockfiles, the Docker base image by digest, Godot by SHA-256. `actions/checkout@v7` means whatever v7.x.y the maintainer last pushed to that tag. The pin by major tag is not new (main used @v4 and @v5). What is new is that this branch makes it a rule: the regex `@v(\d+)` refuses both a 40-hex commit SHA and `@v7.0.1`. So the day someone pins by SHA to satisfy O32, this test goes red and pushes them back to a floating tag.
   Failure scenario: actions/setup-python ships v7.1 with a changed resolution or cache default. Every PR's gate changes behaviour with no commit in this repo, and nothing in the tree says that was accepted. The trust exposure is real but bounded. Workflows use no secrets and no pull_request_target, test.yml and golden.yml are contents: read only, but drift.yml has issues: write.
   Fix (unverified): the owner rules one way or the other, and the ruling is recorded as a decision row next to O32.
   (a) Tags stay, an accepted O32 exception for GitHub-owned `actions/*` only, and the test cites the decision ID.
   (b) Pin by SHA with a `# v7.x.y` comment. The test accepts 40-hex and reads the major from the comment.
   Either way the test's refusal of SHAs needs to be a stated choice, not an accident of the regex. A table of allowed action majors is policy; today it lives only in a test. The test is the right guard, but it should cite the decision it guards.

2. docs/plans/checklists.md, Step 8, the "golden image from a registry" item. The evidence (three infra 503s) is real. But the item mixes a contract change with mechanism, and it lives in a section that "is deleted when that step's PR merges".
   (a) It prescribes design: its own workflow, triggered by changes to ci/godot-golden/, pulled by digest. That changes the contract in client_rendering.md §6.5, where the job builds the Dockerfile itself. The item even says "a design note first". So the contract belongs in §6.5, or in a decision row, not in a checklist (CLAUDE.md: "A design document holds the contract").
   (b) It misses an interface it would break. A build-and-push workflow needs `packages: write`, and test_every_workflow_reads_the_repository_and_nothing_more pins workflow permissions to `{"contents": "read"}`. The note must name that change.
   (c) The 503 flake is a standing CI reliability gap that exists before step 8. The tracking row that already owns the golden job's state is B7 in docs/standards_backlog.md. Add the evidence and trigger there, so the problem stays visible even if step 8's section is deleted without doing the item.
   Fix (unverified): a one-line B7 addition pointing at the item, plus the permissions point folded into the item text.

NIT

3. Test placement. tests/test_client_project.py is the Godot client project's module, and tests/test_check_lock.py covers lock and trigger policy. A CI-wide rule fits neither. It joins an existing misfit (the permissions test is in the same module), so it's coherent with precedent, not with what the module is for. Collecting the CI-wide tests (permissions, action pins, triggers) into one tests/test_ci_workflows.py would fix it. Not required on this branch.

4. The new test globs every workflow, but the neighbouring permissions test names only golden.yml and test.yml. drift.yml (issues: write) goes unchecked. The two tests now disagree on what "every workflow" means. This predates the branch; worth a backlog line.

5. The test indexes `job["steps"]`. A job that calls a reusable workflow (`uses:` at job level, no steps) raises a KeyError instead of a named refusal, and an action used that way escapes the table entirely. Low likelihood today.

6. Commit scope. The checklist item has nothing to do with "Move CI's actions to v7". A separate commit would keep the bump revertible on its own.

Checked: `gh api repos/actions/{checkout,setup-python,upload-artifact}/git/ref/tags/v7` resolves for all three (3d3c42e5, 6d4fd22b, cf430e03), so the bumped refs exist. I did not re-run the commit's deletion proofs. The root fix question passes: moving to Node 24 majors fixes the deprecation's cause instead of suppressing the warning.
