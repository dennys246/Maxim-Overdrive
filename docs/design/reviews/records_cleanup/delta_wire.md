# Wire integrity lens, delta round: phase1/records-converter-cleanup (fold of round 1)

## Summary

No BLOCKER and no SHOULD-FIX. Round 1's SHOULD-FIX 1 is **fixed**. NIT 2 is **fixed**, but the fold adds two new lines over the width (new NIT A). NIT 1 is **deferred**, and I accept its reason and trigger. The fold breaks no consumer. Both new guards go red when I break what they guard. Every branch that will merge still merges with the folded tree without a conflict. I found one more small NIT (B), in the reworded docstring.

## Method

- I built a commit object of the staged tree, with `git write-tree` and `git commit-tree` parented on `6c915f4`, giving `499938f`. These are dangling objects only: no ref, branch or index changed in the worktree.
- I extracted that commit with `git archive` into `<scratchpad>/review_rc/delta_wire/tree`, then ran `git init` and a commit there.
- Everything ran with `<worktree>/.venv/bin/python`, `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`.

## Round-1 Wire findings: status set from the tree

### SHOULD-FIX 1 (§8 and §9 R4 misstate what ran): **fixed**

- §8 now says `migrate` ran as R3 (#86, `fcbecf7`), and `migrate-branch` ran as R4 on the two late branches (#88, #89).
- §9 R4 now says "the late branches ran `migrate-branch` (#88, #89); the converter is now deleted (§8)".
- I checked both against `git log --oneline origin/main`:
  - `74cc7a5` and `e56bb1f` came in through #88's line (`phase1/regions-design`, merged as #89).
  - `b16f6e9` and `b6c6d77` came in through `phase1/slice2-design` (#88).
  - So both PRs carried `migrate-branch` runs. The pairing inside the parenthesis is unordered, so it is correct.
- Roadmap row 4 (line 112) still says "(#88, #89)", so the design and the roadmap now agree.

### NIT 1 (`lint_records.changes` keeps the migration window): **deferred**

- `scripts/lint_records.py` is unchanged in the fold, as the author's table says.
- Reason: it changes how the lint behaves, which is outside the brief's "parts that only the converter uses", and today only `phase6/specgen-spike` can open the window, and that branch never merges (O115).
- Trigger: the next edit of `lint_records.changes`, or a pre-migration branch revived against O115.
- This matches the trigger I gave in round 1.

### NIT 2 (§6's 145-character line): **fixed**

- That sentence now wraps at 120: in the folded file it is lines 216 and 217, and neither is over 120.
- The 145-character line from `6c915f4` (its line 218) no longer exists.

## Consumers of the fold

- **`scripts/records.py::stated_status`**
  - Only the docstring changed; the body is the same bytes.
  - Its one shipped caller is `scripts/lint_records.py::stated_in_prose` (line 242), which the new docstring names correctly.
  - Its one test caller is `tests/test_records.py` line 364.
  - The `(§4)` reference matches `stated_in_prose`'s own docstring.
  - See NIT B for one wording point.
- **`tests/test_records.py::test_no_familys_budget_is_above_rl4s`**
  - `RL4_BUDGETS` matches `records.FAMILIES` (500/400/400/600) and §6 line 237 ("500 words for a lesson, 400 for a decision, 400 for a Known gap and 600 for a backlog row").
  - It also matches the RL4 record's text.
  - On "one owner": the contract still has one owner, §6. RL4 is its decision record, `FAMILIES` is the implementation, and the test pins the implementation to the contract's numbers. That is a guard, not a second owner, and design-document restatement rules don't apply to tests.
  - Mutation proof: setting `Family("backlog", …, 900)` in `scripts/records.py` makes the test fail (1 failed); restoring it makes it pass.
  - Limit, stated plainly: the test catches a budget raised in code only. If someone lowers a budget in `FAMILIES`, §6's text goes stale and nothing fails. If someone raises a budget in both `FAMILIES` and `RL4_BUDGETS`, it passes, and only review sees that. Neither is new to this fold, and RL4 permits lowering, so this is not a finding.
- **`tests/test_records_branches.py::test_the_command_line_dispatches_each_command`**
  - The exact string matches what `scripts/records_cli.py` line 52 prints (`records index: {len(out)} generated file(s), {len(records)} record(s)`).
  - Mutation proof: I replaced `_dispatch`'s `root = Path(Git(cwd, env).run("rev-parse", "--show-toplevel")…)` with `root = cwd`. The test failed with `'records index: 0 generated file(s), 0 record(s)'`, so it now pins the subdirectory behaviour that round 1's Executor SF-1 said could not fail.
  - The count 6 is a fact about the test's own fixture tree, `_repo`'s families. It will need updating if a generated file is added, which is acceptable.
- **Tests:** `tests/test_records.py` and `tests/test_records_branches.py` give 162 passed (161 in round 1, plus the new test).
- **Shipped path on the folded tree:**
  - `scripts/records.py index` printed "16 generated file(s), 404 record(s)" and left the tree clean, so the edits to records_layout.md touched nothing generated.
  - `scripts/lint_standards.py` gave PASS (0 findings).
- **Word budget (O22):** records_layout.md is 3,931 words, against 3,930 at `6c915f4` and 4,074 at base `91120b1`. It is under its base, so it has not grown.
- **Unmerged branches:**
  - After `git fetch`, `origin/main` is still `91120b1`.
  - I ran `git merge-tree --write-tree 499938f <ref>` for every ref in `git branch -a --no-merged origin/main` except `phase6/specgen-spike`: `phase1/dev-velocity`, `phase1/slice2`, `phase3/affordance-lifecycle`, `phase3/mental-map-upstream`, `phase6/specgen-structure-brief`, `phase6/specgen1c-step3`, `phase6/specgen1c-step4`, plus the origin copies of five of them (`phase1/slice2` and `phase6/specgen1c-step4` have no origin copy). Every one exited 0 with no `CONFLICT` line.
  - None of them changes the files the fold touches against its merge base: records_layout.md, `scripts/records.py`, the two test files, or `docs/design/reviews/records_cleanup/`. The new review directory cannot collide.

## New findings in the fold diff

### NIT A: `docs/design/records_layout.md` §8 and §9 R2, two new lines over 120 characters

- **Defect:** The fold fixed one over-width line and added two:
  - folded line 289, 157 characters: "branches (#88, #89). Both were kept until … never merges (O115)."
  - folded line 324, 148 characters: "- **R2, the converter,** stage 1 of §8, deleted with its tests (§8). `migrate` and …".
- **Failure scenario:** Cosmetic only. No check enforces the width, and lines 40 and 224 to 228 were already over it. The author's table claims "two badly wrapped lines … folded", which is true of the lines it named. The fold's own edits reintroduced the same defect elsewhere, so the claim reads as more complete than the tree is.
- **Trigger:** the author's call. A rewrap costs no words.

### NIT B: `scripts/records.py::stated_status`'s docstring: "refuses when it restates the `status` field"

- **Defect:** `lint_records.stated_in_prose` refuses whenever the prose states any status (`said != UNKNOWN`), whatever the field holds. "Restates" can be read as "states the same value".
- **Failure scenario:** A reader takes the docstring to mean that prose stating a *different* status from the field passes the lint, so they read a conflicting status cell as allowed or as a separate check's job. In fact the lint refuses it with "its prose states the status; set the status field and say it nowhere else".
- **Fix (unverified as text):** "which `lint_records.stated_in_prose` refuses wherever it states a status (§4)".
- **Trigger:** the author's call, or the next edit of `stated_status`.

## Note on the stop rule

Neither new finding is a BLOCKER or SHOULD-FIX, so nothing goes to the owner. Under the stop rule there is no further round; both NITs are the author's to fix or leave, and should be recorded in the README with the triggers above.
