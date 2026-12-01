# macOS nightly review, Round 1: Architecture (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `74a775a` against `3e2f151`.

---

Architecture lens, phase1/macos-nightly at 74a775a. I read the diff, test.yml, drift.yml, O32, O101, O102, client_rendering §6.5, roadmap "Before the repository goes public", the B11 and B37 records, checklists.md and code_review.md. I ran nothing beyond git and grep.

SHOULD-FIX

A1. O102 (the record file, and `.github/workflows/test.yml`'s `on: push: main`): the decision leaves out the macOS run that already happens on every push to main. test.yml still runs macOS on every merge to main, so main already gets a macOS signal on each merge. O102 says a macOS-only break is "found within a day". In fact it shows on the merge's own push run, unless that run was capacity-cancelled. The real problem: when that push run fails, nothing reports it. It is only a red mark on a commit, while the nightly that reports may not run until up to 24 hours later.
Failure scenario: a merge breaks macOS. The push run goes red at 14:00 and nobody is told. Two more PRs merge on top of it. The issue opens at 07:41 the next day, with three suspects instead of one.
Fix (unverified): either give test.yml's push-to-main event the same report job, or say in O102 that the push run exists, why it stays silent, and that the nightly is its off-peak retry. As written, the record describes the signal set inaccurately.

A2. O102 has no guard behind "required". The rule "A failed night is a bug on main, fixed first" has nothing enforcing it. An open nightly issue blocks no merge, and nothing in the tree or the ruleset ties the two together. "Required" is a word here, not a check.
Failure scenario: the issue collects comments for a week while PRs keep merging green on Linux.
Fix (unverified): add a backlog row that names the gap, the way B37 handles what "nothing can see from the tree". Or reword O102 as "reported nightly; review and attention hold the fix-first rule".

A3. The ruleset change (O102 and the B11 record) is recorded only in prose. The required-check list lives in GitHub settings. O102 now names it, which makes O102 the in-tree owner of a contract that no test can read. B11 (`docs/standards_backlog/B11-everything-in-pre-push.md`) still says test.yml runs macOS on every PR, which is true, and stays `done` with "all four jobs". It does not say that only Linux and golden now gate merges.
Failure scenario: someone later edits the ruleset, for example to re-add macOS or drop golden. O102 goes stale and nothing goes red.
Fix (unverified): put a note in B11 citing O102, and a backlog row "required checks match O102; not visible from the tree". Both readings matter: the owner applies the ruleset after the merge, so until then the tree and the settings disagree on purpose.

A4. The equality test, `tests/test_check_lock.py::test_the_nightly_runs_the_pull_request_gate_on_macos_and_reports_every_night_it_did_not_pass`, compares only `steps` and the matrix. Job-level keys (`env`, `timeout-minutes`, `defaults`, `container`, `continue-on-error`) on test.yml's `prepush` job are not compared.
Failure scenario: someone adds a job-level `env: {SOME_FLAG: 1}` to prepush. The nightly then runs a different gate and the test stays green.
Fix (unverified): compare the whole job dict, minus `strategy` and `permissions`.

On the design question: I think duplicating the steps, held equal by a test, is defensible. A reusable workflow (`workflow_call`) would rename the PR check to "prepush / prepush (…)". That forces a ruleset edit and couples PR CI to a second file. Adding a `schedule` to test.yml would rerun Linux and put `issues: write` in the PR workflow. drift.yml already sets the pattern of a separate workflow. With A4 folded, I accept the design.

On root fix vs band-aid: this is not a band-aid in the CLAUDE.md sense. The cause, GitHub's pool capacity, is outside the repo. The owner explicitly accepted the coverage cost and recorded the alternatives. My caveat is A1: the stated cost is wrong in both directions. Detection can be faster than O102 says (on the merge's push run) or slower and silent (a failed push run that reports nowhere).

NIT

A5. client_rendering §6.5 owns only the golden job and the advisory Mac goldens. Nothing there is restated or made stale. Roadmap item 2 ("CI restored … macOS on every pull request") is historical and still true, since macOS still runs. No doc or CLAUDE.md line says macOS is a merge requirement. The `test_linux_and_macos_run_…_for_every_pull_request…` name stays accurate. Nothing to fix.

A6. `tests/test_client_project.py::PERMISSIONS`: the per-job table is right. Per job is the only shape that keeps `issues: write` off the gate job, and the test sits beside O101's pin check, which owns workflow hygiene. The module is named for the client and now mostly tests workflows, but that predates this branch.

No BLOCKERs.
