# Architecture lens: `phase1/records-converter-cleanup` (round 1)

**Status:** no BLOCKER, 2 SHOULD-FIX (A1, A2) and 4 NITs. The trigger is met, the decision records are untouched, `lint_standards` passes, and `records_layout.md` shrank from 4,074 to 3,930 words.

**Report file not written.** The harness refused the write to `<scratchpad>/review_rc/architecture/report.md` (subagents may not write report files), so this report exists only here. Save it under the review directory if it should be kept.

**What I reviewed:** `git diff origin/main 6c915f4` (base `91120b1`), the staged `docs/design/reviews/records_cleanup/README.md`, the brief, RL17, O115, and `records_layout.md` §5–§9 at `6c915f4`.

**What I ran:**
- `git fetch`, `git branch -a --no-merged origin/main`, and `git merge-base --is-ancestor fcbecf7 <b>` for each unmerged branch.
- `.venv/bin/python scripts/lint_standards.py`: PASS, 0 findings, rc 0.
- `wc -w` on `records_layout.md`.
- `git log origin/main --grep=migrate-branch`.
- One mutation in an export made with `git archive 6c915f4` at `<scratchpad>/review_rc/architecture/tree`: I raised the decisions budget to 800 and the backlog budget to 900 in `scripts/records.py::FAMILIES`, then ran `pytest tests/test_records.py tests/test_records_branches.py tests/test_lint_ids.py`. Result: 197 passed, 2 failed. Both failures are the tests that need a `.git` directory, and they fail with or without the mutation.

## Trigger

The trigger is met. 12 refs are unmerged. Every one holds `fcbecf7` except `phase6/specgen-spike`, which O115 rules never merges ("the owner chose the deletion on that condition, and confirmed it directly").
- No file under `docs/design/decisions/` changed, so RL17 and O115 are unchanged.
- RL17 still shows `live` in the generated index. That is correct: RL17's own text says the hand file is deleted with `migrate-branch` once its condition holds.
- The six `TEMPORARY(phase1/records-build)` markers left with their files, and the roadmap's step 4 row no longer lists those files.

## Findings

### A1 SHOULD-FIX: `docs/design/records_layout.md` §9 R4 and §8 "The converter is gone" state false history and contradict the roadmap

§9 now says "**R4, a late branch:** none needed it; the converter is deleted (§8)." That is false. `migrate-branch` ran on both late branches, and all four commits reached `main` through #88 and #89:
- `74cc7a5` and `b16f6e9`: "(step 4's migrate-branch)"
- `e56bb1f` and `b6c6d77`: "(migrate-branch's second run)"

`docs/roadmap.md`'s step 4 row, edited on this same branch, says "Both late branches migrated and merged (#88, #89)", so the two documents now disagree.

§8's "`migrate` and `migrate-branch` ... ran as R3 (#86, `fcbecf7`)" is also wrong. Only `migrate` ran as R3; `migrate-branch` ran as R4.

**Failure scenario:** a later session, or an upstream lesson about record migrations, cites §9 R4 as evidence that the late-branch tool was never needed. On the next format migration that argues for skipping the path that actually carried D38 and lesson 44.

**Fix (unverified, wording only, stays under budget):**
- §9: "**R4, the late branches,** ran `migrate-branch` (#88, #89); the converter is now deleted (§8)."
- §8: "`migrate` ran as R3 (#86, `fcbecf7`) and `migrate-branch` as R4 on the two late branches (#88, #89)."

### A2 SHOULD-FIX: `tests/test_records.py` lost the only guard on RL4's budgets

RL4 and §6 fix the per-record budgets at 500, 400, 400 and 600 words, "then only tightened". The deleted test `test_the_budgets_are_each_familys_longest_record_rounded_up_to_the_next_hundred` was the only one holding `FAMILIES[*].budget_words` to those numbers. It had to go, because it computed the budgets from the converter's output, but nothing replaced it. Only `test_a_record_over_its_familys_budget_is_refused` remains, and it pins only the lesson budget (500).

**Measured:** with the decisions budget at 800 and backlog at 900, every record test passed (the mutation above). Before this branch, the deleted test would have failed on that change.

**Failure scenario:** a session raises the backlog budget to fit a 700-word row instead of cutting the row. The gate stays green, and RL4's "only tightened" is silently broken.

This is a guard the converter's test happened to carry, not converter residue, so losing it is a regression.

**Fix (unverified):** assert `{f.name: f.budget_words for f in records.FAMILIES} == {"lessons": 500, "decisions": 400, "gaps": 400, "backlog": 600}` (RL4), or a ratchet against the base like `lint_sizes`'s.

### A3 NIT: `scripts/lint_records.py::changes` (`migrated = bool(base)`) and `::_base_lessons` (fallback to `### N.` headings) are pre-migration escapes

The rules themselves are permanent contracts and should stay. Migrated records hold `unknown` and `amended_by_external` forever, and these rules stop that closed vocabulary from growing:
- no new or newly set `unknown`
- no new `amended_by_external`

The residue is the condition that switches them off:
- `migrated = bool(base)` disables both rules when the base holds no records.
- `_base_lessons` falls back to parsing the old file's headings.

Both exist only for a base that predates `fcbecf7`, and §8 now says such a branch "is remade from `main`". The test `test_unknown_is_the_migrations_alone_and_legacy_is_gone` still asserts the empty-base escape ("at the migration"), and the module docstring says "once the base holds records (the migration has landed)".

**Failure scenario:** someone revives `phase6/specgen-spike` against O115. On its pre-migration base, the lint lets a new lesson carry `date: unknown`.

**Fix (unverified):** drop the condition and the fallback, and make the test's `{}` case expect the finding. Or leave both, with the trigger "the next edit of `lint_records.changes`".

### A4 NIT: `scripts/records.py::stated_status` docstring still describes the converter

It says "the converter's one reading of that prose (§4) when it parses today's backlog table." Its only caller now is `lint_records.stated_in_prose`.

**Failure scenario:** a reader deletes it as converter residue and breaks `stated_in_prose`.

**Fix (unverified):** "how prose states a backlog row's status, which `lint_records.stated_in_prose` refuses (§4)."

### A5 NIT: `docs/design/records_layout.md` §6 and §9 R2 are stale, and one line is too long

- §6 still says "Until that commit, the generator writes today's form, from the records and their `legacy` fields". Since R3 there is no today's-form generator and no `legacy` field (grep finds neither in `scripts/`). This predates the branch, but the branch edited §6.
- §9 R2 still lists, in the present tense, tests this branch deleted (the fixture round trip, "`migrate-branch` before the branch merges `main`").
- The rewritten §6 sentence is a 145-character line, in prose that wraps at 120.

**Failure scenario:** a reader goes looking for the R2 tests as if they still exist.

**Fix (unverified):**
- Rewrap the §6 sentence at 120.
- Cut the "Until that commit" sentence.
- Add "(deleted with the converter, §8)" to R2's lead.

All three shrink the document.

### A6 NIT: `scripts/records_tree.py::tree_files` keeps a `prefixes` parameter no shipped code uses

Its only non-default caller was `records_branch` (`(*TODAY, DECISION_LOGS)`). Now only the test helper `tests/test_records_branches.py::_files` passes it. Leave it, or move the widening into the test helper; author's call.

## Layering and residue: checked and clean

- `records_cli` imports only `lint_records.HAND_EDIT`, `records`, `records_git`, `records_index`, `records_renumber` and `records_tree`.
- Nothing refers to the deleted modules. Grep over `scripts/`, `tests/`, `src/` and `pyproject.toml` finds no `records_hand`, `records_migrate`, `records_branch`, `records_decisions`, `slugify` or `TODAY` outside the review and plan history.
- `_dispatch` falls through to `renumber` once `index` is handled, which is correct with `required=True` and two subcommands.
- `HAND_EDIT` is one constant, read by both `index` and the lint. §6 and §7 describe it without quoting it, so no contract is stated twice.
- These remain accurate:
  - `SLUG_CHARS`: the validators still use it.
  - `UNKNOWN`'s comment.
  - `records_tree.write`'s reworded `unlink` comment, which matches `renumber`'s writes of `None`.
- `CLAUDE.md`, `docs/code_review.md` and `docs/architecture.md` never mention `migrate`, `migrate-branch` or the hand file. CLAUDE.md names only `index` and `renumber`, which still exist.
- The new §8 procedure ("remade from `main`, its records written by hand and `index` run") is stated once, in the design that owns it.

## The three scope calls

1. **Deleting `tests/fixtures/records/today/`: agree.** Only the deleted converter tests read it. "Old fixtures stay committed" protects formats that still have a reader, and today's four formats have none now that R3 migrated them and RL11's two-stage proof is done. The fixtures stay recoverable at `91120b1`.
2. **Deleting `slugify` and `TODAY`: agree.** Neither has a caller left, and keeping code with no caller goes against "a fix ships with a caller". Both deletions are in files the brief lists.
3. **Editing §5, §6, §7 and §9 R4 beyond §8: I agree with the call, but not with all of the result.** Each of those places named `migrate-branch` as something `index`, the lint or the plan does. The brief's exit test greps only `scripts` and `tests`, so it can't catch those mentions. The edits are in place and shrink the document. But the R4 edit replaced a stale statement with a false one (A1), and §9 R2 and §6's "today's form" sentence were left stale (A5). The call holds once A1 is folded.
