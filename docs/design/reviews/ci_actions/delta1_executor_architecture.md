# CI actions review, Delta 1: Executor and Architecture (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `a6f5517` and `410a5ee` against `852c2cd`. Its fold table sets round 1's statuses (O25).

---

Delta round on phase1/ci-actions-node24 (a6f5517, 410a5ee), Executor and Architecture lenses. I read the statuses from the tree. The new test passes at the tip. `git status` is clean: every temporary workflow and table edit was removed or restored.

FOLD TABLE
- Arch SF1 | fixed | O101's record is in docs/design/decisions/boundaries/, and both indexes are regenerated. `PINNED` requires a 40-hex SHA plus a `# vX.Y.Z` comment.
- Arch SF2 | fixed | The B7 row (record and index) now names the job's reliability and points at the checklist, so the item outlives step 8's section. The checklist asks for a §6.5 design note first, not a prescribed contract, and it names `packages: write` against the permissions test.
- Arch N3 | open | The test is still in tests/test_client_project.py, and the branch records no deferral or rejection. O101 now cites that path, so a move also means editing the record.
- Arch N4 | open | `test_every_workflow_reads_the_repository_and_nothing_more` still names only golden.yml and test.yml. drift.yml's `issues: write` is unchecked, and nothing records a deferral.
- Arch N5 / Exec N1 | fixed | `job.get("steps", [])`, and a `uses` at job level is counted. I proved it: a local reusable-workflow job is refused.
- Arch N6 | fixed | The checklist item has its own commit, 410a5ee.
- Exec SF1 | fixed | The test checks `.yml` and `.yaml` alike. I proved it: a .yaml workflow with a one-space comment, and one with a quoted value, each go red.
- Exec N2 / Wire N1 | fixed | Superseded by O101, which states SHA pins as the policy.
- Exec N3 | fixed (by policy) | O101 gives the release check to review. I ran it: `gh api git/ref/tags` gives checkout v7.0.1 = 3d3c42e5…, setup-python v7.1.0 = 6d4fd22b… and upload-artifact v7.0.2 = cf430e03…. All are commit objects, and each matches its comment. `v7` points at the same three today.
- Exec N4 | fixed | a6f5517's message names `workflow_run`.
- Wire (minutes) | fixed in text | The checklist says "18 and 30 minutes". I didn't check the run logs, because my gh scope was actions/* only.

Also verified: NODE24_MAJOR matches each action.yml. checkout v5.0.0 is node24. setup-python v6.0.0 is node24 and v5.6.0 is node20. upload-artifact v6.0.0 is node24 and v5.0.0 is node20. I proved the major refusal too: raising upload-artifact's entry to 8 turns the test red.

NEW FINDINGS

SHOULD-FIX: tests/test_client_project.py::_workflow_uses. The line scan and the YAML parse are reconciled only by count, so a reference the parser sees can be paid for by a line it doesn't. The comment "every reference the runner reads is a line checked here" is false. In my runs the test PASSED with checkout@v4 live in three shapes, each in a temporary .github/workflows/zz.yaml:
(a) a `run: |` block holding the line `uses: actions/checkout@<sha>  # v7.0.1`, plus a flow-style step `- {uses: actions/checkout@v4}`;
(b) the same block line, plus a quoted key `- "uses": actions/checkout@v4`;
(c) the same block line, plus an alias step (`x: &s {uses: actions/checkout@v4}` and `steps: [*s, ...]`).
The count is also summed across all files, so the decoy and the hidden reference can sit in different workflows. A shell step that echoes a workflow snippet is a plausible accidental decoy.

Fix, verified in scratch on the three tracked workflows plus case (a): walk `yaml.compose(text)` and take each `uses` value node under jobs, job-level and per step. Check its value against `[\w-]+/[\w-]+@[0-9a-f]{40}`, then read the comment from `lines[node.start_mark.line][node.end_mark.column:]`, which must fullmatch `# v\d+\.\d+\.\d+`. On the tracked files it reports all six references `True`. On case (a) it reports `actions/checkout@v4` with tail `'}'` and `False`. This drops the line scan and the count entirely, and block-scalar text can't be mistaken for a reference. I didn't run cases (b) and (c) through it. One caveat: the parser keeps the quotes in a quoted value's span, so check `node.style` if quoted values should be refused, as they are today.

NIT: docs/design/reviews/step2/fold.md:70 still lists S2W-N2 as "Not folded", while O101 says it folds it. Failure scenario: someone reading step 2's review history finds the item open with nothing pointing forward. The fold could add a pointer to O101, if review files take post-hoc notes; otherwise leave it, since O101 points back.

NIT: tests/test_client_project.py::test_every_action_is_pinned_by_sha_at_a_release_that_runs_on_node_24. When the count fails, `assert len(lines) == parsed >= 6` names neither the file nor the reference that is off. The compose-based fix above removes this.

No BLOCKER. The decision record, the B7 row (record and generated index match) and the checklist text match the tree and GitHub. The one exception is the run-time figures, which I didn't check against the logs.
