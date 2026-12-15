# Executor lens, delta round: phase1/records-converter-cleanup (fold of round 1)

*Author's note: verbatim but for one colon, after "lessons" before a budget figure, so the lesson-citation lint
doesn't read a word budget as a citation.*

Reviewer: Executor. I read only the fold diff (`fold1.diff`: `records_layout.md`, `scripts/records.py`, `tests/test_records.py`, `tests/test_records_branches.py`, and the new `README.md`), plus the code it touches. I made no edits in the worktree.

All runs were in a scratch copy at `<scratchpad>/review_rc/delta_executor/`. I made it from `git ls-files` of the staged tree, then ran `git init` and made one unsigned scratch commit so I could restore files between mutations. Every run used `<worktree>/.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`.

## Verdict

All four of my round-1 findings are **fixed**, and both test folds are proven able to fail. The fold adds no BLOCKER and no SHOULD-FIX. It adds two NITs: one about the new test's wording against what it guards, and one about prose wrapping that the fold re-broke while fixing it. This is the last round under the stop rule. Neither NIT needs another round.

## Status of round-1 Executor findings (set from the tree, O25)

| Finding | Status | How verified |
|---|---|---|
| SF-1 `tests/test_records_branches.py::test_the_command_line_dispatches_each_command` | **fixed** | Mutation M2b: in `records_cli._dispatch` (line 127) I kept the `rev-parse --show-toplevel` call but set `root = cwd`. The test now fails with `AssertionError: assert 'records index: 6 generated file(s), 1 record(s)' in 'records index: 0 generated file(s), 0 record(s)\n'`. With the line restored it passes. |
| SF-2 `tests/test_records.py::test_no_familys_budget_is_above_rl4s` | **fixed** | Each one-word raise in `records.FAMILIES`, run separately, fails the test: lessons: 500→501, decisions 400→401, gaps 400→401, backlog 600→601. Removing the gaps family also fails it, through the key-set assert. Tightening backlog 600→500 passes, as RL4 allows. |
| N-1 §8: "ran as R3" was wrong for `migrate-branch` | **fixed** | §8 now says `migrate` ran as R3 (#86, `fcbecf7`) and `migrate-branch` as R4 on #88 and #89. §9 R4 says the same. I checked this against history: `b16f6e9` and `b6c6d77` are ancestors of `19a2521` (#88) and of `dbdb405` (#89); `e56bb1f` is an ancestor of `dbdb405` (#89) only; none of the three is an ancestor of `fcbecf7` (#86). So the new wording matches history. |
| N-2 §5 and §6 line wrapping | **fixed** for the two lines I named | The §5 "**The base**" paragraph is rewrapped. The 145-character §6 line (base line 218) is gone, and the new lines are at most 120. But the fold added two new lines over 120 characters; see NEW N-B. |

Both runs passed cleanly on the folded tree:
- `tests/test_records.py` plus `tests/test_records_branches.py`: 162 passed.
- `ruff check` and `ruff format --check` on the three touched Python files.

`lint_standards.py` gives PASS (0 findings). My scratch copy has no `origin/main`, so the ratchet and record-change checks had no base to compare against. The gate's PASS has to cover those.

The design doc's word count is 3,931 at the fold, 3,930 at `6c915f4` and 4,074 at `91120b1`. So it is still smaller than on main, and "doesn't grow" holds against the base.

On the folds outside my lens:
- **Arch A4, the `stated_status` docstring:** it now names its one shipped caller, `lint_records.stated_in_prose`, which I confirmed by grep: the only other caller is `tests/test_records.py:364`.
- **The README's two "left" rows (Arch A3, A6):** these belong to the Architecture lens. I don't set their status.

## New findings in the fold

### N-A (NIT) `tests/test_records.py::test_no_familys_budget_is_above_rl4s` and `RL4_BUDGETS`: the docstring claims more than the test holds

**Defect.** The docstring says "Lowering one is allowed; raising one fails here". The test only holds each budget at or under a fixed constant. It does not compare with the previous value.

**Failure scenario.** A session tightens backlog from 600 to 500, which RL4 allows, and does not lower `RL4_BUDGETS["backlog"]`. A later session raises it back from 500 to 600, and the test stays green. RL4's "only tightened after" has been broken, yet the docstring says it would fail.

**Also:** the comment `# §6, at the fold` mislabels the values. They are R1's values, which RL4 fixes "at R1", not values taken at this fold.

**What would close it.**
- Either reword the docstring as "no budget is above R1's", and add a note that a tightening must also lower the constant.
- Or compare with the base, as `lint_sizes.check_size_ratchet` does for the size limits. That is a larger change, outside this brief.

**Trigger:** the first time any family's budget is tightened.

### N-B (NIT) `docs/design/records_layout.md` §8 and §9 R2: the fold added two prose lines over 120 characters

The rewrites put two prose lines over 120 characters:
- Line 289, the "Both were kept until no unmerged branch … never merges (O115)." sentence: 157 characters.
- Line 324, the R2 bullet with "deleted with its tests (§8)" added: 148 characters.

The fold claimed to fix this same defect from N-2. The document's other long lines are table rows and line 40, all of which existed on base. This is cosmetic only.

**Trigger:** the next edit of §8 or §9.

## Checked and sound

- **The exact count `6 generated file(s), 1 record(s)`** pins the subdirectory behaviour without depending on the real tree: the fixture tree has one decision record. If a new generated file is added, the test fails loudly rather than silently, which is the intended cost.
- **Nothing reads the fold's text as data.** `RL4_BUDGETS` is a test-module constant and nothing on the shipped path reads it. The §8 and §9 rewording changes no sentence that `index` or the lint emits.
- **The new README** contains no home-directory paths (`lint_standards` passed, which includes `lint_paths`).
