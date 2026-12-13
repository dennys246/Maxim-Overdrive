# Executor lens: `phase1/records-converter-cleanup` at 6c915f4 (base origin/main 91120b1)

*Author's note: verbatim but for one change. The reviewer's scratch fixture gave its two lessons numbers past main's; a `#`
is put before those two numbers below so the lesson-citation lint doesn't read a scratch fixture as a citation.*

I could not save the report to `<scratchpad>/review_rc/executor/report.md`: the harness refuses report files from subagents. The full report is below.

Reviewer: Executor. I read `git diff origin/main 6c915f4` (30 files, +38 / -3178) and the staged `docs/design/reviews/records_cleanup/README.md`. Every run was in a scratch copy under `<scratchpad>/review_rc/executor/`: one from `git archive 6c915f4`, and one from `git archive origin/main` as a base copy. All runs used `<worktree>/.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`. I made no edits in the worktree.

## Verdict

The shipped path works. `index` and `renumber` run end to end, the exit test passes, and coverage holds.

The deleted tests removed **two guards on behaviour that is still shipped**:
- running a command from a subdirectory;
- RL4's family word budgets.

Each needs a small test fold. There are no BLOCKERs.

## Findings

### SF-1 (SHOULD-FIX) `tests/test_records_branches.py::test_the_command_line_dispatches_each_command`: "from a subdirectory too" can't fail

**Defect.** The rewritten test runs `cli.main(["index"], cwd=work / "docs")`. It asserts only exit 0 and that `"generated file(s)"` appears in stdout. The only guarded part is `_dispatch` finding the root with `git rev-parse --show-toplevel` instead of using the cwd. If that broke, `index` run from `docs/` would read no records and no headers. It would print `records index: 0 generated file(s), 0 record(s)` and exit 0, and the test would still pass.

**Proof (mutation M2b).** In `records_cli._dispatch` I kept the `Git(cwd, env).run("rev-parse", "--show-toplevel")` call, so the outside-a-repository test still sees a refusal, but set `root = cwd`.
- All 51 tests in `tests/test_records_branches.py` pass.
- On the real tree, `cd docs && python ../scripts/records.py index` under the mutation prints `0 generated file(s), 0 record(s)` and exits 0: a silent no-op.

**This is a lost guard, not an old gap.** The same M2b on the base copy fails the old test with `KeyError: 'docs/lessons_maxim_in_games.md'`, because the old test ran `migrate` from `docs/`. The branch moved the subdirectory claim from `migrate` to `index` but kept the weak assertion.

**Failure scenario.** A refactor of `_dispatch`, or of how `Git.run` handles its working directory, makes the root come from the cwd. A session that runs `records.py index` from a subdirectory gets exit 0 and stale generated files, and the suite stays green.

**Fix (verified).** Assert the exact count: `assert "records index: 6 generated file(s), 1 record(s)" in capsys.readouterr().out`. It passes on the clean tree and fails under M2b, where stdout is `'records index: 0 generated file(s), 0 record(s)\n'`.

### SF-2 (SHOULD-FIX) `tests/test_records.py`: RL4's budgets lost their only pin for three families

**Defect.** The branch deletes `test_the_budgets_are_each_familys_longest_record_rounded_up_to_the_next_hundred`.
- That test read the converter's output, but what it guarded is kept: `records.FAMILIES`' `budget_words` (500 / 400 / 400 / 600), which `lint_records` enforces.
- RL4 and `records_layout.md` §6 say each budget was "fixed at R1 and only tightened after".
- The only pin left is `test_a_record_over_its_familys_budget_is_refused`, and it covers only the lessons budget (500).

**Proof (mutation).**
- I raised the decisions, gaps and backlog budgets tenfold (4000 / 4000 / 6000). `tests/test_records.py`, `test_records_branches.py`, `test_lint_standards.py` and `test_lint_ids.py` all passed (367 tests).
- On the base copy, raising only the backlog budget from 600 to 6000 fails the deleted test.

**Failure scenario.** A session with a 700-word backlog row raises the backlog budget to 800 instead of cutting the row. CLAUDE.md's word-budget rule ("cut or move text rather than raise a limit") forbids this, and nothing goes red.

**Fix (verified).** Hold R1's values as ceilings, so tightening is still allowed:
```python
def test_each_familys_budget_is_its_r1_value_or_tighter():
    """RL4: each family's cap was fixed at R1 and is only tightened after."""
    at_r1 = {"lessons": 500, "decisions": 400, "gaps": 400, "backlog": 600}
    assert {f.name for f in records.FAMILIES} == set(at_r1)
    assert all(f.budget_words <= at_r1[f.name] for f in records.FAMILIES)
```
It passes on the clean tree. It fails for each of the four one-word raises (501, 401, 401, 601), each run separately. `tests/test_records.py` is within the brief's touch list.

### N-1 (NIT) `docs/design/records_layout.md` §8: "ran as R3" is wrong for `migrate-branch`

§8 says "`migrate` and `migrate-branch` … ran as R3 (#86, `fcbecf7`)". Only `migrate` ran as R3. `migrate-branch` ran on the late branches afterwards: commits `b16f6e9` and `b6c6d77` on slice2-design and `e56bb1f` on regions-design, which merged as #88 and #89. This branch's own roadmap row says so correctly.

Suggested wording (unverified): "`migrate` ran as R3 (#86, `fcbecf7`); `migrate-branch` moved the two late branches (#88, #89)".

Trigger: anyone who reads §8 to learn which commits used the converter.

### N-2 (NIT) `docs/design/records_layout.md` §5 and §6: line wrapping

- The rewritten §6 line ("…and says to move it into its record or `_header.md`.") is 145 characters. The document otherwise wraps prose at 120; its only longer lines on base are table rows and line 40.
- The edited §5 line ("**The base** of every comparison in this design (`renumber`'s lines, §4's changes) is the") is now short and was not rewrapped.

Cosmetic only. Trigger: the next edit of §5 or §6.

## The three scope calls

1. **Deleting `tests/fixtures/records/today/`: agree.**
   - After the branch, nothing in `scripts/`, `tests/`, `src/` or `pyproject.toml` names `fixtures/records` (grepped).
   - Its only readers were the deleted round-trip tests and `test_the_fixtures_are_the_files_the_migration_ran_on`, which guarded the fixtures themselves.
   - Keeping 1,123 lines that nothing reads would be dead weight, and history keeps them at `91120b1`, as §8 cites.

2. **Deleting `records.slugify` and `records_tree.TODAY`: agree on merit, but `records_tree.py` is outside the brief's touch list.**
   - On origin/main, `slugify` was called only by `records_migrate`, `records_decisions` and `records_decisions_build`. Kept, it would have a test as its only caller, which "a fix ships with a caller" and the 100% coverage floor both argue against.
   - `TODAY` was read only by `records_branch` and a test helper, which now has its own `GENERATED` tuple.
   - `SLUG_CHARS` stays live through `records_fields`' slug checks.
   - `scripts/records_tree.py` is not on the brief's "Files you may touch" list. The README declares the change, so it is not silent, but the owner should know the brief's letter was exceeded there. That includes the reworded comment in `records_tree.write`, which I find accurate: `renumber` is the only caller left that passes `None`.

3. **Editing `records_layout.md` beyond §8 (§5, §6, §7, §9 R4): agree.**
   - Each edited sentence said that `index` or the lint names `migrate-branch`, which became false when `HAND_EDIT` changed. Leaving them would contradict the shipped message: the stale copy that the one-owner rule exists to prevent.
   - The document shrank from 4,074 to 3,930 words, so the brief's "doesn't grow" holds.
   - The new §6 and §7 wording matches `lint_records.HAND_EDIT`.
   - The §9 R2 and R3 bullets still mention `migrate-branch`. They are build history, so leaving them is correct.

## What I ran and found sound

- **Trigger.** `git branch -a --no-merged origin/main`, then `merge-base --is-ancestor fcbecf7` for each branch. Only `phase6/specgen-spike` lacks the migration, as the brief expects. This used remote refs as last fetched; I did not fetch.

- **Exit test.** I ran the brief's block verbatim in the scratch copy (`git init` plus one commit, `.venv` symlinked) and got `EXIT-TEST-OK`.
  - `index` reported 16 generated files and 404 records, and `git diff --quiet -- docs` was clean.
  - The two test files: 161 passed.
  - `lint_standards` passed.
  - Caveat: my copy has no `origin/main`, so `lint_standards` had no base for its ratchet and record-change checks. The author's `prepush: PASS` has to cover those.

- **`index` and `renumber` end to end.** Setup: a bare origin and two clones. "main" added lesson #70 and pushed. The branch added its own lesson #70 and a doc line citing "lesson #70", then merged `origin/main`, which conflicted in `docs/lessons_maxim_in_games.md`.
  - During the merge, `index` resolved the conflict: exit 0, no conflict markers left.
  - During the merge, `renumber` was refused (RL12, exit 1).
  - After the merge commit, `renumber 70=71` renamed `70-my-lesson.md` to `71-my-lesson.md`, rewrote the branch's citation to "lesson #71", left main's lesson #70 alone, and reran `index`.
  - `lint_ids` was clean afterwards.

- **The other rewritten tests can fail.** Each of these mutations fails its test:
  - `record_text` dumps `date` as a `datetime.date`, so unquoted: `test_front_matter_dates_are_quoted_strings` fails.
  - `_dispatch` loses its `index` branch: the dispatch test fails.
  - `_dispatch` loses its `renumber` path: the dispatch test fails.

- **Deleted tests against kept code.** Apart from SF-1 and SF-2, no guard was lost:
  - `test_every_non_live_status_cell_derives_back_to_its_meaning` (on the kept `records_index.status`) and `test_the_backlogs_status_comes_only_from_its_prose` (on the kept `records.stated_status`) are superseded by the gate's lint over the real tree. It regenerates the committed generated files and compares them byte for byte, so a change in status derivation goes red there.
  - The `index` refusal path in the deleted `test_a_late_edit_merged_cleanly…` is still covered by `test_index_refuses_a_generated_file_holding_an_entry_no_record_holds`, `test_index_refuses_an_edit_inside_an_existing_entry` and `test_index_refuses_a_line_removed_or_moved_by_hand`.
  - `test_the_migrated_tree_passes_every_record_check` is likewise superseded by the gate's lint over the real tree.

- **Dead code.** Every kept-module symbol the deleted modules imported still has a non-test caller in `scripts/`: `file_name`, `stated_status`, `Line`, `UNKNOWN`, the three `*_FILE` constants, `Relations`, `status`, `BY_NAME`, `HEADER`, `read_record`, `record_text`, `MARKER`, `unedited`, `SLUG_CHARS`, and `Git`'s methods.

- **Coverage.**
  - With the records and lint tests (433 passed), branch coverage of `scripts/records*.py`, `lint_records.py` and `lint_ids.py` is 100%: 997 statements, 318 branches, none missed.
  - The full default tier with `--cov` (5934 passed, 35 skipped, 8 xfailed, 15m37s) reports a 99.85% total. The only missed lines are `scripts/godot_check.py` 161–191, which run only under `MAXIM_OVERDRIVE_GODOT=1`, which the gate sets.
  - So the deletion cost no coverage, and `fail_under = 100` should hold at the gate. I did not run the full gate itself.
  - The README gives no before and after numbers. The brief asks for them only if deleting covered code moves coverage, and by the runs above it doesn't, but the hand-off should say so with the gate's number.

- **Lint and types in the copy.**
  - `ruff check scripts tests`: clean.
  - `ruff format --check` on the touched files: clean.
  - The gate's `mypy`: no issues in 183 source files.

- **Stale references.** A grep of `scripts/`, `tests/` and `src/` for `migrate-branch`, `records_hand`, `records_branch`, `records_migrate`, `records_decisions`, `slugify` and `rtree.TODAY` found nothing. The hits left in `docs/` are history (RL17, which never changes; the step 4 brief; §9 R2 and R3) or this brief.
